#!/usr/bin/env python3
"""R464: build zh mirrors for the 3 new tools (kick-counter, vite-config, prettier-config) — r450/r461 check-digit pattern."""
import re, pathlib

TOOLS = {
 'calc/kick-counter.html': {
   'zh_title': '胎动计数器 - 免费数胎动工具 | GameZipper 工具箱',
   'zh_desc': '免费在线胎动计数器。每次胎动点一下，自动计时达到 10 次胎动所需时间，并在浏览器里保存每日计数历史。无需 App、无需注册，采用"数满 10 次"方法。',
   'og_title': '胎动计数器 - 免费数胎动工具',
   'og_desc': '记录胎动、计时达到 10 次所需时间、查看计数历史。免费、浏览器本地运行。',
   'tw_title': '胎动计数器 - 免费数胎动工具',
   'tw_desc': '胎动计时与历史记录 - 免费、浏览器本地运行。',
 },
 'dev/vite-config-generator.html': {
   'zh_title': 'Vite 配置生成器 - 在线生成 vite.config.js | GameZipper 工具箱',
   'zh_desc': '免费在线 Vite 配置生成器。选择 React、Vue、Svelte、TypeScript、Tailwind、PWA、路径别名、开发服务器代理与构建选项，一键复制或下载 vite.config.js。免费、不上传。',
   'og_title': 'Vite 配置生成器 - 在线生成 vite.config.js',
   'og_desc': '选择框架与选项，生成带插件、别名、代理与构建配置的 vite.config.js。免费、不上传。',
   'tw_title': 'Vite 配置生成器 - 在线生成 vite.config.js',
   'tw_desc': '框架插件、别名、代理、构建选项一键生成 - 免费、浏览器本地运行。',
 },
 'dev/prettier-config-generator.html': {
   'zh_title': 'Prettier 配置生成器 - 在线生成 .prettierrc | GameZipper 工具箱',
   'zh_desc': '免费在线 Prettier 配置生成器。选择缩进、引号、分号、行宽、尾随逗号等选项，生成 .prettierrc（JSON、YAML、JS 或 package.json 键）及 .prettierignore 模板。免费、不上传。',
   'og_title': 'Prettier 配置生成器 - 在线生成 .prettierrc',
   'og_desc': '选择格式化选项，生成 .prettierrc 与 .prettierignore。免费、不上传。',
   'tw_title': 'Prettier 配置生成器 - 在线生成 .prettierrc',
   'tw_desc': '缩进、引号、分号、行宽与尾随逗号一键配置 - 免费、浏览器本地运行。',
 },
}

for rel, m in TOOLS.items():
    src = pathlib.Path(rel).read_text(encoding='utf-8')
    zh_rel = 'zh/' + rel
    url = 'https://tools.gamezipper.com/' + rel
    zh_url = 'https://tools.gamezipper.com/zh/' + rel
    s = src
    s = s.replace('<html lang="en">', '<html lang="zh">')
    s = s.replace('<title>' + re.search(r'<title>(.*?)</title>', src, re.S).group(1) + '</title>',
                  '<title>' + m['zh_title'] + '</title>')
    en_desc = re.search(r'<meta name="description" content="(.*?)">', src).group(1)
    s = s.replace('<meta name="description" content="' + en_desc + '">',
                  '<meta name="description" content="' + m['zh_desc'] + '">')
    s = s.replace('<link rel="canonical" href="' + url + '">',
                  '<link rel="canonical" href="' + zh_url + '">')
    en_og_t = re.search(r'<meta property="og:title" content="(.*?)">', src).group(1)
    s = s.replace('<meta property="og:title" content="' + en_og_t + '">',
                  '<meta property="og:title" content="' + m['og_title'] + '">')
    en_og_d = re.search(r'<meta property="og:description" content="(.*?)">', src).group(1)
    s = s.replace('<meta property="og:description" content="' + en_og_d + '">',
                  '<meta property="og:description" content="' + m['og_desc'] + '">')
    s = s.replace('<meta property="og:url" content="' + url + '">',
                  '<meta property="og:url" content="' + zh_url + '">')
    en_tw_t = re.search(r'<meta name="twitter:title" content="(.*?)">', src).group(1)
    s = s.replace('<meta name="twitter:title" content="' + en_tw_t + '">',
                  '<meta name="twitter:title" content="' + m['tw_title'] + '">')
    en_tw_d = re.search(r'<meta name="twitter:description" content="(.*?)">', src).group(1)
    s = s.replace('<meta name="twitter:description" content="' + en_tw_d + '">',
                  '<meta name="twitter:description" content="' + m['tw_desc'] + '">')
    s = s.replace('</head>', "<script>localStorage.setItem('gz-lang','zh');</script>\n</head>")
    pathlib.Path(zh_rel).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(zh_rel).write_text(s, encoding='utf-8')
    print('wrote', zh_rel)
