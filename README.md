# Interpretable and adaptive urban PM2.5 forecasting across time-series models

This repository contains experiments comparing SARIMAX, Prophet and NeuralProphet
for hourly PM2.5 forecasting in Beijing. The primary evaluation uses 23 weekly
forecast origins and 3,624 observed target hours, comparing weekly expanding refits
with frozen parameters and EWMA residual correction.

## Code and data archive

The versioned reproduction archive, including the study dataset and extraction
notebook, is available at https://doi.org/10.5281/zenodo.24945464 (version 1.1.0).
The original dataset archive remains at https://doi.org/10.5281/zenodo.23170178.
Use the archived dataset to reproduce the published results; new API requests can
return different values. The software archive includes its MIT license and
reproduction instructions. Provider data remain subject to their own terms.

## Experiment entry points

- [Corrected experiment notebook](revision/corrected/main_revision.ipynb): the experiments underlying the manuscript.
- [Experimental protocol](revision/corrected/PROTOCOL.md): preprocessing, fitting, scoring and analysis definitions.
- [Saved results](revision/corrected/reports/PHASE3_RESULTS.md): analyses of the corrected forecasts.
- [Validation selection](revision/corrected/artifacts/phase2/selection.json): candidate results and selected settings.
- [Data extraction notebook](weather_data_extraction.ipynb): API request parameters and extraction code; requires an `OPENWEATHER_API_KEY` environment variable. Requests are disabled by default.
- [Original experiment notebook](main.ipynb): the historical implementation, preserved separately from the corrected experiments.

## Repository layout

```text
revision/corrected/code/         Corrected experiment and analysis implementation
revision/corrected/config/       Experiment configurations
revision/corrected/artifacts/    Saved validation, forecasts, metrics and audits
revision/corrected/tests/        Scientific contract checks
revision/code/                  Earlier implementation
revision/artifacts/             Earlier experimental evidence
legacy/                         Earlier scripts and figures
```

See [experiment instructions](revision/corrected/README.md) before running code.
The earlier artifacts are retained for provenance and are not the primary
manuscript results. Local data, manuscript preparation and correspondence are
excluded from public Git tracking.

## Interpretation and limits

This is a retrospective Perfect Prognosis evaluation using actual future gas
covariates. Pollutant targets are API-derived estimates, not independently
verified station measurements. The API-derived concentrations differ markedly
from reported Beijing monitoring concentrations. Conditional regressor effects
do not establish causality, and the study does not demonstrate operational
forecasting skill with forecast gas inputs.
