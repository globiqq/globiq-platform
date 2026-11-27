from pathlib import Path
import csv, hashlib, sys
root=Path(__file__).resolve().parents[1]
rows=list(csv.DictReader((root/'FILE_MANIFEST_SHA256.csv').open(encoding='utf-8')))
errors=[]
for row in rows:
    p=root/row['relative_path']
    if not p.is_file() or p.stat().st_size != int(row['size_bytes']) or hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:
        errors.append(row['relative_path'])
print(f'Manifest: {len(rows)} checked; mismatches: {len(errors)}')
if errors:print(errors);sys.exit(1)
