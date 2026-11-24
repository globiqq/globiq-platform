#!/usr/bin/env python3
from pathlib import Path
import json,sys
r=Path(__file__).resolve().parents[1]
checks=json.loads((r/'05_review/SD06_REVIEW_QA.json').read_text())['static_checks']
for k,v in checks.items(): print(k,v)
fail=[k for k,v in checks.items() if isinstance(v,bool) and not v]
sys.exit(bool(fail))
