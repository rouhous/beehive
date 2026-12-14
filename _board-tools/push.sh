#!/bin/bash
T=$(cat /home/sandbox/.vault/github-token-for-rouhous-beehive-d3ad29/password)
P="status-$(cat /downloads/statuspage/slug.txt)/index.html"
U=https://api.github.com/repos/rouhous/beehive/contents/$P
SHA=$(curl -s -H "Authorization: Bearer $T" "$U" | jq -r '.sha // empty')
B=$(base64 -w0 /downloads/statuspage/index.html)
jq -n --arg m "status update" --arg c "$B" --arg s "$SHA" '{message:$m,content:$c,branch:"main"}+(if $s!="" then {sha:$s} else {} end)' > /tmp/body.json
curl -s -X PUT -H "Authorization: Bearer $T" -d @/tmp/body.json "$U" | jq -c '{ok:(.commit.sha!=null),msg:.message}'
