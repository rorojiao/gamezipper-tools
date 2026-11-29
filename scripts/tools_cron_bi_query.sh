#!/bin/bash
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY all_proxy ALL_PROXY
BI="https://bi.gamezipper.com"
COOKIE=/tmp/tools-cron-bi.cookie
P=$(grep -oP "BI_PASSWORD\s*=\s*['\"]\K[^'\"]+" /home/msdn/gamezipper-bi/server.py | head -1)
curl -s --noproxy '*' -m 20 -c "$COOKIE" -X POST "$BI/api/login" --data-urlencode "password=$P" -o /dev/null -w "login:%{http_code}\n"
echo "--- overview tools 7d ---"
curl -s --noproxy '*' -m 30 -b "$COOKIE" "$BI/api/overview?period=7d&site=tools.gamezipper.com" | head -c 1200
echo
echo "--- overview gz 7d ---"
curl -s --noproxy '*' -m 30 -b "$COOKIE" "$BI/api/overview?period=7d&site=gamezipper.com" | head -c 800
echo
echo "--- ads 7d ---"
curl -s --noproxy '*' -m 30 -b "$COOKIE" "$BI/api/ads?period=7d" | tail -c 1200
echo
echo "--- endpoints ---"
grep -oE '"/api/[a-z_]+"' /home/msdn/gamezipper-bi/server.py | sort -u
