# דוח מקרי בדיקה

נוצר אוטומטית: 2026-12-27 11:10. הקובץ נכתב מחדש בכל ריצה של pytest.

- **סה"כ מקרים:** 362 · **עברו:** 362 · **נכשלו:** 0
- **טעויות שקטות** (כשל במקרה שבודק שדה קריטי): 0 מתוך 79 מקרים קריטיים
- **התראות שווא** (נוצרה הזדמנות במקרה שבו אין לצפות לה): 0 מתוך 4 מקרי ביקורת (0%)

> **מגבלה:** הצלחה במקרי הבדיקה מראה שהמערכת מתנהגת כמצופה במקרים שהוגדרו. אין בה הוכחה לשיעור דיוק בעולם האמיתי.
> מערך הבדיקה אינו מדגם מייצג של חוסכים.

## לפי קטגוריה

| קטגוריה | מקרים | עברו |
|---|---|---|
| 01 חישובי דמי ניהול | 25 | 25 |
| 02 תחזית שלושה תרחישים | 15 | 15 |
| 03 רגישות לשינויי קלט | 10 | 10 |
| 04 נתונים חסרים | 10 | 10 |
| 05 נתונים לא עקביים | 8 | 8 |
| 06 כשלים באיסוף נתונים | 25 | 25 |
| 07 מקרי קצה וקלט לא תקין | 13 | 13 |
| 08 מקורות לא מעודכנים | 7 | 7 |
| 09 זכאות לא ניתנת לאימות | 5 | 5 |
| 10 אין השוואה אמינה | 5 | 5 |
| 11 ראיון ובניית פרופיל | 24 | 24 |
| 13 תצוגה ברורה ללא ידע פנסיוני | 12 | 12 |
| 14 התחברות והרשאות | 30 | 30 |
| 15 נגישות | 123 | 123 |
| 16 פנייה בשם | 7 | 7 |
| 17 כלים: מה אם והודעה לקרן | 19 | 19 |
| 17 קרן נוכחית | 24 | 24 |

## פירוט

### 01 חישובי דמי ניהול

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_no_return_no_fees_is_sum_of_deposits` 🔒 | תשואה 0, ללא דמי ניהול ← צבירה = צבירה התחלתית + סכום ההפקדות | ✅ עבר |
| `test_deposit_fee_only_zero_return` 🔒 | 1,000 ₪ × 12, דמי הפקדה 2% ← דמי ניהול 240 ₪, צבירה 11,760 ₪ | ✅ עבר |
| `test_deposit_fee_at_legal_max` 🔒 | דמי הפקדה 6% (תקרה), 1,000 ₪ × 12 ← צבירה 11,280 ₪ | ✅ עבר |
| `test_accumulation_fee_only_no_deposits` 🔒 | 100,000 ₪, דמי צבירה 0.30%, שנה ← 100,000 × (1−0.003/12)^12 | ✅ עבר |
| `test_accumulation_fee_at_legal_max` 🔒 | דמי צבירה 0.5% (תקרה), 200,000 ₪, שנה ← 200,000 × (1−0.005/12)^12 | ✅ עבר |
| `test_monthly_rate_compounds_to_annual` | תשואה חודשית שקולה ל-3.5% שנתי ← (1+r_m)^12 = 1.035 | ✅ עבר |
| `test_return_no_fees_matches_annuity_formula` 🔒 | 50,000 ₪ + 2,000 ₪ לחודש, 10 שנים, 4% ← נוסחת אנונה סגורה | ✅ עבר |
| `test_full_engine_matches_closed_form[420000-3330-348-0.02-2.0-0.3]` 🔒 | מנוע מלא (הפקדה + צבירה + תשואה) ← תואם נוסחה סגורה בדיוק 1e-12 | ✅ עבר |
| `test_full_engine_matches_closed_form[420000-3330-348-0.035-2.0-0.3]` 🔒 | מנוע מלא (הפקדה + צבירה + תשואה) ← תואם נוסחה סגורה בדיוק 1e-12 | ✅ עבר |
| `test_full_engine_matches_closed_form[420000-3330-348-0.05-2.0-0.3]` 🔒 | מנוע מלא (הפקדה + צבירה + תשואה) ← תואם נוסחה סגורה בדיוק 1e-12 | ✅ עבר |
| `test_full_engine_matches_closed_form[420000-3330-348-0.035-1.39-0.1]` 🔒 | מנוע מלא (הפקדה + צבירה + תשואה) ← תואם נוסחה סגורה בדיוק 1e-12 | ✅ עבר |
| `test_full_engine_matches_closed_form[0-5000-240-0.03-6.0-0.5]` 🔒 | מנוע מלא (הפקדה + צבירה + תשואה) ← תואם נוסחה סגורה בדיוק 1e-12 | ✅ עבר |
| `test_full_engine_matches_closed_form[1000000-0-60-0.04-0-0.25]` 🔒 | מנוע מלא (הפקדה + צבירה + תשואה) ← תואם נוסחה סגורה בדיוק 1e-12 | ✅ עבר |
| `test_full_engine_matches_closed_form[10000-1-12--0.05-1.0-0.1]` 🔒 | מנוע מלא (הפקדה + צבירה + תשואה) ← תואם נוסחה סגורה בדיוק 1e-12 | ✅ עבר |
| `test_one_month_by_hand` | חודש אחד: 1,000 + 100×0.99, תשואה 12% שנתי, צבירה 0.12% ← חישוב ידני | ✅ עבר |
| `test_zero_months_keeps_balance` | 0 חודשים ← הצבירה לא משתנה ואין דמי ניהול | ✅ עבר |
| `test_fees_reconcile_with_balance_when_zero_return` | תשואה 0 ← צבירה סופית + סך דמי ניהול = צבירה התחלתית + סך הפקדות | ✅ עבר |
| `test_total_fees_is_sum_of_components` | סך דמי ניהול = רכיב הפקדות + רכיב צבירה | ✅ עבר |
| `test_salary_growth_raises_deposit_yearly` | הפקדה 1,000 ₪, צמיחת שכר 10% ← שנה ב׳ מפקידה 1,100 ₪ לחודש | ✅ עבר |
| `test_yearly_balances_length` | 348 חודשים ← 29 ערכי צבירה שנתיים, האחרון = הצבירה הסופית | ✅ עבר |
| `test_yearly_balance_matches_closed_form_at_year_10` | צבירה בסוף שנה 10 ← נוסחה סגורה עם n=120 | ✅ עבר |
| `test_ido_monthly_deposit_and_horizon` 🔒 | שכר 18,000 ₪ × 18.5% ← הפקדה 3,330 ₪; גיל 38→67 ← 348 חודשים | ✅ עבר |
| `test_ido_first_year_deposit_fee_saving_vs_alternative` 🔒 | 2.00%→1.39% מההפקדות ← חיסכון 3,330×12×0.61% = 243.756 ₪; רכיב הצבירה שלילי קטן | ✅ עבר |
| `test_first_year_deposit_saving_one_point` 🔒 | 2.00%→1.00% מההפקדות ← חיסכון בשנה הראשונה 399.6 ₪ ברכיב ההפקדות | ✅ עבר |
| `test_accumulation_saving_without_deposits` 🔒 | 420,000 ₪ ללא הפקדות, 0.30%→0.15%, תשואה 0 ← הפרש לפי נוסחה סגורה | ✅ עבר |

### 02 תחזית שלושה תרחישים

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_identical_terms_give_zero_gap` 🔕 | תנאים זהים ← פער 0 בכל שלושת התרחישים | ✅ עבר |
| `test_cheaper_terms_gap_positive_and_grows_with_return` 🔒 | תנאים זולים יותר ← פער חיובי, שמרני < מרכזי < אופטימי | ✅ עבר |
| `test_gap_matches_closed_form_difference[conservative-0.02]` 🔒 | פער בגיל 67 בכל תרחיש ← הפרש בין שתי נוסחאות סגורות | ✅ עבר |
| `test_gap_matches_closed_form_difference[central-0.035]` 🔒 | פער בגיל 67 בכל תרחיש ← הפרש בין שתי נוסחאות סגורות | ✅ עבר |
| `test_gap_matches_closed_form_difference[optimistic-0.05]` 🔒 | פער בגיל 67 בכל תרחיש ← הפרש בין שתי נוסחאות סגורות | ✅ עבר |
| `test_more_expensive_alternative_gives_negative_gap` | חלופה יקרה יותר ← פער שלילי | ✅ עבר |
| `test_first_year_saving_uses_central_scenario_only` | שינוי התשואה השמרנית ← אינו משנה את החיסכון בשנה הראשונה | ✅ עבר |
| `test_empty_scenarios_rejected` | אין תרחישים ← שגיאה מפורשת | ✅ עבר |
| `test_pipeline_returns_three_scenarios_in_order` | ניתוח עידו ← שלושה תרחישים: שמרני, מרכזי, אופטימי | ✅ עבר |
| `test_pipeline_yearly_series_length` | גיל 38→67 ← 29 נקודות שנתיות לכל סדרה | ✅ עבר |
| `test_pipeline_gap_equals_difference` 🔒 | בכל תרחיש ← פער = צבירה חלופית − צבירה נוכחית (בעיגול לשקל) | ✅ עבר |
| `test_pipeline_compared_fund_is_top_alternative` | הקרן בגרף ← הקרן של ממצא המעבר הראשון (הפער הגדול ביותר) | ✅ עבר |
| `test_pipeline_retirement_60_shortens_series` | גיל פרישה 60 ← 22 נקודות שנתיות | ✅ עבר |
| `test_pipeline_balance_increases_with_return` | צבירה בתנאים נוכחיים ← שמרני < מרכזי < אופטימי | ✅ עבר |
| `test_pipeline_central_return_from_assumptions` | שינוי התשואה המרכזית בקובץ ההנחות ← שינוי בפער המרכזי | ✅ עבר |

### 03 רגישות לשינויי קלט

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_higher_salary_bigger_gap` | שכר גבוה יותר ← פער גדול יותר | ✅ עבר |
| `test_higher_balance_bigger_gap` | צבירה גבוהה יותר ← פער גדול יותר | ✅ עבר |
| `test_later_retirement_bigger_gap` | פרישה מאוחרת יותר ← פער גדול יותר | ✅ עבר |
| `test_older_age_smaller_gap` | גיל מבוגר יותר (אותה צבירה) ← פער קטן יותר | ✅ עבר |
| `test_higher_contribution_bigger_deposit_saving` | שיעור הפקדה 20.5% ← חיסכון גדול יותר ברכיב ההפקדות | ✅ עבר |
| `test_salary_growth_bigger_gap` | צמיחת שכר ריאלית 1% ← פער גדול יותר | ✅ עבר |
| `test_equal_deposit_fee_only_accumulation_component` 🔒 | דמי הפקדה זהים ← החיסכון ברכיב ההפקדות כמעט 0 (רק השפעה עקיפה של הצבירה) | ✅ עבר |
| `test_smaller_accumulation_diff_smaller_gap` | פער קטן יותר בדמי הצבירה ← פער מצטבר קטן יותר | ✅ עבר |
| `test_double_deposit_diff_doubles_deposit_saving` 🔒 | הכפלת ההפרש בדמי ההפקדה ← הכפלת החיסכון ברכיב ההפקדות | ✅ עבר |
| `test_gap_monotonic_in_return` | תשואות 0%..6% ← פער עולה באופן מונוטוני | ✅ עבר |

### 04 נתונים חסרים

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_missing_profile_field_blocks_analysis[age]` 🔒 | שדה פרופיל חסר ← invalid_input, אין ממצאים, השדה מזוהה ומוזכר בעברית בשגיאה | ✅ עבר |
| `test_missing_profile_field_blocks_analysis[deposit_fee_pct]` 🔒 | שדה פרופיל חסר ← invalid_input, אין ממצאים, השדה מזוהה ומוזכר בעברית בשגיאה | ✅ עבר |
| `test_missing_profile_field_blocks_analysis[accumulation_fee_pct]` 🔒 | שדה פרופיל חסר ← invalid_input, אין ממצאים, השדה מזוהה ומוזכר בעברית בשגיאה | ✅ עבר |
| `test_missing_profile_field_blocks_analysis[gross_monthly_salary]` 🔒 | שדה פרופיל חסר ← invalid_input, אין ממצאים, השדה מזוהה ומוזכר בעברית בשגיאה | ✅ עבר |
| `test_missing_profile_field_blocks_analysis[accumulated_balance]` 🔒 | שדה פרופיל חסר ← invalid_input, אין ממצאים, השדה מזוהה ומוזכר בעברית בשגיאה | ✅ עבר |
| `test_no_snapshot_is_insufficient` 🔒 | אין נתוני שוק ← insufficient, ממצא יחיד ברמת ודאות 3, אין תרחישים | ✅ עבר |
| `test_empty_funds_is_insufficient` | snapshot ללא קרנות ← insufficient | ✅ עבר |
| `test_snapshot_without_period_is_insufficient` | snapshot בלי תקופת דיווח ← insufficient | ✅ עבר |
| `test_parse_rejects_missing_fees` | רשומה ללא דמי ניהול ← נפסלת עם סיבה, לא נכללת | ✅ עבר |
| `test_parse_rejects_missing_fund_id` | רשומה ללא FUND_ID ← נפסלת | ✅ עבר |

### 05 נתונים לא עקביים

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_retirement_not_after_age` | גיל 67, פרישה 67 ← invalid_input | ✅ עבר |
| `test_deposit_fee_above_cap` 🔒 | דמי הפקדה 7% (מעל התקרה) ← invalid_input, לא ממצא | ✅ עבר |
| `test_accumulation_fee_above_cap` 🔒 | דמי צבירה 0.6% (מעל התקרה) ← invalid_input | ✅ עבר |
| `test_negative_salary` | שכר שלילי ← invalid_input | ✅ עבר |
| `test_parse_tracks_with_different_fees_not_comparable` | שני מסלולים של אותה קרן עם דמי ניהול שונים ← הקרן לא ברת-השוואה | ✅ עבר |
| `test_parse_duplicate_row_rejected` | אותו מסלול ואותה תקופה פעמיים ← הכפילות נפסלת | ✅ עבר |
| `test_parse_invalid_period_rejected` | תקופת דיווח 202613 ← נפסלת | ✅ עבר |
| `test_future_period_not_usable` | תקופת דיווח עתידית ← הנתונים לא בשימוש, insufficient | ✅ עבר |

### 06 כשלים באיסוף נתונים

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_seconds_until_next_run[now0-1]` | השעה הבאה להרצה ← היום לפני 04:00 UTC, אחרת מחר | ✅ עבר |
| `test_seconds_until_next_run[now1-23]` | השעה הבאה להרצה ← היום לפני 04:00 UTC, אחרת מחר | ✅ עבר |
| `test_seconds_until_next_run[now2-24]` | השעה הבאה להרצה ← היום לפני 04:00 UTC, אחרת מחר | ✅ עבר |
| `test_off_by_default_and_env_switches_it_on` | בלי משתנה סביבה ← כבוי (הרצה מקומית לא משכתבת את ה-snapshot). עם PENSION_AUTO_REFRESH=1 ← פועל | ✅ עבר |
| `test_run_hour_falls_back_on_bad_value[None-4]` | שעה לא חוקית ← חוזרים לברירת המחדל 04:00 UTC | ✅ עבר |
| `test_run_hour_falls_back_on_bad_value[6-6]` | שעה לא חוקית ← חוזרים לברירת המחדל 04:00 UTC | ✅ עבר |
| `test_run_hour_falls_back_on_bad_value[0-0]` | שעה לא חוקית ← חוזרים לברירת המחדל 04:00 UTC | ✅ עבר |
| `test_run_hour_falls_back_on_bad_value[24-4]` | שעה לא חוקית ← חוזרים לברירת המחדל 04:00 UTC | ✅ עבר |
| `test_run_hour_falls_back_on_bad_value[-1-4]` | שעה לא חוקית ← חוזרים לברירת המחדל 04:00 UTC | ✅ עבר |
| `test_run_hour_falls_back_on_bad_value[\u05d1\u05d5\u05e7\u05e8-4]` | שעה לא חוקית ← חוזרים לברירת המחדל 04:00 UTC | ✅ עבר |
| `test_collects_when_there_is_no_previous_success` | אין איסוף מוצלח קודם ← מבצעים איסוף | ✅ עבר |
| `test_skips_when_collected_recently` | איסוף מוצלח לפני פחות מ-20 שעות (למשל הפעלה מחדש אחרי פריסה) ← לא אוספים שוב | ✅ עבר |
| `test_collects_when_last_success_is_old` | איסוף מוצלח אחרון לפני יותר מיום ← אוספים. כישלון אחרון לא נחשב הצלחה | ✅ עבר |
| `test_failed_collection_keeps_previous_snapshot` 🔒 | השרת של data.gov.il נכשל ← ה-snapshot הקודם נשאר, ה-manifest מסומן failed, ולא מוחקים כלום | ✅ עבר |
| `test_prune_keeps_newest_and_the_current_snapshot` | 15 קבצי snapshot ← נשארים 10 החדשים, וה-snapshot הנוכחי לעולם לא נמחק | ✅ עבר |
| `test_loop_runs_at_start_then_daily_and_survives_a_crash` | הלולאה: איסוף בהפעלה, איסוף יומי, וקריסה באיסוף אחד לא עוצרת את הלולאה | ✅ עבר |
| `test_app_does_not_start_scheduler_by_default` | הפעלת האפליקציה בלי PENSION_AUTO_REFRESH ← לא נוצרת משימת רקע | ✅ עבר |
| `test_success_writes_snapshot` 🔒 | תשובה תקינה ← נוצרים snapshot ו-manifest, נכללות 2 קרנות מקיפות בלבד | ✅ עבר |
| `test_http_500_keeps_previous_snapshot` 🔒 | רענון מוצלח ואחריו HTTP 500 ← ה-snapshot הקודם נשאר, הניסיון מסומן failed | ✅ עבר |
| `test_timeout_fails` | Timeout ברשת ← failed, אין snapshot | ✅ עבר |
| `test_api_success_false_fails` | ה-API מחזיר success=false ← failed | ✅ עבר |
| `test_schema_change_fails` | עמודת דמי ניהול נעלמה מהמקור ← failed עם הודעה על שינוי מבנה | ✅ עבר |
| `test_partial_download_fails` | התקבלו פחות רשומות מה-total ← failed (לא נשמר מידע חלקי) | ✅ עבר |
| `test_no_in_scope_funds_fails` | רק קרנות כלליות במקור ← failed | ✅ עבר |
| `test_ui_warned_after_failed_refresh` 🔒 | רענון נכשל אחרי הצלחה ← הניתוח רץ על הנתונים הקודמים ומסמן last_refresh_failed | ✅ עבר |

### 07 מקרי קצה וקלט לא תקין

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_invalid_fees_rejected[-1-0.3]` | דמי ניהול שליליים / 100% / NaN / חסרים ← שגיאה | ✅ עבר |
| `test_invalid_fees_rejected[2.0--0.1]` | דמי ניהול שליליים / 100% / NaN / חסרים ← שגיאה | ✅ עבר |
| `test_invalid_fees_rejected[100-0.3]` | דמי ניהול שליליים / 100% / NaN / חסרים ← שגיאה | ✅ עבר |
| `test_invalid_fees_rejected[nan-0.3]` | דמי ניהול שליליים / 100% / NaN / חסרים ← שגיאה | ✅ עבר |
| `test_invalid_fees_rejected[None-0.3]` | דמי ניהול שליליים / 100% / NaN / חסרים ← שגיאה | ✅ עבר |
| `test_invalid_sim_input_rejected[kwargs0]` | צבירה/הפקדה/חודשים שליליים או תשואה −100% ← שגיאה | ✅ עבר |
| `test_invalid_sim_input_rejected[kwargs1]` | צבירה/הפקדה/חודשים שליליים או תשואה −100% ← שגיאה | ✅ עבר |
| `test_invalid_sim_input_rejected[kwargs2]` | צבירה/הפקדה/חודשים שליליים או תשואה −100% ← שגיאה | ✅ עבר |
| `test_invalid_sim_input_rejected[kwargs3]` | צבירה/הפקדה/חודשים שליליים או תשואה −100% ← שגיאה | ✅ עבר |
| `test_retirement_age_not_after_age_rejected` | גיל פרישה = גיל נוכחי ← שגיאה | ✅ עבר |
| `test_contribution_rate_out_of_range_rejected` | שיעור הפקדה 18.5 (אחוז במקום שבר) ← שגיאה | ✅ עבר |
| `test_guard_blocks_dropped_finding` | הסוכן משמיט ממצא ← הניתוח נכשל, לא מוצגות תוצאות | ✅ עבר |
| `test_guard_blocks_empty_field` | הסוכן מחזיר הסבר ריק ← הניתוח נכשל | ✅ עבר |

### 08 מקורות לא מעודכנים

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_two_month_lag_is_fresh` | תקופה 09/2026, היום 11/2026 ← פיגור 2, ניתוח מלא | ✅ עבר |
| `test_lag_equal_threshold_is_fresh` | פיגור של 4 חודשים (בדיוק הסף) ← עדיין עדכני | ✅ עבר |
| `test_lag_above_threshold_is_stale` 🔒 | פיגור 5 חודשים ← insufficient, ודאות 3 | ✅ עבר |
| `test_stale_shows_no_money` 🔒 | נתונים ישנים ← אין תרחישים ואין סכומים בתוכנית הפעולה | ✅ עבר |
| `test_lag_across_year_boundary` | תקופה 11/2026, היום 01/2027 ← פיגור 2 | ✅ עבר |
| `test_parse_rejects_track_missing_latest_period` | מסלול שלא דווח בתקופה האחרונה ← נפסל ולא נכלל | ✅ עבר |
| `test_stale_message_names_period` | נתונים ישנים ← ההודעה מציינת את תקופת הדיווח | ✅ עבר |

### 09 זכאות לא ניתנת לאימות

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_never_certainty_one` 🔒 | נתוני שוק = ממוצעים ← אף ממצא אינו ברמת ודאות 1 | ✅ עבר |
| `test_switch_limitations_say_not_an_offer` | ממצא מעבר ← המגבלות מציינות שזה ממוצע ולא הצעה | ✅ עבר |
| `test_switch_text_says_not_an_offer` | ממצא מעבר ← ההסבר עצמו אומר 'לא הצעה עבורך' | ✅ עבר |
| `test_risk_levels` 🔒 | פנייה לקרן הנוכחית ← סיכון נמוך; מעבר קרן ← סיכון גבוה | ✅ עבר |
| `test_low_risk_ranked_first_even_if_less_money` 🔒 | פעולה בסיכון נמוך עם סכום קטן ← מדורגת לפני פעולה בסיכון גבוה עם סכום גדול | ✅ עבר |

### 10 אין השוואה אמינה

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_all_funds_not_comparable` | כל הקרנות לא ברות-השוואה ← insufficient | ✅ עבר |
| `test_cheaper_than_market_no_opportunity` 🔕 | עידו משלם 0.5%/0.05% (זול מכולם) ← 'לא נמצא פער', בלי המלצת מעבר | ✅ עבר |
| `test_identical_to_market_no_opportunity` 🔕 | שוק עם קרן אחת בתנאים זהים לעידו ← 'לא נמצא פער' | ✅ עבר |
| `test_guard_blocks_invented_number` 🔒 | הסוכן מוסיף סכום שלא חושב (999,999 ₪) ← הניתוח נכשל, אין תוצאות | ✅ עבר |
| `test_agent_exception_fails_cleanly` | ספק הניסוח זורק שגיאה ← הניתוח נכשל, לא מוצגת תוצאה חלקית | ✅ עבר |

### 11 ראיון ובניית פרופיל

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_parse_number_formats[18,000-18000]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_formats[18000 \u20aa-18000]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_formats[18 \u05d0\u05dc\u05e3-18000]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_formats[18k-18000]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_formats[\u05db-420 \u05d0\u05dc\u05e3-420000]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_formats[1.2 \u05de\u05d9\u05dc\u05d9\u05d5\u05df-1200000]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_formats[0,3-0.3]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_formats[\u20aa 3,330 \u05e9"\u05d7-3330]` 🔒 | פורמטים שונים של סכום ← ערך מספרי נכון | ✅ עבר |
| `test_parse_number_rejects_ambiguous[\u05d1\u05e2\u05e8\u05da \u05d4\u05e8\u05d1\u05d4]` | תשובה בלי מספר או עם שני מספרים ← נדחית, לא מנחשים | ✅ עבר |
| `test_parse_number_rejects_ambiguous[18-20 \u05d0\u05dc\u05e3]` | תשובה בלי מספר או עם שני מספרים ← נדחית, לא מנחשים | ✅ עבר |
| `test_parse_number_rejects_ambiguous[]` | תשובה בלי מספר או עם שני מספרים ← נדחית, לא מנחשים | ✅ עבר |
| `test_fee_above_legal_cap_rejected` 🔒 | דמי צבירה 3% (מעל התקרה 0.5%) ← נדחה עם הסבר | ✅ עבר |
| `test_percent_field_ignores_thousand_word` | שדה אחוזים ← מילת 'אלף' לא מכפילה את הערך | ✅ עבר |
| `test_retirement_must_follow_age` | גיל 45, פרישה 40 ← נדחה | ✅ עבר |
| `test_full_chat_builds_profile_matching_answers` 🔒 | שיחה מלאה עם ערכי עידו ← פרופיל עם אותם ערכים בדיוק | ✅ עבר |
| `test_chat_profile_gives_same_analysis_as_demo` 🔒 | פרופיל מהשיחה עם ערכי עידו ← אותם ממצאים וסכומים כמו פרופיל ההדגמה | ✅ עבר |
| `test_chat_profile_changes_results` 🔒 | שכר וצבירה שונים בשיחה ← פער שונה בתוצאות (הפרופיל משפיע על הניתוח) | ✅ עבר |
| `test_single_skips_spouse_question` | מצב משפחתי רווק/ה ← לא נשאלת שאלה על בן/בת זוג | ✅ עבר |
| `test_invalid_answer_reasks_same_question` | תשובה לא תקינה לגיל ← אותה שאלה שוב, הערך לא נשמר | ✅ עבר |
| `test_unknown_fee_offers_help_then_continue_without` | 'לא יודע' לדמי ניהול ← הסבר איפה למצוא + אפשרות להמשיך בלי הנתון | ✅ עבר |
| `test_missing_fee_blocks_analysis` 🔒 | המשך בלי דמי הפקדה ← הפרופיל נוצר אבל הניתוח נחסם ומציין את השדה | ✅ עבר |
| `test_edit_field_from_summary` | תיקון שכר מהסיכום ← חוזר לשאלה, מעדכן וחוזר לסיכום | ✅ עבר |
| `test_restart_clears_answers` | 'התחל מחדש' ← כל התשובות נמחקות | ✅ עבר |
| `test_first_message_warns_against_real_data` | הודעת הפתיחה ← אזהרה לא להזין נתונים אמיתיים | ✅ עבר |

### 13 תצוגה ברורה ללא ידע פנסיוני

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_first_year_deposit_fees_by_hand` 🔒 | הפקדה 3,330 ₪ × 12 חודשים × 2.00% ← 799.2 ₪ דמי ניהול מההפקדות (מעוגל 799) | ✅ עבר |
| `test_first_year_accumulation_fees_within_hand_bounds` 🔒 | צבירה 420,000 ₪ ו-0.30% ← בין 0.30% מהצבירה ההתחלתית (1,260) לבין 0.30% מהצבירה המקסימלית האפשרית (≈1,426) | ✅ עבר |
| `test_total_is_sum_of_parts` 🔒 | סך דמי הניהול בשנה = בדיוק רכיב ההפקדות + רכיב הצבירה כפי שמוצגים (בלי הפרש עיגול גלוי) | ✅ עבר |
| `test_per_1000_and_per_100k_examples` 🔒 | 2.00% מההפקדות ← 20 ₪ מכל 1,000; 0.30% מהצבירה ← 300 ₪ בשנה מכל 100,000 | ✅ עבר |
| `test_examples_are_marked_as_facts_and_totals_as_estimates` | הדוגמאות לפי אחוזים ← עובדה; הסכום השנתי ← הערכה | ✅ עבר |
| `test_verdict_higher_than_all` 🔒 | עידו מול 5 קרנות זולות יותר ← 'גבוה מכולן' | ✅ עבר |
| `test_verdict_lower_when_cheapest` 🔒 🔕 | דמי ניהול זולים מכולם ← 'lower', בלי הזדמנות | ✅ עבר |
| `test_verdict_mixed_and_most` | קרן אחת זולה מתוך חמש ← 'mixed'; שלוש מתוך חמש ← 'higher_than_most' | ✅ עבר |
| `test_no_new_numbers_break_the_guard` | המספרים החדשים לא מופיעים בטקסט הסוכן ← הניתוח עדיין עובר את בדיקת המספרים | ✅ עבר |
| `test_insufficient_data_has_no_fee_amounts` | אין נתוני שוק ← אין סכומי דמי ניהול מוצגים (לא ממציאים) | ✅ עבר |
| `test_html_has_detail_window_and_term_buttons` | ה-HTML ← יש חלון פירוט (dialog), ומונחי הפרופיל הם כפתורים ולא רמזי עכבר בלבד | ✅ עבר |
| `test_every_inline_term_has_a_glossary_entry` | כל מונח שמסומן ב-data-term או ב-term() בקוד ← קיים במילון | ✅ עבר |

### 14 התחברות והרשאות

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_protected_route_list_is_not_empty` | רשימת הנתיבים המוגנים ← כוללת את נתיבי הנתונים (אחרת הבדיקה הבאה הייתה עוברת בלי לבדוק כלום) | ✅ עבר |
| `test_every_api_requires_login[GET-/api/profile]` 🔒 | כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר | ✅ עבר |
| `test_every_api_requires_login[POST-/api/profile/preview]` 🔒 | כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר | ✅ עבר |
| `test_every_api_requires_login[POST-/api/interview]` 🔒 | כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר | ✅ עבר |
| `test_every_api_requires_login[GET-/api/assumptions]` 🔒 | כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר | ✅ עבר |
| `test_every_api_requires_login[GET-/api/sources]` 🔒 | כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר | ✅ עבר |
| `test_every_api_requires_login[POST-/api/analyze]` 🔒 | כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר | ✅ עבר |
| `test_every_api_requires_login[POST-/api/what-if]` 🔒 | כל נתיב API (שאינו התחברות) ← 401 בלי משתמש מחובר | ✅ עבר |
| `test_register_signs_in_and_opens_api` 🔒 | הרשמה ← מחובר, וה-API נפתח | ✅ עבר |
| `test_password_is_never_stored_in_clear_text` 🔒 | קובץ המשתמשים ← מלח ו-hash בלבד, בלי הסיסמה | ✅ עבר |
| `test_session_cookie_flags` | עוגיית ההתחברות ← HttpOnly ו-SameSite=Strict | ✅ עבר |
| `test_logout_ends_session_on_server` 🔒 | אחרי התנתקות, גם עוגייה שנשמרה בצד ← 401 | ✅ עבר |
| `test_session_limit_is_longer_than_20_hours` | מגבלת הזמן של החיבור ← מעל 20 שעות (חריג WCAG 2.2.1) | ✅ עבר |
| `test_session_expires` | אחרי פקיעת הזמן ← 401 | ✅ עבר |
| `test_forged_cookie_rejected` | עוגייה מומצאת ← 401 | ✅ עבר |
| `test_wrong_password_and_unknown_user_look_the_same` 🔒 | סיסמה שגויה ומשתמש לא קיים ← אותה הודעה ואותו קוד | ✅ עבר |
| `test_login_after_logout_is_case_insensitive_on_username` | התחברות עם אותיות גדולות בשם המשתמש ← מצליחה | ✅ עבר |
| `test_duplicate_username_rejected` | שם משתמש תפוס ← 409 והשדה מסומן | ✅ עבר |
| `test_invalid_registration_names_the_field[ab-ZAMgsDovaP6GpzWO-username]` | קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש | ✅ עבר |
| `test_invalid_registration_names_the_field[has space-ZAMgsDovaP6GpzWO-username]` | קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש | ✅ עבר |
| `test_invalid_registration_names_the_field[<script>-ZAMgsDovaP6GpzWO-username]` | קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש | ✅ עבר |
| `test_invalid_registration_names_the_field[-ZAMgsDovaP6GpzWO-username]` | קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש | ✅ עבר |
| `test_invalid_registration_names_the_field[tester-1234567-password]` | קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש | ✅ עבר |
| `test_invalid_registration_names_the_field[tester-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx-password]` | קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש | ✅ עבר |
| `test_invalid_registration_names_the_field[longname1-longname1-password]` | קלט לא תקין ← 400, הודעה, ושם השדה לסימון נגיש | ✅ עבר |
| `test_hebrew_username_and_spaces_in_password_allowed` | שם משתמש בעברית וסיסמה עם רווחים ← מותר | ✅ עבר |
| `test_non_string_credentials_rejected` | ערכים שאינם טקסט ← 400 ולא קריסה | ✅ עבר |
| `test_lock_after_repeated_failures_and_release` 🔒 | 5 ניסיונות כושלים ← נעילה זמנית גם עם סיסמה נכונה; אחרי ההמתנה ← מצליח | ✅ עבר |
| `test_corrupt_users_file_fails_loudly` | קובץ משתמשים פגום ← שגיאה, ולא 'אין משתמשים' | ✅ עבר |
| `test_users_file_is_not_committed` | data/users.json ← ב-.gitignore | ✅ עבר |

### 15 נגישות

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_page_language_direction_and_title` | הדף ← lang=he, dir=rtl, וכותרת | ✅ עבר |
| `test_no_duplicate_ids` | אין שני אלמנטים עם אותו id (שובר תוויות וקוראי מסך) | ✅ עבר |
| `test_no_media_or_documents_without_a_review` | אין וידאו, שמע או קובצי מסמכים. מי שמוסיף כאלה חייב כתוביות/מסמך נגיש ולעדכן את ההצהרה | ✅ עבר |
| `test_zoom_is_not_blocked` | viewport ← לא חוסם הגדלה | ✅ עבר |
| `test_skip_link_targets_main` | קישור דילוג ← מוביל ל-main | ✅ עבר |
| `test_every_screen_has_one_h1` | כל מסך ← כותרת ראשית אחת | ✅ עבר |
| `test_every_form_control_has_a_label` | כל שדה ← label, aria-label או label עוטף | ✅ עבר |
| `test_every_button_and_link_has_a_name` | כל כפתור וקישור ← שם שקורא מסך יכול להקריא (לא רק סמל) | ✅ עבר |
| `test_images_have_alt` | כל תמונה ← alt | ✅ עבר |
| `test_icons_are_hidden_from_screen_readers` | כל סמל (Material Symbols), ב-HTML וב-JS ← aria-hidden | ✅ עבר |
| `test_no_positive_tabindex` | אין tabindex חיובי (שובר את סדר המקלדת) | ✅ עבר |
| `test_clickable_things_are_real_controls` | אין onclick על div/span; לחיצה רק על כפתורים וקישורים | ✅ עבר |
| `test_dialog_is_labelled` | חלון הפירוט ← aria-labelledby שמצביע על כותרת קיימת | ✅ עבר |
| `test_login_fields_support_password_managers` | שדות התחברות ← autocomplete, בלי חסימת הדבקה ובלי CAPTCHA | ✅ עבר |
| `test_login_errors_are_announced_and_linked` | שגיאות התחברות ← role=alert, aria-describedby, וסימון aria-invalid | ✅ עבר |
| `test_login_form_never_puts_password_in_url` | טופס ההתחברות ← method=post | ✅ עבר |
| `test_accessibility_statement_exists_and_is_reachable` | הצהרת נגישות ← קיימת, מקושרת מתחתית כל מסך, ומציינת תקן ומגבלות | ✅ עבר |
| `test_reduced_motion_and_focus_styles_exist` | CSS ← מכבד הפחתת תנועה ומגדיר סימון מיקוד | ✅ עבר |
| `test_text_contrast[ink-surface-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-surface-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-surface-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-canvas-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-canvas-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-canvas-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-tile-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-tile-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-tile-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-tile-2-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-tile-2-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-tile-2-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-surface-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-surface-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-surface-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-tile-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-tile-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-tile-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-surface-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-surface-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-surface-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-canvas-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-canvas-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-canvas-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-tile-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-tile-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-tile-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-tile-2-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-tile-2-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[muted-tile-2-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-surface-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-surface-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-surface-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-sky-bg-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-sky-bg-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-sky-bg-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-tile-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-tile-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[sky-ink-tile-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-surface-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-surface-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-surface-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-tile-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-tile-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-tile-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-ink-emerald-bg-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-ink-emerald-bg-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[emerald-ink-emerald-bg-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[amber-ink-amber-bg-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[amber-ink-amber-bg-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[amber-ink-amber-bg-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[danger-ink-danger-bg-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[danger-ink-danger-bg-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[danger-ink-danger-bg-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-surface-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-surface-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-surface-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-tile-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-tile-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-tile-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-orange-bg-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-orange-bg-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[orange-ink-orange-bg-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-orange-bg-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-orange-bg-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-orange-bg-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-orange-bg-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-orange-bg-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-orange-bg-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-peach-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-peach-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-peach-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-peach-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-peach-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[ink-2-peach-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[on-orange-orange-btn-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[on-orange-orange-btn-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[on-orange-orange-btn-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[on-orange-orange-hover-light]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[on-orange-orange-hover-dark]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_text_contrast[on-orange-orange-hover-high]` | צבעי טקסט ← ניגודיות 4.5:1 לפחות, בבהיר, בכהה ובניגודיות גבוהה | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-surface-light]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-surface-dark]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-surface-high]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-canvas-light]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-canvas-dark]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-canvas-high]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-tile-light]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-tile-dark]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[focus-tile-high]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[control-line-surface-light]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[control-line-surface-dark]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_focus_and_field_border_contrast[control-line-surface-high]` | סימון מיקוד ומסגרות שדות ← ניגודיות 3:1 לפחות | ✅ עבר |
| `test_menu_has_every_option_once` | תפריט הנגישות ← כל תשע האפשרויות, כל אחת פעם אחת | ✅ עבר |
| `test_menu_toggles_expose_state_in_words_and_aria` | כל מתג בתפריט ← aria-pressed ומלל מצב, ולא רק צבע | ✅ עבר |
| `test_menu_is_reachable_from_side_tab_and_keyboard` | תפריט ← לשונית בצד המסך, Alt+A (לפי מקש פיזי, עובד גם במקלדת עברית), ו-AltGr לא מפעיל | ✅ עבר |
| `test_menu_has_reset_statement_link_and_own_announcer` | תפריט ← איפוס, קישור להצהרה, והכרזה לקורא מסך בתוך החלון | ✅ עבר |
| `test_menu_preferences_apply_before_first_paint` | הקובץ של התפריט ← נטען ב-head בלי defer, כדי שההעדפות יחולו לפני הציור הראשון | ✅ עבר |
| `test_paused_animations_also_stop_scripted_motion` | 'עצירת אנימציות' ← משפיעה גם על הגרף ועל גלילה חלקה בקוד | ✅ עבר |
| `test_menu_is_described_in_the_statement` | הצהרת הנגישות ← מתארת את התפריט ואיך פותחים אותו | ✅ עבר |
| `test_side_tab_is_early_in_keyboard_order` | לשונית הנגישות ← הפריט השני ב-Tab, מיד אחרי קישור הדילוג (ולא בסוף העמוד) | ✅ עבר |
| `test_side_tab_does_not_cover_content` | לשונית קבועה בצד ← לתוכן נשמר רווח באותו צד במסכים צרים | ✅ עבר |
| `test_chart_can_shrink` | הגרף ← יכול להתכווץ, כדי שלא תהיה גלילה לצדדים בטקסט מוגדל | ✅ עבר |
| `test_every_icon_is_in_the_local_icon_font` | כל סמל שבשימוש ← קיים בגופן המקומי, אחרת מוצגת מילה באנגלית במקום סמל | ✅ עבר |
| `test_mascot_can_be_moved_without_dragging_and_respects_motion` | הסנאי ← כפתור עם שם, זז גם במקלדת, ועוצר עם 'עצירת אנימציות' | ✅ עבר |

### 16 פנייה בשם

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_greets_by_name_right_after_it_is_given` |  | ✅ עבר |
| `test_only_the_name_is_kept[\u05e7\u05d5\u05e8\u05d0\u05d9\u05dd \u05dc\u05d9 \u05d9\u05d5\u05e1\u05d9]` |  | ✅ עבר |
| `test_only_the_name_is_kept[\u05e9\u05de\u05d9 \u05d9\u05d5\u05e1\u05d9.]` |  | ✅ עבר |
| `test_only_the_name_is_kept[\u05d0\u05e0\u05d9 \u05d9\u05d5\u05e1\u05d9]` |  | ✅ עבר |
| `test_only_the_name_is_kept[\u05d4\u05e9\u05dd \u05e9\u05dc\u05d9 \u05d4\u05d5\u05d0 \u05d9\u05d5\u05e1\u05d9]` |  | ✅ עבר |
| `test_a_name_that_starts_like_a_prefix_is_not_cut` |  | ✅ עבר |
| `test_skipping_the_name_uses_no_name` |  | ✅ עבר |

### 17 כלים: מה אם והודעה לקרן

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_what_if_matches_an_independent_formula[1.0-0.1]` 🔒 | מה אם ← הצבירה בכל תרחיש תואמת נוסחה סגורה שחושבה בנפרד מהמנוע | ✅ עבר |
| `test_what_if_matches_an_independent_formula[0-0]` 🔒 | מה אם ← הצבירה בכל תרחיש תואמת נוסחה סגורה שחושבה בנפרד מהמנוע | ✅ עבר |
| `test_what_if_matches_an_independent_formula[2.0-0.3]` 🔒 | מה אם ← הצבירה בכל תרחיש תואמת נוסחה סגורה שחושבה בנפרד מהמנוע | ✅ עבר |
| `test_what_if_matches_an_independent_formula[3.5-0.45]` 🔒 | מה אם ← הצבירה בכל תרחיש תואמת נוסחה סגורה שחושבה בנפרד מהמנוע | ✅ עבר |
| `test_what_if_agrees_with_the_report` 🔒 | מה אם עם תנאי הקרן הזולה ← אותם מספרים כמו בדוח | ✅ עבר |
| `test_same_fees_give_no_gap_and_higher_fees_give_a_loss` | מה אם ← אותם תנאים: הפרש אפס. תנאים יקרים יותר: הפרש שלילי | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[None-0.1-deposit_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[1-0.1-deposit_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[True-0.1-deposit_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[-1-0.1-deposit_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[6.1-0.1-deposit_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[nan-0.1-deposit_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[1-None-accumulation_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_rejects_bad_fees_and_names_the_field[1-0.51-accumulation_fee_pct]` | מה אם ← ערך חסר, לא מספרי או מחוץ לטווח נדחה, עם שם השדה | ✅ עבר |
| `test_what_if_endpoint` | הנתיב ← תוצאה למחובר, 401 בלי התחברות, ו-400 כשהקלט שגוי | ✅ עבר |
| `test_message_quotes_only_backed_numbers` 🔒 | הודעה לקרן ← כל אחוז בה הוא דמי הניהול של המשתמש או הממוצע שפורסם, בלי סכומי הערכה | ✅ עבר |
| `test_no_message_without_a_reason_to_ask[kw0]` | אין נתוני שוק, הנתונים ישנים או שאין פער ← לא מוצעת הודעה | ✅ עבר |
| `test_no_message_without_a_reason_to_ask[kw1]` | אין נתוני שוק, הנתונים ישנים או שאין פער ← לא מוצעת הודעה | ✅ עבר |
| `test_no_message_without_a_reason_to_ask[kw2]` | אין נתוני שוק, הנתונים ישנים או שאין פער ← לא מוצעת הודעה | ✅ עבר |

### 17 קרן נוכחית

| מקרה | תיאור (קלט ← תוצאה צפויה) | תוצאה בפועל |
|---|---|---|
| `test_parse_fund_accepts_one_match[\u05d4\u05e8\u05d0\u05dc \u05e4\u05e0\u05e1\u05d9\u05d4-\u05d4\u05e8\u05d0\u05dc \u05e4\u05e0\u05e1\u05d9\u05d4]` | שם קרן מלא או חלקי שמתאים לקרן אחת ← הקרן הנכונה | ✅ עבר |
| `test_parse_fund_accepts_one_match[\u05d4\u05e8\u05d0\u05dc-\u05d4\u05e8\u05d0\u05dc \u05e4\u05e0\u05e1\u05d9\u05d4]` | שם קרן מלא או חלקי שמתאים לקרן אחת ← הקרן הנכונה | ✅ עבר |
| `test_parse_fund_accepts_one_match[\u05d0\u05e0\u05d9 \u05d1\u05d4\u05e8\u05d0\u05dc-\u05d4\u05e8\u05d0\u05dc \u05e4\u05e0\u05e1\u05d9\u05d4]` | שם קרן מלא או חלקי שמתאים לקרן אחת ← הקרן הנכונה | ✅ עבר |
| `test_parse_fund_accepts_one_match[  \u05de\u05d9\u05d8\u05d1  -\u05de\u05d9\u05d8\u05d1 \u05e4\u05e0\u05e1\u05d9\u05d4 \u05de\u05e7\u05d9\u05e4\u05d4]` | שם קרן מלא או חלקי שמתאים לקרן אחת ← הקרן הנכונה | ✅ עבר |
| `test_parse_fund_accepts_one_match[\u05d0\u05d9\u05e0\u05e4\u05d9\u05e0\u05d9\u05d8\u05d9-\u05d0\u05d9\u05e0\u05e4\u05d9\u05e0\u05d9\u05d8\u05d9 \u05e4\u05e0\u05e1\u05d9\u05d4 \u05de\u05e7\u05d9\u05e4\u05d4]` | שם קרן מלא או חלקי שמתאים לקרן אחת ← הקרן הנכונה | ✅ עבר |
| `test_parse_fund_rejects_unclear[\u05e4\u05e0\u05e1\u05d9\u05d4]` | שם שלא מתאים לקרן אחת ברשימה (או מתאים לכמה) ← נדחה, לא מנחשים | ✅ עבר |
| `test_parse_fund_rejects_unclear[\u05e7\u05e8\u05df]` | שם שלא מתאים לקרן אחת ברשימה (או מתאים לכמה) ← נדחה, לא מנחשים | ✅ עבר |
| `test_parse_fund_rejects_unclear[\u05e4\u05e0\u05d9\u05e7\u05e1]` | שם שלא מתאים לקרן אחת ברשימה (או מתאים לכמה) ← נדחה, לא מנחשים | ✅ עבר |
| `test_parse_fund_rejects_unclear[\u05d0]` | שם שלא מתאים לקרן אחת ברשימה (או מתאים לכמה) ← נדחה, לא מנחשים | ✅ עבר |
| `test_parse_fund_rejects_unclear[]` | שם שלא מתאים לקרן אחת ברשימה (או מתאים לכמה) ← נדחה, לא מנחשים | ✅ עבר |
| `test_parse_fund_rejects_unclear[\u05d4\u05e8\u05d0\u05dc \u05d5\u05db\u05dc\u05dc]` | שם שלא מתאים לקרן אחת ברשימה (או מתאים לכמה) ← נדחה, לא מנחשים | ✅ עבר |
| `test_parse_fund_without_list_rejects` | אין רשימת קרנות ← כל תשובה נדחית | ✅ עבר |
| `test_fund_question_asked_with_fund_names` | יש קרנות בנתוני השוק ← השאלה נשאלת אחרי הצבירה, עם הקרנות כתשובות מהירות | ✅ עבר |
| `test_fund_question_skipped_without_market_funds` | אין קרנות בנתוני השוק ← השאלה לא נשאלת | ✅ עבר |
| `test_chat_stores_fund_in_profile_and_unknown_is_rejected` | קרן מהרשימה ← נשמרת בפרופיל. קרן אחרת ← נדחית והשאלה חוזרת | ✅ עבר |
| `test_chat_skipping_fund_keeps_it_empty` | 'לא יודע' בשאלת הקרן ← ממשיכים בלי קרן, בלי נתון חסר | ✅ עבר |
| `test_own_fund_is_not_offered_as_an_alternative` | הקרן של המשתמש ← לא מופיעה בחלופות ולא בממצאי המעבר | ✅ עבר |
| `test_own_fund_stays_in_market_statistics` | הקרן של המשתמש ← נשארת בטווח ובחציון של השוק | ✅ עבר |
| `test_own_fund_calcs_use_the_market_average_of_that_fund` | קרן ג' (1.47% / 0.16%) ← own_dep ו-own_acc מהנתון, וחיסכון שנה ראשונה כמו בחישוב ישיר | ✅ עבר |
| `test_finding_when_paying_more_than_own_fund_average` | שילם יותר מהממוצע של קרנו ← ממצא בסיכון נמוך עם שם הקרן ופנייה אליה | ✅ עבר |
| `test_no_own_fund_finding_when_at_or_below_own_average` | משלם פחות מהממוצע של קרנו ← אין ממצא כזה | ✅ עבר |
| `test_unknown_or_missing_fund_behaves_like_before` | קרן שלא בנתוני השוק או בלי קרן ← התוצאה זהה לניתוח בלי קרן, עם הערה אם נבחרה קרן | ✅ עבר |
| `test_only_fund_in_market_is_not_excluded` | הקרן היחידה בנתוני השוק היא של המשתמש ← ממשיכים להשוות אליה, בלי קריסה | ✅ עבר |
| `test_own_fund_with_no_material_gap_to_others_still_reports_own_gap` | הקרן שלך הזולה ביותר ואתה משלם יותר ממנה ← ממצא הקרן הנוכחית מוצג, לא 'אין פער' | ✅ עבר |

🔒 = שדה קריטי · 🔕 = מקרה ביקורת להתראות שווא
