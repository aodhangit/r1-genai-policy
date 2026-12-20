# Who Decides? Generative AI Policies at U.S. R1 Universities

**🌐 Interactive site: [aodhangit.github.io/r1-genai-policy](https://aodhangit.github.io/r1-genai-policy/)**

How are America's 187 R1 research universities handling generative AI? This project is a hand-coded dataset of every R1's AI policy, collected in summer 2025, plus a 2026 follow-up that rechecks each school. The website has a map of all 187 schools, a searchable policy explorer comparing each school's 2025 and 2026 policies, and charts of the patterns.

## Key findings

**Summer 2025 baseline (all 187 R1s)**
- **98% (183 of 187)** had public guidance on generative AI.
- **94% let individual instructors decide** whether students may use AI (96% of public and 88% of private R1s).
- **71% named ChatGPT** specifically. Gemini (34%), Copilot (20%) and Claude (15%) came up far less often.
- Most policy documents date from 2023–2024, right after ChatGPT's release.

**2026 recheck (in progress: 20 of 187 so far, random sample)**
- **4 of 18** schools with a live source say AI is **prohibited unless the instructor allows it.**
- **6 of 18 require students to disclose** AI use.
- **4 of 18 point users to campus-licensed AI tools** (e.g., Microsoft Copilot, Google Gemini, U-M GPT).
- **6 of 18 discourage or don't license AI-writing detectors**, and none endorse them.
- **2 of 20** of the 2025 sources no longer contain AI guidance.

![Policy approaches](figures/permissiveness.png)

## Data

| File | Contents |
|---|---|
| `data/raw/r1_genai_policies_raw.csv` | Original summer 2025 dataset (one row per institution; Carnegie fields + policy coding) |
| `data/raw/r1_genai_policies_2026_batch*.csv` | 2026 recheck, one file per batch |
| `data/processed/r1_genai_policies_clean.csv` | Cleaned 2025 data with standardized columns |
| `data/processed/locations.csv` | City coordinates for the map (GeoNames) |
| `docs/` | The website (served by GitHub Pages) |

### 2026 codebook
| Variable | Values |
|---|---|
| `default_rule` | `prohibited` / `instructor_decides` / `allowed` / `not_stated`: what applies when the instructor says nothing |
| `disclosure` | `required` / `recommended` / `not_stated` |
| `detectors` | `discouraged` / `not_used` / `used` / `not_mentioned`: stance on AI-writing detectors |
| `campus_tools` | AI tools the university licenses (semicolon-separated) |
| `privacy_warning` | Whether the guidance warns against entering confidential data |
| `quote` | Short verbatim evidence from the source (≤ 12 words) |
| `review_note` | Anything that needs a human check |

## Method

**2025:** every R1 in the 2025 Carnegie Classifications. I searched each institution's website for official guidance and coded it on 13 variables.

**2026:** each source is revisited in random batches. The first coding pass is AI-assisted, and every code is reviewed by hand against the source. Items flagged in `review_note` are resolved before a batch is final.

**Data quality fixes:** the UT Austin and UT Dallas policy records were swapped, and UMBC's 2025 link pointed to UMD College Park. Both are fixed. About 20 hand-typed permissiveness labels were standardized, and mixed date formats were converted to years.

## Reproduce it

```bash
pip install -r requirements.txt
python src/clean.py            # clean the 2025 data
python src/geocode.py          # map coordinates (needs geonamescache)
python src/analyze.py          # summary charts in figures/
python src/build_site_data.py  # merge 2025 + 2026 -> docs/data.json
python src/build_site.py       # build docs/index.html
```

## Limitations

- AI policies are spread across many offices. Each school is coded from its most authoritative page found, which may not capture every rule.
- Coding permissiveness involves judgment. The 2026 variables were designed to be more objective.
- The 2025 data didn't record the default rule separately, so some "changes" may reflect better measurement rather than policy change.

## Credits

The 2025 dataset was built by **Aodhan Kawakyu-O'Connor** as a research assistant at the University of Rochester's Warner School of Education (May–Aug 2025). The cleaning, the 2026 recheck and the website are independent work.
