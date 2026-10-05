#!/usr/bin/env python3
"""Release entry point for saved analysis, scientific checks and isolated refitting."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
CORRECTED=ROOT/'revision/corrected'
SOURCE_SHA='77e164b3b74cc75adb7293803f69ba090b96ac7eaf1e5ddbd6179be8d95e3e64'

def source_check():
    file=ROOT/'data/beijing.csv'
    if not file.exists(): raise FileNotFoundError('Place the original dataset at data/beijing.csv')
    actual=hashlib.sha256(file.read_bytes()).hexdigest()
    if actual!=SOURCE_SHA: raise ValueError('Dataset does not match the archived experiment')

def module(name, *args, allow_failure=False):
    (CORRECTED/'reports').mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    env.update(OMP_NUM_THREADS='2',OPENBLAS_NUM_THREADS='2',MKL_NUM_THREADS='2',NUMEXPR_NUM_THREADS='2')
    env.setdefault('MPLCONFIGDIR',str(ROOT/'.matplotlib-cache'))
    result=subprocess.run([sys.executable,'-m','revision.corrected.code.'+name,*args],cwd=ROOT,env=env)
    if result.returncode and not allow_failure: raise RuntimeError(f'{name} exited with status {result.returncode}')
    return result.returncode

def public_summary():
    """Publish scientific outputs without historical project-status prose."""
    import pandas as pd
    reports=CORRECTED/'reports'
    reports.mkdir(exist_ok=True)
    for p in reports.glob('*.md'): p.unlink()
    result_file=CORRECTED/'artifacts/phase3/performance.csv'
    if not result_file.exists(): return
    performance=pd.read_csv(result_file)
    columns=['stream','windows','hours','pooled_mae','pooled_rmse','mean_weekly_mae','weekly_mae_sd']
    # CSV is the machine-readable source; a fenced table has no extra dependency.
    text='''# Forecasting results

The primary comparison uses 23 weekly origins and 3,624 observed scoring hours.
MAE and RMSE are expressed in micrograms per cubic metre. Pooled errors weight
hours equally; weekly means weight origins equally. NeuralProphet seeds are
individual fits, not an ensemble. Actual future gases are provided under Perfect
Prognosis. One broad-input SARIMAX control failed the bounded convergence checks
and has no accepted predictions.

```text
'''+performance[columns].round(3).to_string(index=False)+'''
```

Detailed performance, paired intervals, seed summaries, controls, interpretation,
timing and sensitivity outputs are in `../artifacts/phase3/`. The 16-week
complete-context comparison is a secondary sensitivity. API-derived targets and
prior examination of the test period limit operational and confirmatory claims.
'''
    (reports/'RESULTS.md').write_text(text)

def prepare():
    """Repeat current preprocessing/feature analysis without old manuscript files."""
    source_check()
    from revision.corrected.code.protocol import configuration,load_calendar,split_position,window_table
    from revision.corrected.code.audit import feature_analysis,gap_table,statistics
    import pandas as pd
    cfg=configuration();raw,grid=load_calendar();split=split_position(grid)
    out=CORRECTED/'artifacts/phase1';out.mkdir(parents=True,exist_ok=True)
    window_table(grid,split-4*168,split).to_csv(out/'validation_windows.csv',index=False)
    window_table(grid,split).to_csv(out/'test_windows.csv',index=False)
    gap_table(grid).to_csv(out/'missing_hour_intervals.csv',index=False)
    pd.DataFrame({'datetime':grid.index,'row_observed':grid.row_observed.values,
                  'target_observed':grid.pm2_5.notna().values}).to_csv(out/'calendar_observation_mask.csv',index=False)
    feature_analysis(grid.iloc[:split],cfg)
    (out/'release_target_statistics.json').write_text(json.dumps({
        'training':statistics(grid.iloc[:split].pm2_5),'test':statistics(grid.iloc[split:].pm2_5)},indent=2)+'\n')
    module('input_audit')
    public_summary()

def analyze():
    source_check()
    module('coverage_runner','finish')
    module('coverage_checks')
    module('phase3_analysis')
    module('postfit_audit')
    public_summary()

def fresh(destination):
    """Create a new execution directory; never delete archived experiment outputs."""
    destination=Path(destination).resolve()
    if destination.exists(): raise FileExistsError('Fresh execution directory must not exist')
    if ROOT==destination or ROOT in destination.parents:
        raise ValueError('Use a destination outside the extracted release directory')
    source_check()
    destination.mkdir(parents=True)
    for name in ['reproduce.py','README.md','LICENSE','requirements.txt','requirements-notebook.txt','docs','figures','data']:
        p=ROOT/name
        if p.is_dir(): shutil.copytree(p,destination/name,ignore=shutil.ignore_patterns('__pycache__','output'))
        elif p.exists(): shutil.copy2(p,destination/name)
    for name in ['revision/__init__.py','revision/code/__init__.py','revision/code/protocol.py',
                 'revision/config/protocol.json','revision/artifacts/phase1/original_manifest.json',
                 'revision/corrected/__init__.py']:
        p=destination/name;p.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(ROOT/name,p)
    for name in ['code','config','tests']:
        shutil.copytree(CORRECTED/name,destination/'revision/corrected'/name,
                        ignore=shutil.ignore_patterns('__pycache__'))
    command=[sys.executable,str(destination/'reproduce.py'),'train-here']
    subprocess.run(command,cwd=destination,check=True)

def train_here():
    if (CORRECTED/'artifacts/phase2/selection.json').exists():
        raise RuntimeError('Training must start in a fresh execution directory')
    prepare()
    module('phase2_runner','validate')
    module('coverage_runner','audit')
    module('coverage_runner','run')
    module('broad_sarimax_recovery',allow_failure=True)
    module('coverage_runner','finish')
    # Execution timestamps change the failure metadata hash. Rebind only that
    # checksum after independently confirming the same published failure policy.
    meta_file=CORRECTED/'artifacts/coverage_reconsideration/runs/ablate_sarimax_broad/metadata.json'
    meta=json.loads(meta_file.read_text())
    opt=meta.get('fit',{}).get('optimizer',{})
    if meta.get('status')!='failed' or opt.get('converged') or opt.get('iterations')!=400:
        raise RuntimeError('Broad-control outcome differs from the archived failure policy; inspect the new execution separately')
    policy_file=CORRECTED/'config/analysis_completion.json'
    policy=json.loads(policy_file.read_text())
    policy['failed_metadata_sha256']=hashlib.sha256(meta_file.read_bytes()).hexdigest()
    policy_file.write_text(json.dumps(policy,indent=2)+'\n')
    analyze()

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=['verify-source','prepare','analyze','figures','test','train','train-here'])
    parser.add_argument('--output',help='New directory outside this release, required for train')
    args=parser.parse_args()
    if args.stage=='verify-source': source_check();print('Raw dataset SHA-256 verified.')
    elif args.stage=='prepare': prepare()
    elif args.stage=='analyze': analyze()
    elif args.stage=='figures':
        env=os.environ.copy();env.setdefault('MPLCONFIGDIR',str(ROOT/'.matplotlib-cache'))
        subprocess.run([sys.executable,str(ROOT/'figures/manuscript_figures.py')],cwd=ROOT,env=env,check=True)
    elif args.stage=='test': subprocess.run([sys.executable,'-m','unittest','discover','-s','revision/corrected/tests'],cwd=ROOT,check=True)
    elif args.stage=='train':
        if not args.output: parser.error('train requires --output')
        fresh(args.output)
    elif args.stage=='train-here': train_here()

if __name__=='__main__':main()
