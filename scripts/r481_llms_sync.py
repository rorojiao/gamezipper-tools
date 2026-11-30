#!/usr/bin/env python3
"""R481: insert 4 new tools into llms.txt catalog (idempotent, r_geo_llms_sync pattern)."""
import re, pathlib
p = pathlib.Path('/home/msdn/gamezipper-tools/llms.txt')
txt = p.read_text()

adds = [
 ("## Developer Tools",
  "- Biome Config Generator: https://tools.gamezipper.com/dev/biome-config-generator.html — Build biome.json online with $schema pinned to your Biome version: formatter options, linter rulesets, assist with organize imports, copy or download"),
 ("## Social Tools",
  "- Mailto Link Generator: https://tools.gamezipper.com/social/mailto-link-generator.html — Create mailto links with pre-filled subject, body, CC and BCC; URL, HTML anchor and Markdown outputs, auto percent-encoded, live test button"),
 ("## Calculator Tools",
  "- Caffeine Half-Life Calculator: https://tools.gamezipper.com/calc/caffeine-half-life-calculator.html — Hour-by-hour caffeine decay chart, milligrams left at bedtime, personal cutoff time; smoker/pregnancy/birth-control half-life presets\n- Road Trip Cost Calculator: https://tools.gamezipper.com/calc/road-trip-cost-calculator.html — Fuel cost from distance + MPG or L/100km + gas price, plus tolls, food and lodging split per car and per person, driving time included"),
]

for header, entry in adds:
    start = txt.index(header)
    end = txt.find("\n## ", start + len(header))
    if end == -1: end = len(txt)
    url = re.search(r'https://\S+', entry).group(0).rstrip(',')
    if url in txt[start:end]:
        print("already present:", url); continue
    txt = txt[:end] + "\n" + entry + txt[end:]
    print("added:", url)

p.write_text(txt)
print("total lines:", txt.count("\n"))
