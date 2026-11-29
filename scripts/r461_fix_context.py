#!/usr/bin/env python3
import re, json, pathlib, sys
for f in sys.argv[1:]:
    p = pathlib.Path(f)
    s = p.read_text(encoding='utf-8')
    s = s.replace('"@context":"https://***@type"', '"@context":"https://schema.org","@type"')
    p.write_text(s, encoding='utf-8')
    blocks = re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S)
    for b in blocks:
        d = json.loads(b)
        assert d['@context'] == 'https://schema.org', f
    print(f, 'JSON-LD blocks valid:', len(blocks))
