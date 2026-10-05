#!/usr/bin/env python3
"""Verify release contents, archived study integrity and reproduction evidence."""
from pathlib import Path
import ast
import hashlib
import json
import re
import zipfile

NOTES=Path(__file__).resolve().parent
ROOT=NOTES.parents[1]
OUT=ROOT/'Zenodo_PM25_Code_v1.0.0'
CHECK=Path('/tmp/pm25-release-check/Zenodo_PM25_Code_v1.0.0')
manifest=json.loads((NOTES/'SOURCE_MANIFEST.json').read_text())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
for name,row in manifest['copied_original_files'].items():
    assert sha(OUT/name)==sha(ROOT/row['source'])==row['sha256'],name
assert sha(OUT/'reproduce.py')==sha(NOTES/'reproduce.py')
source_sha=sha(OUT/'data/beijing.csv')
postfit=json.loads((OUT/'revision/corrected/artifacts/phase3/postfit_audit.json').read_text())
assert source_sha==postfit['source_sha256']
assert postfit['primary_origins']==23 and postfit['scored_hours']==3624
assert postfit['corrected_runs_checked']==128
assert postfit['declared_failed_controls_checked']==['ablate_sarimax_broad']
assert {p.name for p in (OUT/'revision/corrected/code').glob('*.py')}=={
    p.name for p in (ROOT/'revision/corrected/code').glob('*.py')}

python_files=list(OUT.rglob('*.py'))
for p in python_files: ast.parse(p.read_text())
pattern=r'\b(?:Codex|ChatGPT|agent|pending)\b|AI.generated|AI assistant|supervisor review|author input|decision checkpoint|manuscript copy'
md_files=list(OUT.rglob('*.md'))
for p in md_files:assert not re.search(pattern,p.read_text(),re.I),p
nb=json.loads((OUT/'revision/corrected/main_revision.ipynb').read_text())
for cell in nb['cells']:
    if cell['cell_type']=='markdown': assert not re.search(pattern,''.join(cell['source']),re.I)
    else: assert not cell['outputs'] and cell['execution_count'] is None
tests=Path('/tmp/pm25-release-tests.log').read_text()
assert 'Ran 25 tests' in tests and re.search(r'^OK$',tests,re.M)
for name in ['analysis','figures','prepare']:
    log=Path('/tmp/pm25-release-'+name+'.log').read_text()
    assert 'Traceback (most recent call last)' not in log,name
assert 'Notebook code cells executed successfully.' in Path('/tmp/pm25-release-notebook.log').read_text()
# The comparisons are numeric, so import the observed scientific environment.
import pandas as pd
tables=['performance.csv','paired_contrasts.csv','neuralprophet_seed_summary.csv',
        'target_descriptive.csv','coefficients.csv','prophet_component_summary.csv',
        'high_concentration.csv','strict_sensitivity.csv','correction_alpha_summary.csv','lead_hour.csv']
for name in tables:
    pd.testing.assert_frame_equal(pd.read_csv(OUT/'revision/corrected/artifacts/phase3'/name),
        pd.read_csv(CHECK/'revision/corrected/artifacts/phase3'/name),check_exact=False,rtol=1e-10,atol=1e-10)
pd.testing.assert_frame_equal(pd.read_csv(OUT/'revision/corrected/artifacts/phase1/feature_rankings_training_only.csv'),
                             pd.read_csv(CHECK/'revision/corrected/artifacts/phase1/feature_rankings_training_only.csv'))
for n in range(1,10): assert sha(OUT/f'figures/output/Fig{n}.png')==sha(CHECK/f'figures/output/Fig{n}.png'),n
with zipfile.ZipFile(ROOT/(OUT.name+'.zip')) as z:
    assert z.testzip() is None
    for name in z.namelist():
        assert not any(x in name for x in ['/SIVP/','/venv/','/__pycache__/','/lightning_logs/'])
        assert not name.endswith('.log')
record={'prepared_date':'2026-10-06','version':'1.0.0','code_license':'MIT','raw_dataset_included':True,
 'source_sha256':source_sha,'original_experiment_files_preserved':len(manifest['copied_original_files']),
 'scientific_contract_tests_passed':25,'saved_analysis_reproduction_passed':True,
 'preprocessing_and_feature_analysis_reproduction_passed':True,'key_result_tables_matched':len(tables),
 'nine_regenerated_png_figures_match_archived_checksums':True,'notebook_code_cells_executed':True,
 'syntax_checked_python_files':len(python_files),'documentation_files_checked':len(md_files),
 'full_model_matrix_retrained_during_release_check':False,
 'environment_scope':'Archive extraction and reproduction checked using the observed project environment; installation in a new environment and the full fresh-training entry point were not executed.',
 'zenodo_publication_performed':False,'doi_assigned':False}
(NOTES/'VERIFICATION.json').write_text(json.dumps(record,indent=2)+'\n')
(OUT/'VERIFICATION.json').write_text(json.dumps(record,indent=2)+'\n')
hashes={str(p.relative_to(OUT)):sha(p) for p in sorted(OUT.rglob('*'))
        if p.is_file() and '__pycache__' not in p.parts and p.name!='CHECKSUMS.sha256'}
(OUT/'CHECKSUMS.sha256').write_text(''.join(digest+'  '+name+'\n' for name,digest in hashes.items()))
archive=ROOT/(OUT.name+'.zip')
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(OUT.rglob('*')):
        if p.is_file() and '__pycache__' not in p.parts:z.write(p,arcname=OUT.name+'/'+str(p.relative_to(OUT)))
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    for name,digest in hashes.items():assert hashlib.sha256(z.read(OUT.name+'/'+name)).hexdigest()==digest,name
record['archive_sha256']=sha(archive)
record['archive_size_mib']=round(archive.stat().st_size/1024**2,2)
record['archive_files']=len(zipfile.ZipFile(archive).namelist())
(NOTES/'VERIFICATION.json').write_text(json.dumps(record,indent=2)+'\n')
print(json.dumps({k:record[k] for k in ['archive_size_mib','archive_files','scientific_contract_tests_passed',
                                     'key_result_tables_matched','archive_sha256']},indent=2))
