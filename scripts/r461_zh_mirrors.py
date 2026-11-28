#!/usr/bin/env python3
"""R461: build zh mirrors for the 3 new tools (r450 check-digit pattern)."""
import re, pathlib

TOOLS = {
 'calc/capm-calculator.html': {
   'zh_title': 'CAPM 计算器 - 资本资产定价模型预期收益率 | GameZipper 工具箱',
   'zh_desc': '免费在线 CAPM 计算器。由无风险利率、贝塔系数和预期市场收益率计算预期收益率（权益资本成本），并逐步演算市场风险溢价、资产风险溢价和可选 Alpha。免费、浏览器本地运行。',
   'og_title': 'CAPM 计算器 - 资本资产定价模型预期收益率',
   'og_desc': '按 E(R) = Rf + β(Rm − Rf) 计算预期收益率，附风险溢价与 Alpha 逐步演算。免费、不上传。',
   'tw_title': 'CAPM 计算器 - 资本资产定价模型预期收益率',
   'tw_desc': '预期收益率、市场风险溢价与 Alpha - 免费、浏览器本地运行。',
 },
 'calc/moving-average-calculator.html': {
   'zh_title': '移动平均线计算器 - SMA、EMA 与 WMA | GameZipper 工具箱',
   'zh_desc': '免费在线移动平均计算器。粘贴价格或数据序列，得到每个点的 SMA、EMA、WMA、汇总卡片和穿越信号，用于股票、加密货币和销售趋势分析。免费、浏览器本地运行。',
   'og_title': '移动平均线计算器 - SMA、EMA 与 WMA',
   'og_desc': '从任意数字序列计算简单、指数和加权移动平均，附完整表格与穿越信号。免费、不上传。',
   'tw_title': '移动平均线计算器 - SMA、EMA 与 WMA',
   'tw_desc': 'SMA、EMA、WMA 全表加穿越信号 - 免费、浏览器本地运行。',
 },
 'calc/molarity-calculator.html': {
   'zh_title': '摩尔浓度计算器 - 物质的量、质量、体积与稀释 | GameZipper 工具箱',
   'zh_desc': '免费在线摩尔浓度计算器。由 M = n/V 求浓度、物质的量、质量或体积，根据化学式（NaCl、Ca(OH)2）自动计算摩尔质量，并用 M1V1 = M2V2 做稀释计算，全部逐步演算。免费、浏览器本地运行。',
   'og_title': '摩尔浓度计算器 - 物质的量、质量、体积与稀释',
   'og_desc': '求摩尔浓度、物质的量、质量或体积；化学式求摩尔质量；稀释 M1V1 = M2V2 — 逐步演算。免费、不上传。',
   'tw_title': '摩尔浓度计算器 - 物质的量、质量、体积与稀释',
   'tw_desc': 'M = n/V 全模式求解，化学式求摩尔质量，稀释模式 - 免费、浏览器本地运行。',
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
    print('wrote', zh_rel, len(s))
