# Data dictionary

All dates use ISO-compatible strings unless a raw display field is explicitly named. `research_date_local` is America/New_York; `publication_utc`, `views_collected_utc` and `collected_utc` are UTC when recorded. JSON null / CSV empty / workbook NA mean unavailable or not applicable (not zero). Boolean Yes/No in Excel maps to JSON true/false. CSV list and object fields are serialized JSON. Strings with formula prefixes may be protected with a leading apostrophe for spreadsheet safety. Use the raw observed link and shortcode for identity.

| Field or key | Meaning |
|---|---|
| `video_id`, `shortcode` | Stable `V####` record key and external Instagram identifier. One row per shortcode; reuploads not automatically equivalent. |
| `hook_id` | Primary H-ID of a coded narrative (at most one); `secondary_tags` represent non-exclusive observed mechanisms. |
| `creator_id` | C-ID bound to a handle. Watchlist profiles are only the 12 natively reviewed accounts; lead IDs do not prove active profiles. |
| `script_id` | S-ID foreign key to `Script_Library.jsonl`; no full verbatim transcript. |
| `framework_id`, `opportunity_id` | F-ID for beat templates; O-ID for an original testable concept. |
| `comparison_id`, `failure_id`, `source_id`, `run_id` | P-ID comparison, X-ID anti-pattern, E-ID observed URL (reusable across rows), R-ID research run. |
| `analysis_status` | Discovery only, metric screened, metadata screened, excluded after screening or narrative reviewed. Separate from whether the original source quotes a view figure. |
| `verification_status` | Fully verified (narrative + native metric), metrics verified, content verified, partially verified or unverified lead. |
| `views_display`, `instagram_views`, `view_precision` | Raw Instagram view count, approximate numeric value if display is abbreviated, and accuracy category. Distinct from likes/comments and third-party claims. |
| `viral_band` | Display-based bands at 25M, 10M, 5M, 1M, 500K, 100K and 10K. Exactly displayed `1M` is a boundary case, not counted as confirmed 1M+. |
| `age_days` | Whole local calendar days since consistent publication date. Date conflict yields null. `publication_display` preserves the date visible in Instagram metadata, which can differ from timestamp-to-New-York conversion. |
| `creator_grid_median`, `creator_grid_n` | Target-excluded non-pinned visible grid comparison. Min 10 and max 15 valid rows, mixed unverified narrative eligibility. |
| `views_per_current_follower`, `creator_grid_multiplier` | Normalized views divided by current observed followers or eligible grid median, respectively. Not conversion, reach probability or causal effect. |
| `likes_to_views`, `comments_to_views`, `available_engagement_to_views` | Engagement counts divided by approximate views, where all inputs are available. May come from separate captures. Never a full engagement rate where shares/saves are missing. |
| `lifetime_views_per_day` | Approximate views / elapsed whole days, descriptive and null for same-day or inconsistent publication date. |
| `conflict_at_s`, `first_payoff_at_s`, `timestamped_beats` | Approximate editorial markers from sampled playback. Never measured viewer retention. |
| `ai_class`, `ai_confidence`, `ai_evidence` | Per-Reel label and basis. Production components recorded separately only when documented. |
| `known_weight`, `priority_score`, `floor_score` | Sum of weights with component values; known-weight-normalized editorial score; earned share across all weights if unscored parts contribute nothing to floor. Coverage is not an estimated outcome. |
| `snapshot_id` | M-ID identifies one capture; use metric name to distinguish native views from labeled direct-post engagement. |
| `Internal_Content_Performance.jsonl` | Zero rows is valid. Future observations append by internal video, platform, timestamp and metric evidence. See workbook tab 11 for input fields. |

`Video_Database.csv`, `Script_Library.jsonl`, `Evidence_Sources.csv` and `Historical_Metrics.jsonl` are source tables. `Content_Knowledge_Base.json` is an index of the reviewed cohort, not a replacement for those sources. The narrative count excludes advertisements, demos and quote-only loops even if their grid counts are high.
