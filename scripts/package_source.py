"""Create a source/data download without caches, credentials, Git state or nested archives."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parents[1]
target=ROOT/'dist/source-code.zip'
with ZipFile(target,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for path in ROOT.rglob('*'):
        rel=path.relative_to(ROOT)
        if not path.is_file() or any(x in rel.parts for x in ('.git','.cache','__pycache__')):continue
        if path.suffix in ('.zip','.gz') or path.name in {'directory_checkpoint.csv','SUBMISSION.md','boundaries_legacy_unverified.json','boundary_audit.png'}:continue
        if '.openai' in rel.parts:continue
        if rel.as_posix() == 'dist/data/regional-map-config.json':
            z.writestr(rel.as_posix(), '{"baiduBrowserAk": ""}\n')
        else:
            z.write(path,str(rel))
with ZipFile(target) as z:
    assert z.testzip() is None
    assert 'dist/index.html' in z.namelist() and 'data/directory_events.csv' in z.namelist()
    assert not any('.cache/' in name or '.git/' in name for name in z.namelist())
print('Source package:',target,'bytes:',target.stat().st_size)
