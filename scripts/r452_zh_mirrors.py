#!/usr/bin/env python3
"""R452: build zh mirror for convert/audio-normalizer.html (r450 pattern)."""
import re, pathlib

TOOLS = {
 'convert/audio-normalizer.html': {
   'zh_title': '音频响度标准化 - 免费在线均衡音频音量 | GameZipper 工具箱',
   'zh_desc': '免费在线音频标准化。将 MP3、WAV、OGG、M4A 按流媒体 −14、播客 −16 或 0 dBFS 峰值目标归一化响度/峰值，前后波形对比、在线试听并下载无损 WAV。100% 浏览器本地处理，无需上传。',
   'og_title': '音频响度标准化 - 免费在线均衡音频音量',
   'og_desc': '按流媒体 −14 或 0 dBFS 峰值目标归一化音频响度，前后波形对比、试听、下载无损 WAV — 完全浏览器本地处理。',
   'tw_title': '音频响度标准化 - 免费在线均衡音频音量',
   'tw_desc': '响度/峰值归一化，前后波形对比与 A/B 试听 - 免费、浏览器本地运行。',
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
    s = s.replace('<meta property="og:image" content="https://tools.gamezipper.com/shared/og-image.png">',
                  '<meta property="og:image" content="https://tools.gamezipper.com/shared/og-image.png">')
    pathlib.Path(zh_rel).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(zh_rel).write_text(s, encoding='utf-8')
    print('wrote', zh_rel, len(s))
