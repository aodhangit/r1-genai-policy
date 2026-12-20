# Project notes for Claude Code

Dataset + website on generative AI policies at all 187 U.S. R1 universities, by Aodhan (Ao) Kawakyu-O'Connor. Ao is a coding beginner, so explain changes in plain English.

## Pipeline
clean.py -> geocode.py -> analyze.py -> build_site_data.py -> build_site.py
Edit `src/site_template.html`, never `docs/index.html`. Rebuild after every change.

## 2026 recheck
- New batches go in `data/raw/r1_genai_policies_2026_batchN.csv` with the same columns as batch1.
- Code only from the source page; keep quotes to 12 words or fewer; flag anything uncertain in review_note.
- Ao reviews every batch against the sources before it is treated as final.

## Before publishing
- Ao needs his Warner School supervisor's OK to share the 2025 dataset publicly.
