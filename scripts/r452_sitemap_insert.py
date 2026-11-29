#!/usr/bin/env python3
"""R452: insert 2 new URLs (audio-normalizer en+zh) into sitemap.xml alphabetically."""
import re, pathlib
p = pathlib.Path('sitemap.xml'); src = p.read_text(encoding='utf-8')
NEW = [('https://tools.gamezipper.com/convert/audio-normalizer.html','0.8'),
       ('https://tools.gamezipper.com/zh/convert/audio-normalizer.html','0.6')]
def entry(url,prio):
    return ('  <url>\n    <loc>%s</loc>\n    <lastmod>2026-11-30</lastmod>\n'
            '    <changefreq>monthly</changefreq>\n    <priority>%s</priority>\n  </url>\n'%(url,prio))
out = src
for url,prio in NEW:
    if url in out: print('already present:',url); continue
    blocks = list(re.finditer(r'  <url>.*?</url>\n', out, re.S)); pos=None
    for m in blocks:
        bu = re.search(r'<loc>(.*?)</loc>', m.group(0)).group(1)
        if bu > url: pos=m.start(); break
    if pos is None: pos = out.rindex('</urlset>')
    out = out[:pos] + entry(url,prio) + out[pos:]
p.write_text(out, encoding='utf-8'); print('total urls:', out.count('<loc>'))
