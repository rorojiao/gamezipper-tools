#!/usr/bin/env python3
"""R464 Playwright QA: 3 new tools functional assertions + 0 pageerror."""
from playwright.sync_api import sync_playwright

BASE = 'http://127.0.0.1:8793'
fails = []

def check(cond, msg):
    print(('PASS' if cond else 'FAIL'), msg)
    if not cond: fails.append(msg)

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': 1280, 'height': 800})
    errs = []
    pg.on('pageerror', lambda e: errs.append(str(e)))

    # 1. Kick counter
    pg.goto(BASE + '/calc/kick-counter.html', wait_until='domcontentloaded')
    pg.wait_for_timeout(800)
    check('胎动' not in pg.inner_text('#title') and 'Kick Counter' in pg.inner_text('#title'), 'kick: EN title rendered')
    for _ in range(12):
        pg.click('#kcBtn')
    pg.wait_for_timeout(300)
    cnt = pg.inner_text('#kcCount')
    check(cnt.strip() == '12', f'kick: counter reaches 12 (got {cnt})')
    hist = pg.inner_text('#kcHist tbody')
    check('12' in hist, 'kick: history row saved with count 12')
    # reload -> persistence
    pg.reload(wait_until='domcontentloaded'); pg.wait_for_timeout(500)
    check('12' in pg.inner_text('#kcHist tbody'), 'kick: history persisted after reload')

    # 2. Vite config generator
    pg.goto(BASE + '/dev/vite-config-generator.html', wait_until='domcontentloaded')
    pg.wait_for_timeout(600)
    out = pg.inner_text('#out')
    check("@vitejs/plugin-react" in out and "defineConfig" in out, 'vite: react default output')
    check("alias: { '@'" in out, 'vite: alias default on')
    check("moduleResolution" in out, 'vite: TS hint present (ts default on)')
    pg.click('text=Vue'); pg.click('text=API proxy'); pg.wait_for_timeout(200)
    out2 = pg.inner_text('#out')
    check("@vitejs/plugin-vue" in out2 and "proxy" in out2 and "@vitejs/plugin-react" in out2, 'vite: vue+proxy added, react kept')
    pg.click("text=Tailwind v4"); pg.wait_for_timeout(200)
    out3 = pg.inner_text('#out')
    check("@tailwindcss/vite" in out3, 'vite: tailwind v4 plugin added')

    # 3. Prettier config generator
    pg.goto(BASE + '/dev/prettier-config-generator.html', wait_until='domcontentloaded')
    pg.wait_for_timeout(600)
    import json as _j
    out = pg.inner_text('#out').strip()
    d = _j.loads(out)
    check(d['printWidth'] == 80 and d['semi'] is True and d['trailingComma'] == 'all', 'prettier: json defaults valid JSON')
    pg.click('text=.prettierrc.yaml'); pg.wait_for_timeout(200)
    y = pg.inner_text('#out')
    check('semi: true' in y and 'trailingComma' in y, 'prettier: yaml output')
    pg.click('text=prettier.config.js'); pg.wait_for_timeout(200)
    j = pg.inner_text('#out')
    check('export default {' in j and '@type {import("prettier").Config}' in j, 'prettier: js output')
    pg.click('text=package.json key'); pg.wait_for_timeout(200)
    check(pg.inner_text('#out').strip().startswith('"prettier":'), 'prettier: package.json key output')
    check('node_modules' in pg.inner_text('#ign'), 'prettier: ignore template rendered')

    # 4. zh pages render Chinese
    for path, kw in [('/zh/calc/kick-counter.html', '胎动计数器'),
                     ('/zh/dev/vite-config-generator.html', 'Vite 配置生成器'),
                     ('/zh/dev/prettier-config-generator.html', 'Prettier 配置生成器')]:
        pg.goto(BASE + path, wait_until='domcontentloaded'); pg.wait_for_timeout(600)
        check(kw in pg.inner_text('#title'), f'zh: {path} renders Chinese title')

    # 5. hub search finds new tools
    pg.goto(BASE + '/index.html', wait_until='domcontentloaded'); pg.wait_for_timeout(1200)
    for q in ['kick counter', 'vite config', 'prettier config']:
        pg.fill('#searchInput', q)
        pg.wait_for_timeout(500)
        body = pg.inner_text('body')
        found = ('kick-counter' in pg.content() or 'Kick Counter' in body) if 'kick' in q else \
                ('vite-config-generator' in pg.content() or 'Vite Config' in body) if 'vite' in q else \
                ('prettier-config-generator' in pg.content() or 'Prettier Config' in body)
        check(found, f'hub: search "{q}" finds new tool')

    check(len(errs) == 0, f'0 pageerror (got {len(errs)}: {errs[:3]})')
    b.close()

print('=== RESULT:', 'ALL PASS' if not fails else f'{len(fails)} FAILURES')
