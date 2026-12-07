"""Add the cleaned extraction notebook to the verified first deposit."""
from pathlib import Path
import hashlib
import json
import zipfile

NOTES = Path(__file__).resolve().parent
ROOT = NOTES.parents[2]
OLD = 'Zenodo_PM25_Code_v1.0.0'
NEW = 'Zenodo_PM25_Code_v1.1.0'

with zipfile.ZipFile(ROOT / f'{OLD}.zip') as source:
    files = {i.filename.removeprefix(OLD + '/'): source.read(i)
             for i in source.infolist() if not i.is_dir()}
original = files.copy()
notebook_path = 'weather_data_extraction.ipynb'
files[notebook_path] = (NOTES / notebook_path).read_bytes()
readme = files['README.md'].decode().replace('Version 1.0.0 contains', 'Version 1.1.0 contains', 1)
readme += '''
## Data extraction notebook

`weather_data_extraction.ipynb` documents how to request and combine Beijing
pollutant and weather data. It uses named fields, UTC timestamps, and a local
environment variable for the OpenWeather API key. A fresh run preserves the
responses and retrieval timestamps in a new output directory. It requires
working API access and can return different data if providers update their
products. Use the archived CSV for reproducing the forecasting experiments.
'''
files['README.md'] = readme.encode()
files['data/README.md'] += b'\nSee `../weather_data_extraction.ipynb` for the cleaned extraction procedure.\n'
files['CITATION.cff'] = files['CITATION.cff'].replace(b'version: 1.0.0', b'version: 1.1.0').replace(b'date-released: 2026-10-06', b'date-released: 2026-12-07')
manifest = json.loads(files['RELEASE_MANIFEST.json'])
manifest.update(version='1.1.0', prepared_date='2026-12-07', previous_version_doi='10.5281/zenodo.23170178')
manifest['release_changes'].append('Add a cleaned Beijing data extraction notebook with named fields and retained response records.')
files['RELEASE_MANIFEST.json'] = (json.dumps(manifest, indent=2) + '\n').encode()
verification = {
    'version': '1.1.0',
    'prepared_date': '2026-12-07',
    'previous_version_doi': '10.5281/zenodo.23170178',
    'previous_release_verification': json.loads(original['VERIFICATION.json']),
    'live_extraction_notebook_check': {
        'date_utc': '2024-01-15',
        'joined_hours': 24,
        'exact_archived_pollutant_values': 192,
        'exact_archived_weather_values': 45,
        'weather_values_compared': 48,
        'both_api_requests_succeeded': True,
        'saved_request_records_contain_no_api_key': True,
    },
    'identical_carried_forward_files': 0,
    'publication_status': 'prepared for upload',
}
changed = {'README.md', 'data/README.md', 'CITATION.cff', 'RELEASE_MANIFEST.json', 'VERIFICATION.json', 'CHECKSUMS.sha256'}
assert all(files[k] == v for k, v in original.items() if k not in changed)
verification['identical_carried_forward_files'] = sum(k not in changed for k in original)
files['VERIFICATION.json'] = (json.dumps(verification, indent=2) + '\n').encode()
files['CHECKSUMS.sha256'] = ''.join(
    f'{hashlib.sha256(data).hexdigest()}  {name}\n' for name, data in sorted(files.items())
    if name != 'CHECKSUMS.sha256'
).encode()
destination = ROOT / f'{NEW}.zip'
with zipfile.ZipFile(destination, 'w', zipfile.ZIP_DEFLATED) as archive:
    for name, data in sorted(files.items()):
        archive.writestr(f'{NEW}/{name}', data)
with zipfile.ZipFile(destination) as archive:
    assert archive.testzip() is None
    for name, data in files.items():
        assert archive.read(f'{NEW}/{name}') == data
print(f'{destination.name} ({destination.stat().st_size:,} bytes); {verification["identical_carried_forward_files"]} files preserved byte for byte')
print('SHA-256', hashlib.sha256(destination.read_bytes()).hexdigest())
