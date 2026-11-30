#!/usr/bin/env python3
"""R481 QA: Playwright functional asserts on 4 new tools + zh pages (local server 8795)."""
import subprocess, time, sys, urllib.request
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8795"
srv = subprocess.Popen([sys.executable, "-m", "http.server", "8795", "--bind", "127.0.0.1"],
                       cwd="/home/msdn/gamezipper-tools", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
time.sleep(1.2)

fails = []
def ck(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: fails.append(msg)

try:
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        pg = b.new_page(viewport={"width": 1280, "height": 800})
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))

        # 1. biome config generator
        pg.goto(BASE + "/dev/biome-config-generator.html")
        pg.wait_for_timeout(400)
        ck("Biome Config Generator" in pg.inner_text("#title"), "biome title renders")
        out = pg.inner_text("#out")
        ck('"$schema": "https://biomejs.dev/schemas/2.4.0/schema.json"' in out, "biome 2.4 schema")
        pg.click("text=Biome 1.9")
        pg.wait_for_timeout(200)
        ck('"$schema": "https://biomejs.dev/schemas/1.9.4/schema.json"' in pg.inner_text("#out"), "biome 1.9 schema switch")
        ck('"organizeImports"' in pg.inner_text("#out") or '"organizeImports": true' in pg.inner_text("#out"), "biome orgImports present")
        pg.click("text=Accessibility (a11y)")
        pg.wait_for_timeout(150)
        ck('"a11y"' in pg.inner_text("#out"), "biome a11y toggle")

        # 2. caffeine half-life
        pg.goto(BASE + "/calc/caffeine-half-life-calculator.html")
        pg.wait_for_timeout(400)
        txt = pg.inner_text("#cards")
        ck("mg" in txt and "Cutoff" in txt, "caffeine cards render")
        # 08:00 95mg + 13:30 95mg, half-life 5h, bedtime 23:00 -> 11.9 + ~26.3 = ~38 mg
        import re
        m = re.search(r"(\d+)\s*mg", txt)
        ck(m is not None and 30 < int(m.group(1)) < 45, f"caffeine at bedtime ~38mg (got {m.group(1) if m else '?'})")
        pg.click("text=+ Add drink")
        pg.wait_for_timeout(150)
        ck(pg.locator(".ch-dose").count() == 3, "add dose works")

        # 3. road trip cost: 500mi @28mpg @$3.50 -> 17.857 gal -> $62.50
        pg.goto(BASE + "/calc/road-trip-cost-calculator.html")
        pg.wait_for_timeout(400)
        txt = pg.inner_text("#cards")
        ck("$62" in txt, f"roadtrip fuel $62.50 (cards: {txt[:120]})")
        ck("$31.25" in txt, "per-person $31.25 for 2 people")
        pg.select_option("select >> nth=0", "km")
        pg.wait_for_timeout(150)

        # 4. mailto link generator
        pg.goto(BASE + "/social/mailto-link-generator.html")
        pg.wait_for_timeout(300)
        pg.fill("input >> nth=0", "hello@example.com")
        pg.fill("input >> nth=1", "Hello & welcome")
        pg.fill("textarea >> nth=0", "line1\nline2")
        pg.wait_for_timeout(200)
        ou = pg.inner_text("#oUrl")
        ck("mailto:hello@example.com?subject=Hello%20%26%20welcome&body=line1%0D%0Aline2" in ou.replace("%0D%0A", "%0D%0A"), "mailto url encoding: " + ou[:120])
        ck("<a href=" in pg.inner_text("#oHtml"), "mailto html output")

        # 5. zh pages render Chinese
        for zh, kw in [("/zh/dev/biome-config-generator.html", "Biome 配置生成器"),
                       ("/zh/calc/caffeine-half-life-calculator.html", "咖啡因半衰期计算器"),
                       ("/zh/calc/road-trip-cost-calculator.html", "公路旅行费用计算器"),
                       ("/zh/social/mailto-link-generator.html", "Mailto 邮件链接生成器")]:
            pg.goto(BASE + zh)
            pg.wait_for_timeout(400)
            ck(kw in pg.inner_text("#title"), f"zh renders: {zh}")

        # 6. hub search finds new cards + count (fresh context: zh pages above set gz-lang=zh)
        pg.goto(BASE + "/index.html")
        pg.evaluate("localStorage.setItem('gz-lang','en')")
        pg.reload()
        pg.wait_for_timeout(900)
        body = pg.inner_text("body")
        ck("2,557" in body, "hub count 2,557")
        for q, href in [("biome","biome-config"), ("caffeine half-life","caffeine-half-life"), ("road trip","road-trip-cost"), ("mailto","mailto-link")]:
            pg.fill("#searchInput", q)
            pg.wait_for_timeout(350)
            cards = pg.evaluate("""(h)=>[...document.querySelectorAll(`a[href*="${h}" i]`)].filter(a=>a.offsetParent!==null).length""", href)
            ck(cards >= 1, f"hub search '{q}' finds new card")
        ck(len(errors) == 0, f"zero pageerror (got {errors[:3]})")
        b.close()
finally:
    srv.terminate()

print("\n" + ("ALL QA PASS" if not fails else f"{len(fails)} FAILS: {fails}"))
sys.exit(1 if fails else 0)
