# Coordination Debt Index (CDI)

Companion materials for **_The Coordination Debt Index: A Measurement Proposal for AI-Assisted Knowledge Work_**.

The paper proposes CDI as a way to describe coordination burdens that persist after AI-assisted artifacts enter interdependent work. CDI is a **candidate formative index**, not a validated scale. This repository provides the formula, definitions, a reproducible worked example, and a starter data schema for empirical testing.

> **Paper:** SocArXiv link/DOI will be added after moderation: `PAPER_URL_PENDING`

## Definition

**Coordination debt** is avoidable future effort or performance loss arising from unresolved dependencies that are introduced or amplified when AI-assisted artifacts enter interdependent work.

Ordinary review, useful exploration, independent replication, and documented disagreement are not debt merely because they require time. An event should be counted only when evidence shows that it leaves avoidable work or risk beyond the point at which the dependency should reasonably have been resolved.

## Five dimensions

| Code | Dimension | Burden carried forward | Example indicators |
|---|---|---|---|
| `V` | Verification | Unresolved doubt about correctness, safety, or fitness | repeated validation, later correction, unplanned approval, verification queue age |
| `R` | Reconciliation | Incompatibility among artifacts, decisions, or branches | integration rework, contradictions, reversals, unresolved conflicts |
| `O` | Ownership | Missing or ambiguous accountability | unowned artifacts, handoff churn, unresolved exceptions, ownership-related delay |
| `P` | Provenance | Missing source, assumption, version, or rationale | absent evidence links, stale claims, rationale-recovery time, undocumented changes |
| `D` | Duplication | Redundant or superseded work requiring later handling | overlapping artifacts, duplicate implementation, conflicting versions, retirement effort |

The dimensions are formative: they represent different mechanisms and need not correlate strongly.

## Formula

Choose an observation unit (i), such as a `team-workflow-week`, and a comparison stratum (s), such as the same workflow and task-complexity band.

For each indicator (j), orient higher values toward greater burden and calculate:

```text
z_ijs = (x_ijs - median(x_js)) / IQR(x_js)
```

For the indicators (J_k) assigned to component (k):

```text
C_ik = average(z_ijs for j in J_k)
```

Aggregate the five component scores:

```text
CDI_i = sum(w_k * C_ik for k in V,R,O,P,D)
```

The transparent default is equal component weights, `w_k = 0.2`. Equal weights are a starting assumption, not a claim that the five costs are economically equal.

Because normalization is relative, `CDI = 0` means the observation is at its comparison-stratum center. It does **not** mean that no coordination debt exists. A CDI of `0.50` does not mean "50% more debt."

## Worked example

The file [`examples/worked_example.csv`](examples/worked_example.csv) contains one observation with these normalized component scores:

| V | R | O | P | D | CDI |
|---:|---:|---:|---:|---:|---:|
| 1.00 | 0.50 | -0.20 | 0.80 | 0.40 | **0.50** |

Calculation:

```text
CDI = 0.2 * (1.0 + 0.5 - 0.2 + 0.8 + 0.4) = 0.50
```

Reproduce it with Python 3 (no external packages required):

```bash
python src/calculate_cdi.py examples/worked_example.csv
```

Expected output:

```text
observation_id=team-a__workflow-x__2026-w30 stratum=workflow-x__medium
V=1.000 R=0.500 O=-0.200 P=0.800 D=0.400 CDI=0.500 coverage=5/5
```

## Data template

Copy [`data/cdi_indicator_template.csv`](data/cdi_indicator_template.csv) and add one row per indicator and observation.

For a simpler team pilot, copy [`data/team_cdi_template.csv`](data/team_cdi_template.csv). It includes one suggested indicator for each CDI dimension and is the easiest starting point for a weekly team/workflow measurement.

```bash
cp data/team_cdi_template.csv my_team_week.csv
```

On Windows PowerShell:

```powershell
Copy-Item data\team_cdi_template.csv my_team_week.csv
```

Fill in:

- `observation_id`: for example `team-a__onboarding__2026-w30`
- `stratum`: for example `onboarding__medium`
- `value`: the observed value for that week/workflow
- `stratum_median`: comparison median for that same indicator and stratum
- `stratum_iqr`: comparison interquartile range for that same indicator and stratum
- `evidence_note`: short non-sensitive note showing where the value came from

Then calculate:

```bash
python src/calculate_cdi.py my_team_week.csv
```

| Column | Meaning |
|---|---|
| `observation_id` | Stable identifier for the declared unit of analysis |
| `stratum` | Comparable workflow/task-complexity group |
| `component` | One of `V`, `R`, `O`, `P`, `D` |
| `indicator` | Pre-registered indicator name |
| `value` | Observed raw value |
| `stratum_median` | Median for this indicator within the stratum |
| `stratum_iqr` | Interquartile range within the stratum |
| `direction` | `1` if higher raw values mean more burden; `-1` if they mean less burden |
| `include` | `1` to include the row; `0` to exclude it under a pre-registered rule |
| `evidence_note` | Non-sensitive audit note or reference to supporting evidence |

Before analysis, pre-register the unit, strata, indicator directions, winsorization, zero-IQR handling, missing-data rules, minimum component coverage, weights, and exclusions. The included calculator rejects zero/negative IQRs and incomplete five-component observations; it intentionally does not invent preprocessing choices.

Report the five-component vector, raw indicators, stratum, coverage, uncertainty, and outcome measures alongside the aggregate. Do not use CDI to rank individual workers.

## Repository structure

```text
.
|-- CITATION.cff
|-- LICENSE
|-- README.md
|-- data/
|   `-- cdi_indicator_template.csv
|   `-- team_cdi_template.csv
|-- examples/
|   `-- worked_example.csv
`-- src/
    `-- calculate_cdi.py
```

## Related work

[HAIF](https://github.com/AthiraSPillai/haif) is the author's ongoing open-source work on versioning, evaluating, and governing AI behavior. It is a possible implementation environment for future CDI-compatible instrumentation. HAIF is not empirical validation of CDI.

## Citation

Citation metadata is provided in [`CITATION.cff`](CITATION.cff). Replace `PAPER_URL_PENDING` and `DOI_PENDING` after SocArXiv moderation, then create a tagged repository release so GitHub can expose a stable software citation.

## Status

Research prototype. The component taxonomy, coding rules, reliability, validity, weighting, and predictive value require empirical testing.
