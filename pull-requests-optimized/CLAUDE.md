# Demo Environment Dataset — Pull Requests

## Purpose

This directory contains JSON files representing pull request data for a demo environment. The data is used to showcase AI coding tool impact analysis in the Jellyfish UI. The "original" files are the unmodified source data; the "modified" files have been transformed to tell a specific narrative for demos.

## Files

- `*original.json` — Source data, do not modify
- `*modified.json` — Transformed data for demo use
- `transform.py` — The Python script that generates modified files from originals

### File mapping

| File | Tool Code | Description |
|---|---|---|
| `alltools*.json` | All | Aggregated view — PRs can have multiple tools |
| `claude*.json` | CLD | Claude-only view |
| `copilot*.json` | GC | GitHub Copilot-only view |
| `cursor*.json` | CURS | Cursor-only view |
| `amazonq*.json` | AQ | Amazon Q-only view |
| `gemini*.json` | GEM | Gemini-only view |
| `windsurf*.json` | WDS | Windsurf-only view |

## Data Schema

Each file is a JSON array of PR objects:

```json
{
  "id": "184251",
  "personId": "73586",
  "title": "implement seamless web-readiness",
  "cycleTimeHours": 47.12,
  "issueCycleTimeHours": 126.55,
  "workTimeHours": 0.0,
  "size": "small|large",
  "codeComplexity": "simple|complex",
  "reviewComplexity": "uncontroversial|controversial",
  "mergedDate": "2025-12-04",
  "assistedByCodingTool": false,
  "assistedByReviewTool": false,
  "codingTools": [],
  "reviewTools": [],
  "prInteractionTools": [],
  "selfIdentifiedTools": [],
  "configCodingTools": [],
  "configAssistedByCodingTool": false,
  "repoName": "fraud"
}
```

### Key fields for transformation

- `assistedByCodingTool` / `configAssistedByCodingTool` — Both must be set to `true` for AI-assisted PRs
- `codingTools` / `configCodingTools` — Both must contain the same tool code(s): `CLD`, `GC`, `CURS`, `AQ`, `GEM`, `WDS`
- `issueCycleTimeHours` — Time from issue creation to PR merge (used for "issue cycle time" metric)
- `cycleTimeHours` — Time from PR open to PR merge (used for "PR cycle time" metric)
- `size` — `small` or `large`
- `codeComplexity` — `simple` or `complex`
- `reviewComplexity` — `uncontroversial` or `controversial`

### How the UI calculates metrics

- **Issue cycle time** and **PR cycle time** are displayed as **medians** (not averages)
- Percentages (e.g., "17% faster") are calculated as: `(noAI_median - AI_median) / noAI_median * 100`
- Size/complexity breakdowns show counts of each category split by AI-assisted vs not
- Per-tool file views only show PRs where that tool is in `codingTools`; the alltools file shows all

## Dataset Stats

- **2,888 total PRs** across 6 months (currently Oct 2025 – Mar 2026, shifted forward as needed)
- **64 unique developers**, **37 unique repos**
- PRs per month (in order): 552, 509, 324, 566, 467, 470

## Demo Narrative

### Tool hierarchy (best to worst)

1. **Claude (CLD)** — Best overall. Strongest issue cycle time improvement, minimal PR slowdown.
2. **Cursor (CURS)** — Strong second. Good developer experience.
3. **Copilot (GC)** — Solid, established. First to market, wide adoption, decent metrics.
4. **Amazon Q (AQ)** — Respectable middle of the pack. Steady performer. (Note: Amazon is a close partner — do not position negatively.)
5. **Windsurf (WDS)** — Underperformer. Integration friction, enablement challenges.
6. **Gemini (GEM)** — Weakest. Significant PR slowdown, negligible issue improvement. Codebase compatibility gaps.

### Adoption story by month

| Month | Story | AI % |
|---|---|---|
| Sep 2025 | Copilot early adoption only | ~13% |
| Oct 2025 | Copilot steady, Cursor trial begins | ~17% |
| Nov 2025 | Experimentation phase — multiple tools tried | ~27% |
| Dec 2025 | Continued experimentation, Claude growing | ~30% |
| Jan 2026 | Big Claude surge, others stabilize | ~48% |
| Feb 2026 | Claude dominant, Copilot still strong | ~57% |

### Cycle time targets (per-tool file view medians)

Non-AI baseline: ~5.79 days issue, ~2.00 days PR

| Tool | Issue (AI) | Issue % faster | PR (AI) | PR % slower |
|---|---|---|---|---|
| Claude | 4.34d | 23% | 2.15d | 4% |
| Cursor | 4.55d | 18% | 2.26d | 10% |
| Copilot | 4.92d | 12% | 2.21d | 7% |
| Amazon Q | 5.10d | 7% | 2.24d | 8% |
| Windsurf | 5.33d | 3% | 2.36d | 14% |
| Gemini | 5.50d | ~0% | 2.44d | 18% |
| **All Tools** | **4.82d** | **17%** | **2.21d** | **11%** |

### Research-backed narrative

- Issue cycle time generally **improves** with AI tooling (devs write code faster)
- PR cycle time sometimes **increases** because of:
  - Larger PRs (AI helps produce more code per PR)
  - More complex PRs (AI enables tackling harder problems)
  - More scrutiny on AI-generated code in reviews
- This is reflected in the size/complexity distributions:

| Attribute | AI-Assisted | Non-AI | Gap |
|---|---|---|---|
| Large PRs | 65% | 40% | +25pp |
| Complex code | 78% | 60% | +18pp |
| Controversial reviews | 38% | 18% | +20pp |

### Dual-tool PRs

~12% of AI-assisted PRs have 2 tools assigned (e.g., someone using Copilot + Claude). These appear with both tools in the alltools file but only their respective tool in per-tool files.

## Monthly date shift procedure

The demo environment defaults to "last 6 months". When the month rolls over, the oldest month falls out of range and the newest month is empty. To fix this, shift all dates forward by 1 month.

**IMPORTANT: Do NOT re-run `transform.py`.** The modified files contain carefully tuned PR selections, tool assignments, and cycle time values. Re-running the transform will re-randomize everything and produce different metric values, even with the same seed, because PRs land in different month buckets after the shift.

### What to shift

1. **`*modified.json` files (7 files)** — Shift only the `mergedDate` field on each PR forward by 1 month. Do NOT change any other fields (`cycleTimeHours`, `issueCycleTimeHours`, `assistedByCodingTool`, `codingTools`, `size`, `codeComplexity`, `reviewComplexity`, etc.).

2. **`*original.json` files (7 files)** — Same as above, shift only `mergedDate` forward by 1 month.

3. **`stories/ai-impact-master.json`** — The story file used by the Chrome extension. Within this file:
   - **Intercepts 6–12 (PR data)**: Replace `responseBody` with the contents of the corresponding updated `*modified.json` file. Only update `responseBody`, not `originalResponseBody`.
   - **Intercepts 0–5 (weekly-adoption, people, resolved-issues, accepted-lines)**: Shift all date values in `responseBody` forward by 1 month. Only update `responseBody`, not `originalResponseBody`.

### File-to-intercept mapping for PR data

| Intercept | Name | Tool param | Source file |
|---|---|---|---|
| 6 | All PR's | ALL | `alltoolsmodified.json` |
| 7 | AQ PR's | AQ | `amazonqmodified.json` |
| 8 | GEM PR's | GEM | `geminimodified.json` |
| 9 | CURS PR's | CURS | `cursormodified.json` |
| 10 | GC PR's | GC | `copilotmodified.json` |
| 11 | WDS PR's | WDS | `windsurfmodified.json` |
| 12 | CLD PR's | CLD | `claudemodified.json` |

### Date shift logic

When shifting a date forward by 1 month, clamp the day to the max days in the new month (e.g., Jan 31 becomes Feb 28).

### `transform.py` and `ADOPTION` dict

`transform.py` is only needed if you want to regenerate the dataset from scratch (new PR selections, new randomization). If you do re-run it, you must also shift the `ADOPTION` dict keys to match the new month range. But for routine monthly shifts, do NOT use it.

## How to regenerate from scratch

The transformation is driven by `transform.py`. Key parameters to modify:

- `ADOPTION` dict — controls how many PRs per tool per month
- `TOOL_TARGETS` dict — controls target median cycle times per tool
- `PR_SCALE` — multiplier to inflate PR cycle time baseline (currently 2.3588, giving ~2.0 day non-AI median)
- Size/complexity target percentages are in the `adjust_distribution` calls (step 4 of the script)
- `random.seed(42)` — change seed to get different PR selections while keeping the same distribution targets

Run: `python3 transform.py` from this directory.

**Warning:** Re-running the transform will produce different metric values than the current dataset. Only do this if you intentionally want to create a new baseline.

## Reference

The Jellyfish AI Engineering Trends Report (Q1 2026) was used as directional input:
- 63% median AI adoption across companies (our demo: 57% in Feb)
- 2x PR throughput for top AI adopters
- Revert rate increases slightly (7-11%) with higher adoption — supports the "PR cycle time increase is appropriate scrutiny" narrative
