#!/bin/bash
T=$(cat /home/sandbox/.vault/github-token-for-rouhous-beehive-d3ad29/password)
SLUG=$(cat /downloads/statuspage/slug.txt)
put() {
  P="$1"; F="$2"
  U=https://api.github.com/repos/rouhous/beehive/contents/$P
  SHA=$(curl -s -H "Authorization: Bearer $T" "$U" | jq -r '.sha // empty')
  python3 - "$F" "$SHA" > /tmp/body_$$.json <<'PYEOF'
import base64,json,sys
f,sha=sys.argv[1],sys.argv[2]
d={'message':'status update','content':base64.b64encode(open(f,'rb').read()).decode(),'branch':'main'}
if sha: d['sha']=sha
print(json.dumps(d))
PYEOF
  curl -s -X PUT -H "Authorization: Bearer $T" -H "Content-Type: application/json" -d @/tmp/body_$$.json "$U" | jq -c '{ok:(.commit.sha!=null),msg:.message}'
  rm -f /tmp/body_$$.json
}
python3 - "$@" <<'PY'
import json,sys,datetime,re
src=sys.argv[1] if len(sys.argv)>1 else ''
stamp=''
try:
    m=re.search(r"export const updatedAt = '([^']*)';",open(src,encoding='utf-8').read())
    if m: stamp=m.group(1)
except Exception: pass
now=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).strftime('%Y-%m-%dT%H:%M:%S+04:00')
json.dump({'updated':now,'stamp':stamp},open('/downloads/statuspage/live.json','w'),ensure_ascii=False)
PY
put "status-$SLUG/index.html" /downloads/statuspage/index.html
put "status-$SLUG/live.json" /downloads/statuspage/live.json
