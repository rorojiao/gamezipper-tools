#!/usr/bin/env python3
"""R481: build zh mirrors for the 3 new tools (biome-config, caffeine-half-life, road-trip-cost) — r450/r461/r464 check-digit pattern."""
import re, pathlib

TOOLS = {
 'dev/biome-config-generator.html': {
   'zh_title': 'Biome 配置生成器 - 在线生成 biome.json | GameZipper 工具箱',
   'zh_desc': '免费在线 Biome 配置生成器。选择格式化选项（Tab、引号、行宽）、Lint 规则集、assist 与自动整理 import，生成带正确 $schema 的 biome.json，复制或下载。免费、浏览器本地运行。',
   'og_title': 'Biome 配置生成器 - 在线生成 biome.json',
   'og_desc': '选择格式化与 Lint 选项，生成带 $schema、formatter、linter 与 assist 的 biome.json。免费、不上传。',
   'tw_title': 'Biome 配置生成器 - 在线生成 biome.json',
   'tw_desc': '格式化、Lint 与 assist 配置一次生成，$schema 与版本对应 - 免费、浏览器本地运行。',
 },
 'calc/caffeine-half-life-calculator.html': {
   'zh_title': '咖啡因半衰期计算器 - 什么时候该停止喝咖啡 | GameZipper 工具箱',
   'zh_desc': '免费在线咖啡因半衰期计算器。输入喝咖啡的时间和份量，设定睡觉时间与半衰期（普通成人 5 小时），查看睡前体内剩余咖啡因毫克数、逐小时衰减曲线和个人截止时间。免费、浏览器本地运行。',
   'og_title': '咖啡因半衰期计算器 - 什么时候该停止喝咖啡',
   'og_desc': '绘制全天咖啡因衰减曲线，看到睡前剩余毫克数并获得截止时间。含吸烟、孕期、避孕药半衰期预设。免费。',
   'tw_title': '咖啡因半衰期计算器 - 什么时候该停止喝咖啡',
   'tw_desc': '睡前还剩多少咖啡因？指数衰减曲线 + 个人截止时间 - 免费、浏览器本地运行。',
 },
 'social/mailto-link-generator.html': {
   'zh_title': 'Mailto 邮件链接生成器 - 预填主题与正文 | GameZipper 工具箱',
   'zh_desc': '免费在线 Mailto 链接生成器。填写收件人、主题、正文、抄送与密送，自动生成百分号编码的 mailto URL、HTML 链接与 Markdown 链接，换行自动编码。免费、浏览器本地运行。',
   'og_title': 'Mailto 邮件链接生成器 - 预填主题与正文',
   'og_desc': '生成带主题、正文、抄送、密送的 mailto 链接，URL 与 HTML 均已编码。复制、测试、即用。免费。',
   'tw_title': 'Mailto 邮件链接生成器 - 预填主题与正文',
   'tw_desc': '一个 mailto 链接预填主题、正文、抄送与密送 - 免费、无需注册。',
 },
 'calc/road-trip-cost-calculator.html': {
   'zh_title': '公路旅行费用计算器 - 油费、过路费与分摊 | GameZipper 工具箱',
   'zh_desc': '免费在线公路旅行费用计算器。由距离、油耗（MPG 或 L/100km）和油价计算油费，加上过路费、餐饮与住宿，按车辆和人数分摊到每个人。免费、浏览器本地运行。',
   'og_title': '公路旅行费用计算器 - 油费、过路费与分摊',
   'og_desc': '计算油费、过路费、餐饮住宿总费用并按人分摊，支持英里/MPG 与公里/L100km。免费、即时。',
   'tw_title': '公路旅行费用计算器 - 油费、过路费与分摊',
   'tw_desc': '油费、过路费、餐饮住宿按人分摊 - 免费、即时、无需注册。',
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
