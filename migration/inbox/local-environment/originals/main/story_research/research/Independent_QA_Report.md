# Independent quality assurance checks

Viral Content Intelligence · v1.0 · December 20, 2026

**Result:** Ready to use as a first-pass research and ideation package. Volume targets are partially met. Do not use this as a platform prevalence dataset or causal analysis.

## Completed and checked

- Workbook contains the 14 requested tabs and four support tabs for score weights, historical metrics, hook overlap and rejected metrics. Filterable tables, frozen identifiers, clickable source/Reel links, and Dashboard navigation were checked. The editorial order and evidence gate are fixed in v1.0; numeric scores, weights, coverage and tiers recalculate.
- All 21 named machine-readable or playbook files are present in the ZIP. It also includes separate research summary, immediate leads, question responses, creator watchlist, sources, metric exclusions and QA. The ZIP extracts cleanly and the manifest enumerates the included files. CSV, JSON and JSONL were parsed outside the export code and joined by stable IDs.
- Rechecked all 183 accepted native view snapshots from the evidence ledger: a single parseable value counted as views; engagement captures were separate. Four malformed or ambiguous native sightings were rejected. The valid Instagram views in the database match usable native snapshots row for row. One raw `1M` label is explicitly on the boundary and not counted in confirmed viral totals.
- Reconciled 394 unique shortcodes, 151 screened records and 27 narrative reviews, 20 of which have native view evidence. Reviewed primary Hook ID occurrence counts reproduce the catalog. Five unique below-500K comparison Reels were used, with two comparisons sharing one lower example. No ad, course promo, quote loop or tutorial was included as a lower-performing narrative control.
- Linked records use observed URLs. Direct URL paths and shortcodes were checked for consistency, including distinguishing `/p/` discovery links from `/reel/` rows. This was not a live re-open of every catalog lead. Review coverage and source access are labeled per row.
- Four date conflicts were preserved rather than harmonized (V0009, V0019, V0032, V0314). Each is excluded from age calculations. Some historical examples lack reliable publication dates or capture times.
- Independently recomputed 40 score, coverage, floor and tier cells across the 10 concepts from the exported component data. Recalculated the workbook using another spreadsheet application and matched stored values. Default weights sum to 100. The individual hook rubric also sums to 100 but is not the opportunity model.
- Visually reviewed the Dashboard, Hook Master, Narrative Breakdowns, Comparisons and Opportunity views. Main tables are designed for an interactive sheet; the default print area prioritizes the core columns. Exact links, all detail columns and export rows remain in the workbook and package.
- No raw creator media, expiring media URLs, account credentials, copied transcripts or internal analytics are included. `Internal_Content_Performance.jsonl` is intentionally empty and the worksheet is a blank template.

## Partial or unavailable

| Requirement | First-pass result |
|---|---|
| 300–500+ screened | 394 candidates, 151 screened. The other 243 are discovery-only and will not be relabeled as screened. |
| 30–50 distinct qualified hooks | 19 analyst-coded primary families. Single examples remain low confidence, and no superficial variants were added as new families. |
| 3–5 examples per recurring hook | Up to three reviewed examples per family; most have one or two. More creators and matched examples are needed. |
| 30–50+ viral and 30–50+ lower comparisons | 10 reviewed native-verified viral Reels; eight comparison rows including one both-viral counterexample; five distinct below-500K comparison Reels. Seven total reviewed narratives were below 500K. |
| 15–30 emerging creators | Six profiles at or below 100K, three with reviewed narrative examples. Provisional leads are not presented as qualified story creators. |
| Detailed verbatim or partly timed scripts | 27 original timestamped breakdowns; no authorized verbatim exports. A subset of script character/action subfields are captured in beat summaries rather than exhaustively coded as independent variables. |
| Retention, shares, saves, sponsorship and internal feedback | Unavailable; not inferred from public engagement. No complete authorized demographic or channel analytics. |
| Historical coverage and reuploads | Selective, with missing dates. Deduplicated by shortcode; a comprehensive cross-account near-duplicate/reupload scan is not complete. |

## Method limits and priorities

This is a nonrandom discovery scan and selected editorial comparison sample. Publishers tend to surface winners, accessible profiles were unevenly sampled, ages vary and smaller creators are not proportional to the Instagram population. Current follower counts are not follower counts at posting. Views can reflect repeat plays, distribution and promotion. Selection prevents credible virality rates, saturation scores, increasing or declining trend labels, genre optimum estimates, and AI production advantage estimates. Do not conflate these limitations with zero evidence about specific structural tests.

Next pass: add a consecutive, genre- and size-matched creator cohort. Verify publication timestamps and account for exposure age at 24h, 7d and 30d. Increase the under-50K and conventional animation cohorts, plus unfamiliar language and topic lanes. Run the first original pilots and use only authorized first-party analytics to calibrate the hook rubric. No independent third-party audit of source availability or platform metrics was performed; the independent check is a separate readback and calculation pass against the saved evidence.
