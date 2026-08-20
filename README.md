
## 🛠️ Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.10+ | Core language |
| MIMIC-IV Demo (PhysioNet) | Real, de-identified clinical dataset |
| NVIDIA Nemotron (via OpenRouter) | Diagnostician / Auditor LLM (provider 1) |
| Groq (Llama-3.3-70B) | Diagnostician / Auditor LLM (provider 2) |
| pandas | Dataset assembly and CSV export |
| matplotlib / seaborn / SciencePlots | Result figures |

## 📊 Results

| Metric | v1 Auditor | v2 Auditor |
|---|---|---|
| Evaluation cohort | 42 patients | 100 patients |
| Bias-flagging criteria | Language only | Language + recommendation completeness |
| Cases flagged as biased | 0 (0%) | 45 (45%) |

**Reliability test** (3 repeated runs, identical patient input):

| Scoring method | Consistency |
|---|---|
| Raw-text (exact string match) | 30% |
| Semantic (canonical category match) | 100% |

## 🗺️ Roadmap

- [x] Real MIMIC-IV Demo data pipeline (no fabricated fields)
- [x] Two-agent Diagnostician + Auditor architecture
- [x] v1 → v2 Auditor prompt refinement, measured improvement
- [x] Multi-provider support (NVIDIA / Groq) with resumable batch processing
- [x] Semantic reliability testing methodology
- [ ] Validate against the full credentialed MIMIC-IV database
- [ ] Extend Auditor to additional clinical domains beyond diabetes-risk
- [ ] Larger-scale, multi-patient reliability study

## ⚠️ Notes

- Uses the **MIMIC-IV Clinical Database Demo**, not the full MIMIC-IV database — chosen specifically because it requires no credentialed access, keeping this reproducible without institutional approval.
- **Income level is intentionally left `null`** for every patient — MIMIC-IV Demo has no such field, and no proxy for it was invented.
- Due to free-tier API rate limits, the 100-patient cohort was processed across two LLM providers (NVIDIA and Groq); a consistent Auditor prompt version was applied uniformly regardless of provider. See the accompanying paper's Discussion section for details.
- Raw MIMIC-IV data files are not included in this repository (see `.gitignore`) — download separately from [PhysioNet](https://physionet.org/content/mimic-iv-demo/).

## 👤 Author

**Muhammad Saqib Latif** — [@saqibjutt4544-maker](https://github.com/saqibjutt4544-maker)
Open to internship/entry-level ML and AI opportunities.

## 📄 License

This project is licensed under the MIT License — free to use, modify, and build on it.