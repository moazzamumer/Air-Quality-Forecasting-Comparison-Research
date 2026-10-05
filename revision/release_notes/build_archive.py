#!/usr/bin/env python3
"""Assemble the current experimental software release without changing the study."""
from pathlib import Path
import hashlib
import json
import re
import shutil
import subprocess
import zipfile

NOTES=Path(__file__).resolve().parent
ROOT=NOTES.parents[1]
OUT=ROOT/'Zenodo_PM25_Code_v1.0.0'
SOURCE=ROOT/'revision/corrected'
OUT.mkdir(exist_ok=True)
copied={}
def copy(source,target):
    source=ROOT/source;target=OUT/target
    target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
    copied[str(target.relative_to(OUT))]={'source':str(source.relative_to(ROOT)),
        'sha256':hashlib.sha256(source.read_bytes()).hexdigest()}

# Model code, configurations and experiment artifacts retain their exact bytes.
for folder in ['code','config','tests']:
    for p in (SOURCE/folder).rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts:
            copy(p.relative_to(ROOT),p.relative_to(ROOT))
for p in (SOURCE/'artifacts').rglob('*'):
    if p.is_file() and p.suffix in {'.json','.jsonl','.csv','.pdf','.png'}:
        copy(p.relative_to(ROOT),p.relative_to(ROOT))
for name in ['revision/corrected/__init__.py','revision/code/__init__.py',
             'revision/code/protocol.py','revision/config/protocol.json',
             'revision/artifacts/phase1/original_manifest.json','data/beijing.csv']:
    copy(name,name)
(OUT/'revision/__init__.py').write_text('')
for p in SOURCE.glob('*.sh'): copy(p.relative_to(ROOT),p.relative_to(ROOT))
copy('revision/corrected/requirements-observed.txt','revision/corrected/requirements-observed.txt')
shutil.copy2(NOTES/'reproduce.py',OUT/'reproduce.py')

# The figure-generation calculations are retained; only output destinations move.
figure_source=(ROOT/'revision/manuscript/revised_v1_notes/build_figures.py').read_text()
figure_source=figure_source.replace('ROOT=Path(__file__).resolve().parents[3]',
                                  'ROOT=Path(__file__).resolve().parents[1]')
figure_source=figure_source.replace("DEST=ROOT/'revision/manuscript/revised_v1'",
                                  "DEST=ROOT/'figures/output'\nDEST.mkdir(parents=True,exist_ok=True)")
figure_source=figure_source.replace('NOTES=Path(__file__).parent','NOTES=DEST')
figure_source=figure_source.replace('Approved corrected protocol','Forecasting protocol')
(OUT/'figures').mkdir(exist_ok=True)
(OUT/'figures/manuscript_figures.py').write_text(figure_source)
figure_vectors={1:'revision/manuscript/revised_v1_notes/Fig1.pdf',
 2:'revision/manuscript/revised_v1_notes/Fig2.pdf',3:'revision/manuscript/revised_v1_notes/Fig3.pdf',
 4:'revision/corrected/artifacts/phase3/figures/regime_comparison.pdf',
 5:'revision/corrected/artifacts/phase3/figures/weekly_mae_chronology.pdf',
 6:'revision/manuscript/revised_v1_notes/Fig6.pdf',7:'revision/manuscript/revised_v1_notes/Fig7.pdf',
 8:'revision/corrected/artifacts/phase3/figures/lead_day_mae.pdf',
 9:'revision/corrected/artifacts/phase3/figures/correction_diagnostics.pdf'}
for n,source in figure_vectors.items():
    copy(source,f'figures/output/Fig{n}.pdf')
    copy(f'revision/manuscript/revised_v1/Fig{n}.png',f'figures/output/Fig{n}.png')

nb=json.loads((SOURCE/'main_revision.ipynb').read_text())
markdown={
 0:'# PM2.5 forecasting: experimental results\n\nThis notebook displays saved forecasts and analysis outputs. Training is performed by the Python modules in `code/`. The primary comparison contains 23 weekly origins and 3,624 observed scoring hours. All 120 main tasks and eight controls completed; the broad-input SARIMAX control failed its bounded convergence checks and has no accepted predictions.',
 1:'## Forecasting pipeline\n\nRaw CSV → hourly calendar → invalid pollutant values marked missing → analysis and validation using training data → historical scaling and model fitting → frozen and expanding-refit weekly forecasts → observed-hour scoring → EWMA correction, controls and statistical analysis.\n\nActual future gases are supplied under Perfect Prognosis. Training and scoring targets are never imputed. Missing inference context is filled using past values only. The 16-week complete-context comparison is a secondary sensitivity.',
 3:'## Invalid inputs and validation\n\nFour pollutant predictor values of −9999 are marked missing in memory. Target observations and valid negative weather values remain unchanged. Candidate configurations are evaluated at four weekly origins within training.',
 6:'## Main forecast errors\n\nPooled MAE/RMSE weight scored hours equally; mean weekly MAE weights the 23 origins equally. Units are micrograms per cubic metre. The family comparison below uses seed 42. EWMA uses predefined α=0.3 and the bias available before each forecast origin.',
 8:'## Training seeds and predictor controls\n\nNeuralProphet uses seeds 42, 123 and 2026. Correction improves seeds 42/123 and slightly worsens seed 2026. Broad controls include actual future PM10 under Perfect Prognosis. Their errors do not establish operational forecasting performance.',
 11:'## Figures\n\n![Regime comparison](artifacts/phase3/figures/regime_comparison.png)\n\n![Weekly errors](artifacts/phase3/figures/weekly_mae_chronology.png)\n\nThe figure directory contains six PDF/PNG pairs. `figures/manuscript_figures.py` at the release root reproduces the nine manuscript figures from the raw training data and saved analysis outputs.',
 12:'## Interpretation and limitations\n\nSaved-output checks cover scoring masks, scaling, NeuralProphet episodes, first-origin reuse, training seeds and the declared failed control. API provenance, historical context filling, limited seasonal coverage, correlated predictors and prior examination of the test period constrain interpretation.\n\nFrom the release root, run `python reproduce.py analyze` to rebuild analysis without model training.'
}
for index,text in markdown.items():
    assert nb['cells'][index]['cell_type']=='markdown'
    nb['cells'][index]['source']=text.splitlines(keepends=True)
for cell in nb['cells']:
    if cell['cell_type']=='code': cell['outputs']=[];cell['execution_count']=None
(OUT/'revision/corrected/main_revision.ipynb').write_text(json.dumps(nb,indent=1,ensure_ascii=False)+'\n')

requirements=(SOURCE/'requirements-observed.txt').read_text().splitlines()
requirements=[line for line in requirements if line and not line.startswith('#')]
(OUT/'requirements.txt').write_text('\n'.join(requirements+['matplotlib==3.10.3'])+'\n')
(OUT/'requirements-notebook.txt').write_text('ipython==9.4.0\nipykernel==6.29.5\n')
for folder in ['docs','data']:(OUT/folder).mkdir(exist_ok=True)
(OUT/'README.md').write_text('''# Interpretable PM2.5 forecasting — experimental software

Version 1.0.0 contains the hourly Beijing forecasting experiments supporting
“Interpretable PM2.5 Forecasting for Urban Air Quality: A Comparative Study of
Adaptive Time-Series Models.” SARIMAX, Prophet and NeuralProphet are evaluated
under weekly expanding-history refitting and frozen parameters with EWMA bias
correction. The primary analysis uses 23 weekly origins and 3,624 observed hours.

## Contents

- `revision/corrected/code/`: preprocessing, validation, model fitting, controls,
  residual correction, statistical analysis and saved-output checks.
- `revision/corrected/config/`: the exact experimental settings and execution
  checksums used for the archived results.
- `revision/corrected/artifacts/`: validation runs, forecasts, fit metadata,
  baseline/correction streams, metrics, figures and verification records.
- `revision/corrected/tests/`: scientific checks for timing boundaries, scaling,
  missing values, prediction alignment and scoring masks.
- `revision/corrected/main_revision.ipynb`: a notebook for inspecting the saved
  results. Model training runs in the Python modules.
- `data/beijing.csv`: the original input file, preserved byte for byte.
- `figures/manuscript_figures.py`: generation of all nine manuscript figures.
- `docs/`: methods, reproduction instructions and manuscript-output mapping.

The `revision/` paths are retained because configuration signatures and saved
execution records refer to these module names. The main evaluation is governed
by `coverage_reconsideration.json`; `protocol.json` also records the stricter
complete-context rule used for validation and secondary sensitivity.

## Quick start

Use Python 3.11 on Linux with sufficient RAM for hourly time-series models.
The experiments used Python 3.11.2 on CPU with two configured model threads.

```bash
python3.11 -m venv venv
source venv/bin/activate
python -m pip install --upgrade pip
python -m pip install numpy==1.26.4 Cython==3.1.2
python -m pip install -r requirements.txt
python reproduce.py verify-source
python reproduce.py test
python reproduce.py analyze
python reproduce.py figures
```

`pymrmr` has a native extension and may require a C/C++ compiler and NumPy build
headers. On systems where its build cannot find installed NumPy/Cython, install
it using `python -m pip install --no-build-isolation pymrmr==0.1.11` after those
dependencies are installed. Package pins describe the observed environment;
they are not a complete cross-platform environment lock.

The analysis and figure commands use the archived forecasts and do not fit models.
They write derived outputs in the extracted release directory. To repeat fitting
without modifying the archived results:

```bash
python reproduce.py train --output ../pm25_new_execution
```

This creates a separate execution directory, repeats preprocessing and validation,
then runs the model matrix and checks. Full refitting can take several hours.
Numerical libraries and hardware may affect fitted values and convergence.
The release preserves the recorded broad-control failure; the fresh-run entry
point stops if that control has a different outcome rather than silently
representing the new execution as the archived one. See `docs/REPRODUCING.md`.

## Scope

Actual future gas inputs are supplied under Perfect Prognosis. The input series
contains API-derived estimates, not authenticated station measurements. The test
period had been examined previously, so this is a retrospective comparison.
The primary experiment retains partial weeks; the 16-week complete-context
analysis is a sensitivity and does not replace the 23-week results.

## License and attribution

The project source code is provided under the MIT license in `LICENSE`.
External library licenses remain applicable. The data file is documented in
`data/README.md` and is not relicensed by the software license. Creator and
affiliation details are provided in `CITATION.cff`; cite the version-specific
Zenodo DOI once the record is published. The project repository is
https://github.com/moazzamumer/Adaptive-Air-Quality-Forcasting.
''')
(OUT/'docs/METHODS.md').write_text('''# Experimental methods

The source contains 39,523 hourly rows. Reindexing to the complete calendar gives
40,267 hours and 744 absent timestamps across 21 gaps. The chronological 90/10
split gives 36,240 initial training hours and 4,027 test hours. The fixed 168-hour
horizon and origin step produce 23 complete calendar weeks plus a 163-hour tail.
The tail is excluded from weekly scoring. A shared observation mask yields
3,624 scored hours, including four partially observed weeks.

Four invalid pollutant predictor cells (two NO2, one O3 and one PM10 value of
−9999) are marked missing in memory. The raw file, PM2.5 targets and valid negative
weather values are preserved. No positive target extremes are clipped or removed.

The predefined primary inputs are NO, NO2, CO and SO2. Correlation, continuous
mutual information and discretized MIQ mRMR describe training associations; they
do not optimize the primary subset. Broad controls add O3, NH3, temperature,
dew point and PM10; no-input and predictor-clipping controls are also evaluated.

Scaling is fitted on complete predictor rows before each origin. Frozen models
retain their initial scaler. SARIMAX preserves missing targets in its likelihood
and fills historical exogenous gaps causally. Prophet fits complete observed
rows. NeuralProphet uses contiguous complete episodes of at least 336 hours,
168 lags and 168 leads, without training windows spanning missing intervals.
Inference history may use causal seasonal filling; scoring targets are unfilled.

Four validation origins within training screen eight bounded configurations;
seven complete. The selected settings are SARIMAX (1,0,1)×(1,0,1,24), additive
Prophet seasonality and 50 NeuralProphet epochs. NeuralProphet uses batch 128,
learning rate 0.001 and seeds 42, 123 and 2026. Models run on CPU.

Frozen parameters are retained while state/context is refreshed. Expanding
refits use all available earlier history. Only demonstrably identical first-origin
fits are shared. Actual future covariates are provided under Perfect Prognosis;
future targets are withheld during prediction. Missing future-input hours are
excluded from scoring, and placeholder perturbation checks verify invariance of
scored forecasts.

EWMA uses predefined alpha 0.3. Bias is applied before the forecast week and
updated afterwards from observed mean base residuals. Alpha sensitivity and
previous-week correction are descriptive and do not select a test-optimal factor.
Pooled errors weight hours equally; weekly means weight origins equally. Paired
intervals use 2,000 moving-block bootstrap replicates with three-week blocks and
two-/four-week sensitivities. NeuralProphet contrasts average seed losses, not
predictions. Component summaries weight each scored hour equally.

All 120 main tasks and eight controls succeeded. The broad-input SARIMAX control
failed its two bounded optimization attempts; its forecasts are excluded.
Runtime comparisons retain their distinct timer boundaries. API provenance,
context filling, short seasonal coverage, seed variation, correlated predictors
and prior test exposure limit interpretation.
''')
(OUT/'docs/REPRODUCING.md').write_text('''# Reproducing the archived experiments

Run commands from the extracted release root with the Python environment active.

| Command | Operation |
|---|---|
| `python reproduce.py verify-source` | Check the original raw CSV checksum |
| `python reproduce.py test` | Run the scientific contract checks |
| `python reproduce.py prepare` | Repeat preprocessing, feature analysis and input checks |
| `python reproduce.py analyze` | Rebuild baseline/correction summaries, statistical outputs and six analysis figures from saved forecasts |
| `python reproduce.py figures` | Build the nine manuscript figures |
| `python reproduce.py train --output ../pm25_new_execution` | Repeat fitting in a new directory |

The archived saved forecasts are actual outputs from the completed model fits.
The notebook reads these files; it does not train models. Raw forecasts, per-week
files and fit metadata are retained along with validation candidates, unsuccessful
attempts, correction streams and execution measurements. Verbose console and
TensorBoard logs are omitted.

The supplied tests and saved-output audits validate observation masks, fitting
cutoffs, scalers, NeuralProphet samples, forecast alignment, seed summaries,
first-origin reuse and the excluded failed control. Rebuilding saved analysis is
different from fitting every model in a freshly installed environment. The release
verification records which operations were actually checked.

`prepare` updates derived feature/input files; `analyze` updates derived summaries
and figures. Preserve an unchanged extracted copy if byte-level comparison is
needed. Full retraining is isolated automatically. Its validation and model fitting
use the archived algorithms and settings; newly generated execution metadata has
new timestamps. The failure-record checksum is rebound only after verifying the
same nonconverged broad SARIMAX outcome at its 400-iteration bound. A different
outcome stops that entry point for separate inspection. Source/configuration
checksums for the scientific protocol are unchanged.

`code/audit.py` also contains historical notebook/manuscript preservation routines.
Those inspection routines require archival material outside this software release.
Use `reproduce.py prepare` for the current data and feature analysis; it calls the
same scientific functions without depending on the earlier manuscript files.
The small `revision/code/protocol.py` and `revision/config/protocol.json` support
the regression check comparing invalid-input handling with the earlier loader.

Original provider responses and retrieval dates were not preserved. Re-querying
an API is therefore not guaranteed to regenerate the exact CSV. Reproduction uses
the archived raw file, identified by its SHA-256 checksum. See `data/README.md`.
''')
(OUT/'docs/OUTPUTS.md').write_text('''# Manuscript output mapping

All paths below are relative to `revision/corrected/artifacts/`.

| Manuscript item | Numerical source |
|---|---|
| Table 1: expanding refits | `phase3/performance.csv`, weekly-refit streams |
| Table 2: frozen/EWMA | `phase3/performance.csv`, frozen/corrected streams |
| Table 3: paired differences | `phase3/paired_contrasts.csv` |
| Table 4: NeuralProphet seeds | `phase3/performance.csv`, `phase3/neuralprophet_seed_summary.csv` |
| Table 5: controls/persistence | `phase3/performance.csv`, baseline/control streams |
| Table 6: coefficients | `phase3/coefficients.csv`, frozen fits |
| Supplementary Table S2: target distributions | `phase3/target_descriptive.csv` |
| Supplementary Table S3: feature rankings | `phase1/feature_rankings_training_only.csv` |
| Supplementary Table S4: configurations | `phase2/selection.json` |
| Supplementary Table S6: timings | `phase3/timing_by_boundary.csv` |

Supplementary Table S1 summarizes cited literature. Supplementary Table S5 describes
the weekly forecasting steps. These are explanatory tables, not fitted results.

`python reproduce.py analyze` regenerates the numerical sources and six analysis
figures. `python reproduce.py figures` additionally creates the workflow,
training-correlation and mutual-information figures and the final nine-figure set
in `figures/output/`.

| Output filename | Manuscript placement |
|---|---|
| `Fig1` | Figure 1: workflow |
| `Fig4` | Figure 2: update-regime comparison |
| `Fig2` | Supplementary Figure S1: correlations |
| `Fig3` | Supplementary Figure S2: mutual information |
| `Fig5` | Supplementary Figure S3: chronology |
| `Fig6` | Supplementary Figure S4: weekly distributions |
| `Fig7` | Supplementary Figure S5: hourly leads |
| `Fig8` | Supplementary Figure S6: daily leads |
| `Fig9` | Supplementary Figure S7: correction diagnostics |

CSV files retain full-precision numerical results. Manuscript tables generally
display two decimal places; correlations display three. Aggregations must preserve
the distinction between pooled hourly errors and equally weighted weekly errors.
''')
(OUT/'data/README.md').write_text('''# Input data

`beijing.csv` is the original 39,523-row input file used in this release. It is
preserved without editing; the loader marks invalid predictor cells missing only
in memory. Its SHA-256 checksum is:

```text
77e164b3b74cc75adb7293803f69ba090b96ac7eaf1e5ddbd6179be8d95e3e64
```

Pollutant series were assembled through OpenWeather's air-pollution history API,
and temperature/dew point through the Open-Meteo ERA5 archive endpoint. Requested
coordinates were 39.906217, 116.3912757; the CSV stores 39.9062, 116.3913.
Concentrations use micrograms per cubic metre and weather uses degrees Celsius.
The timestamps span 25 November 2020 01:00 to 29 June 2025 19:00.

The series comprises API-derived estimates rather than authenticated monitoring
station measurements. UTC interpretation is supported by extraction conventions
and provider defaults, but original API responses and retrieval dates are
unavailable. Pollutant mapping used positional component extraction and cannot be
independently authenticated. The CSV begins before the documented OpenWeather
historical start; this discrepancy remains unresolved. Detailed provenance is in
`../revision/corrected/artifacts/phase1/provenance.json`.

The software MIT license does not grant new rights over externally sourced data.
Applicable provider terms and attribution requirements remain separate from the
code license.
''')
(OUT/'LICENSE').write_text('''MIT License

Copyright (c) 2026 Moazzam Umer Gondal

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
''')
(OUT/'CITATION.cff').write_text('''cff-version: 1.2.0
message: "Please cite the archived version of this experimental software."
type: software
title: "Interpretable PM2.5 Forecasting for Urban Air Quality — Experimental Code"
version: 1.0.0
date-released: 2026-10-06
license: MIT
authors:
  - family-names: Gondal
    given-names: Moazzam Umer
    affiliation: "National University of Computer & Emerging Sciences (FAST), Lahore, Pakistan"
repository-code: "https://github.com/moazzamumer/Adaptive-Air-Quality-Forcasting"
keywords:
  - PM2.5
  - time series forecasting
  - SARIMAX
  - Prophet
  - NeuralProphet
''')
commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
manifest={'version':'1.0.0','prepared_date':'2026-10-06','source_commit':commit,
 'code_license':'MIT','raw_dataset_included':True,'copied_original_files':copied,
 'release_changes':['Public reproduction entry point','Documentation replaced with software documentation',
 'Notebook markdown updated and cached outputs cleared','Figure output paths adapted; calculations retained'],
 'scope':'Current corrected experiment implementation, all saved validation/model/analysis evidence and raw input; earlier uncorrected experiment matrices and unrelated journal materials excluded'}
(NOTES/'SOURCE_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n')
(OUT/'RELEASE_MANIFEST.json').write_text(json.dumps({k:v for k,v in manifest.items() if k!='copied_original_files'},indent=2)+'\n')
archive=ROOT/(OUT.name+'.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:
            z.write(p,arcname=OUT.name+'/'+str(p.relative_to(OUT)))
with zipfile.ZipFile(archive) as z: assert z.testzip() is None
print(json.dumps({'archive':archive.name,'files':len(zipfile.ZipFile(archive).namelist()),
 'size_mib':round(archive.stat().st_size/1024**2,2),'copied_files':len(copied)},indent=2))
