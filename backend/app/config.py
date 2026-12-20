"""Settings from the environment, falling back to .env.local (written by `neon env pull`)."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

ENV_FILE = Path(__file__).resolve().parents[2] / ".env.local"  # repository root, next to neon.ts


def setting(name: str, env_file: Path = ENV_FILE) -> Optional[str]:
    if name in os.environ:
        return os.environ[name] or None
    if not env_file.exists():
        return None
    for line in env_file.read_text(encoding="utf-8").splitlines():
        key, sep, value = line.partition("=")
        if sep and key.strip() == name:
            return value.strip().strip("\'\"") or None
    return None
