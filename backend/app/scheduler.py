"""Daily market-data refresh, run inside the backend process.

Off by default. It is switched on only where the server should keep its own data fresh
(Railway) by setting PENSION_AUTO_REFRESH=1, so a local run never rewrites the committed
snapshot. The collection itself is `scripts/refresh_market_data.refresh`: on any failure the
previous snapshot stays and the manifest records the failed attempt, as with a manual run.

Time is UTC, to avoid a time-zone database. 04:00 UTC is 06:00 or 07:00 in Israel.
"""
from __future__ import annotations

import asyncio
import logging
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Callable, Optional

from .config import setting
from .market import load_manifest

log = logging.getLogger("pension.refresh")
DEFAULT_HOUR_UTC = 4
KEEP_SNAPSHOTS = 10
MIN_AGE = timedelta(hours=20)   # a redeploy or restart does not trigger a second collection the same day


def enabled() -> bool:
    return (setting("PENSION_AUTO_REFRESH") or "").strip().lower() in ("1", "true", "yes", "on")


def run_hour() -> int:
    raw = setting("PENSION_REFRESH_HOUR_UTC")
    try:
        hour = int(raw) if raw is not None else DEFAULT_HOUR_UTC
    except ValueError:
        return DEFAULT_HOUR_UTC
    return hour if 0 <= hour <= 23 else DEFAULT_HOUR_UTC


def seconds_until(now: datetime, hour: int) -> float:
    """Seconds from `now` to the next `hour`:00 UTC (a full day if it is exactly that time)."""
    target = now.astimezone(timezone.utc).replace(hour=hour, minute=0, second=0, microsecond=0)
    if target <= now:
        target += timedelta(days=1)
    return (target - now).total_seconds()


def last_success(market_dir: Path) -> Optional[datetime]:
    """Time of the last successful collection, from the manifest history. None if there is none."""
    manifest = load_manifest(market_dir) or {}
    times = []
    for a in manifest.get("history") or []:
        if a.get("status") == "success":
            try:
                times.append(datetime.fromisoformat(a["at"]))
            except (KeyError, ValueError):
                continue
    return max(times) if times else None


def prune(market_dir: Path, keep: int = KEEP_SNAPSHOTS) -> list[str]:
    """Deletes old snapshot files so the disk does not fill up. The current one is never deleted."""
    manifest = load_manifest(market_dir) or {}
    current = manifest.get("current_snapshot")
    files = sorted(market_dir.glob("snapshot_*.json"), key=lambda p: p.name, reverse=True)
    removed = []
    for p in files[keep:]:
        if p.name != current:
            p.unlink()
            removed.append(p.name)
    return removed


def refresh_if_due(market_dir: Path, refresh: Callable[..., dict], now: Optional[datetime] = None,
                   min_age: timedelta = MIN_AGE) -> Optional[dict]:
    """Runs one collection unless a successful one happened less than `min_age` ago."""
    now = now or datetime.now(timezone.utc)
    last = last_success(market_dir)
    if last is not None and now - last < min_age:
        return None
    result = refresh(market_dir=market_dir)
    if result.get("status") == "success":
        prune(market_dir)
    return result


async def run_forever(market_dir: Path, refresh: Callable[..., dict], hour: int,
                      sleep=asyncio.sleep, clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc)) -> None:
    """Collects once at start-up if the data is a day old, then every day at `hour`:00 UTC.
    A failed run is logged and the loop carries on to the next day."""
    first = True
    while True:
        try:
            if first:
                result = await asyncio.to_thread(refresh_if_due, market_dir, refresh, clock())
            else:
                result = await asyncio.to_thread(refresh_if_due, market_dir, refresh, clock(), timedelta(0))
            if result is not None:
                log.info("market data refresh: %s", result.get("status"))
        except Exception:   # the loop must outlive any single failure
            log.exception("market data refresh crashed")
        first = False
        await sleep(seconds_until(clock(), hour))
