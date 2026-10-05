# Software release preparation

`Zenodo_PM25_Code_v1.0.0.zip` contains the current corrected experimental
implementation, raw CSV, saved forecasts, configurations, metrics, fit metadata,
figures, notebook and scientific contract tests. The directory and ZIP are ignored
by Git. Moazzam selected MIT for the software and requested inclusion of the raw
dataset in this local archive. The software license does not relicense provider
data. No Zenodo publication or GitHub push is performed by these scripts.

`build_archive.py` preserves the original scientific code/configuration bytes and
saved evidence. It adds a reproduction entry point and software documentation,
clears cached notebook outputs, and changes the figure generator's output paths
without changing its calculations. Earlier uncorrected experiment matrices,
unrelated journal material, console logs and environment directories are omitted.

The extracted release was checked using the existing environment: all 25 contract
tests passed; preprocessing/feature analysis and saved-output analysis completed;
10 numerical result tables matched; all nine regenerated PNG figures matched their
saved checksums; and the notebook code cells executed. The complete model matrix
was not retrained during packaging, and a new environment installation was not
tested. These limits are recorded in `VERIFICATION.json`.

The isolated refitting entry point preserves scientific algorithms and fitting
bounds. It creates a new execution directory and rebinds the execution-specific
failed-metadata checksum only after confirming the same 400-iteration control
failure. A different control outcome stops that entry point for inspection.

To regenerate the local bundle, run `python3 revision/release_notes/build_archive.py`.
To repeat release verification after extracting and exercising the bundle in
`/tmp/pm25-release-check`, run the project Python interpreter on
`revision/release_notes/verify_archive.py`. Rebuild the final checksum file and ZIP
after any changes to release documentation or citation metadata.
