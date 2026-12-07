# Corrected-input forecasting experiments

This directory contains the experiments underlying the manuscript. The primary
comparison covers 23 weekly forecast origins and 3,624 observed target hours.
The saved evidence records 128 successful tasks and one broad-input SARIMAX
control that failed bounded convergence and is excluded from comparisons.

## Organization

- [main_revision.ipynb](main_revision.ipynb): notebook entry point.
- [PROTOCOL.md](PROTOCOL.md): preprocessing, validation, training and scoring rules.
- `code/` and `config/`: implementation and recorded settings.
- `artifacts/phase1/`: source/input audit and training-only feature analysis.
- [artifacts/phase2/selection.json](artifacts/phase2/selection.json): validation candidates and selected configurations.
- `artifacts/coverage_reconsideration/`: primary two-regime forecast matrix and the complete-context sensitivity.
- `artifacts/phase3/`: downstream analyses, tables, figures and postfit audit.
- [reports/PHASE3_RESULTS.md](reports/PHASE3_RESULTS.md): saved analysis results.

Four chemically invalid predictor values are masked as missing in a working
calendar. The raw CSV and PM2.5 targets are preserved. Calendar gaps, causal
inference-history filling, observed-hour scoring and actual future gas inputs
are defined in the protocol. The evaluation is retrospective Perfect Prognosis,
not a demonstration of operational forecast skill.

## Reproduction

For the versioned dataset, dependencies and reproduction instructions, use the
archive at https://doi.org/10.5281/zenodo.24945464. The raw dataset belongs in
`data/beijing.csv` at the project root. Run commands from the project root using
the study environment described in `requirements-observed.txt`; this dependency
record is not a portable lockfile.

The model-fitting pipeline is `bash revision/corrected/run_after_validation.sh`.
To regenerate saved-output analyses and evidence checks without model fitting,
use `bash revision/corrected/run_analysis.sh`. Read the scripts before execution;
they write outputs. Existing failures and recoveries are retained in the saved
evidence and should not be silently treated as successful fits.

The original notebook and earlier artifacts are retained outside this directory
as pre-correction records. The study's provenance and station-validation
limitations remain applicable.
