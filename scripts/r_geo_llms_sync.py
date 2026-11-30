import re, sys, pathlib
p = pathlib.Path('/home/msdn/gamezipper-tools/llms.txt')
txt = p.read_text()

# (section-header, entry-line) pairs to insert at end of that section
adds = [
 ("## Text Tools",
  "- Resignation Letter Generator: https://tools.gamezipper.com/text/resignation-letter-generator.html — Fill 5 fields, pick a tone (formal, friendly, short, immediate) and get a professional resignation / 2-weeks-notice letter instantly, browser-only"),
 ("## Developer Tools",
  "- Cursor Rules Generator: https://tools.gamezipper.com/dev/cursor-rules-generator.html — Build a custom Cursor Rules file (.cursorrules or .cursor/rules/*.mdc) for your stack: language, framework, coding standards, copy-ready output\n- ISRC Lookup & Validator: https://tools.gamezipper.com/dev/isrc-validator.html — Validate any ISRC (International Standard Recording Code) and decode registrant country, registrant code, recording year and designation number"),
 ("## Converters",
  "- CSV Repair: https://tools.gamezipper.com/convert/csv-repair.html — Fix broken or incomplete CSV files: mismatched columns, unterminated quotes, embedded newlines, wrong delimiters and truncated rows, no upload\n- Audio Normalizer: https://tools.gamezipper.com/convert/audio-normalizer.html — Normalize audio loudness or peak level online (streaming -14 LUFS, podcast -16, 0 dBFS targets) with before/after waveform and A/B preview"),
 ("## Fun Tools",
  "- Mocking SpongeBob Text Generator: https://tools.gamezipper.com/fun/spongebob-mock-text-generator.html — Turn any sentence into sPoNgEbOb alternating-case meme text, 3 styles, instant conversion"),
 ("## Social Tools",
  "- YouTube Timestamp Link Generator: https://tools.gamezipper.com/social/youtube-timestamp-link-generator.html — Create a YouTube link that starts at an exact minute and second from any watch, youtu.be or Shorts URL"),
 ("## Calculator Tools",
  "- Long Division Calculator: https://tools.gamezipper.com/calc/long-division-calculator.html — Complete long division working with every divide, multiply, subtract and bring-down step, quotient, remainder and verification\n- Rounding Calculator: https://tools.gamezipper.com/calc/rounding-calculator.html — Round to nearest whole/tenth/hundredth/ten/hundred/thousand with the deciding digit highlighted, half-up/half-down/half-even rules\n- Poisson Distribution Calculator: https://tools.gamezipper.com/calc/poisson-distribution-calculator.html — Exact and cumulative Poisson probabilities P(X=k), P(X\u2264k), P(X\u2265k), P(a\u2264X\u2264b) from rate \u03bb, step-by-step formula\n- CAPM Calculator: https://tools.gamezipper.com/calc/capm-calculator.html — CAPM expected return E(R)=Rf+\u03b2(Rm\u2212Rf) with market/asset risk premiums, beta profile and optional Jensen alpha\n- Moving Average Calculator: https://tools.gamezipper.com/calc/moving-average-calculator.html — SMA, EMA and WMA at every point of a price series, latest-value cards and price-vs-SMA crossover column\n- Molarity Calculator: https://tools.gamezipper.com/calc/molarity-calculator.html — Solve M=n/V for concentration, moles, mass or volume; molar mass from formulas like CuSO4.5H2O; dilution M1V1=M2V2"),
]

for header, entry in adds:
    # find section start, then end (next "## " or EOF)
    start = txt.index(header)
    end = txt.find("\n## ", start + len(header))
    if end == -1: end = len(txt)
    # idempotency: skip if entry's URL already in section
    url = re.search(r'https://\S+', entry).group(0).rstrip(',')
    if url in txt[start:end]:
        print("already present:", url); continue
    txt = txt[:end] + "\n" + entry + txt[end:]
    print("added:", url)

p.write_text(txt)
print("total lines:", txt.count("\n"))
