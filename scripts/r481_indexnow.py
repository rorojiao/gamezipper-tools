#!/usr/bin/env python3
import json, pathlib, subprocess
key = '027a0cd216fe45e6aeb738f2f49d59ff'  # tools key file (R464); indexnowkey.txt holds a different (gz.com) key
urls = [
 "https://tools.gamezipper.com/dev/biome-config-generator.html",
 "https://tools.gamezipper.com/zh/dev/biome-config-generator.html",
 "https://tools.gamezipper.com/calc/caffeine-half-life-calculator.html",
 "https://tools.gamezipper.com/zh/calc/caffeine-half-life-calculator.html",
 "https://tools.gamezipper.com/calc/road-trip-cost-calculator.html",
 "https://tools.gamezipper.com/zh/calc/road-trip-cost-calculator.html",
 "https://tools.gamezipper.com/social/mailto-link-generator.html",
 "https://tools.gamezipper.com/zh/social/mailto-link-generator.html",
]
payload = json.dumps({"host":"tools.gamezipper.com","key":key,"keyLocation":f"https://tools.gamezipper.com/{key}.txt","urlList":urls})
r = subprocess.run(["curl","-s","--noproxy","*","-o","/tmp/in481resp","-w","%{http_code}","-m","30",
  "-X","POST","-H","Content-Type: application/json; charset=utf-8","-d",payload,
  "https://api.indexnow.org/indexnow"], capture_output=True, text=True,
  env={k:v for k,v in __import__('os').environ.items() if 'proxy' not in k.lower()})
print("keyfile:", subprocess.run(["curl","-s","--noproxy","*","-o","/dev/null","-w","%{http_code}","https://tools.gamezipper.com/"+key+".txt"],capture_output=True,text=True).stdout)
print("IndexNow HTTP", r.stdout, r.stderr[:200])
