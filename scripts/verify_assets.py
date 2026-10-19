#!/usr/bin/env python3
"""Check sha256 and size of each original archived project file."""
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
data=json.loads((ROOT/'assets/MANIFEST.json').read_text(encoding='utf-8'))
errors=[];expected=set()
for f in data['files']:
    path=ROOT/f['path'];expected.add(path.resolve())
    if not path.is_file():errors.append('MISSING: '+f['path']);continue
    if path.stat().st_size != f['bytes']:errors.append('SIZE: '+f['path']);continue
    with path.open('rb') as handle:actual=hashlib.file_digest(handle,'sha256').hexdigest()
    if actual != f['sha256']:errors.append('SHA256: '+f['path'])
actual=set(p.resolve() for p in (ROOT/'assets').rglob('*') if p.is_file() and p.name!='MANIFEST.json')
errors += ['UNLISTED: '+str(p.relative_to(ROOT)) for p in sorted(actual-expected)]
for err in errors:print(err,file=sys.stderr)
print(f'Verificação de {len(data["files"])} originais ({data["total_bytes"]:,} bytes): '+('OK' if not errors else 'FAILED'))
sys.exit(bool(errors))
