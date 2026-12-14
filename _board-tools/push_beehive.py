#!/usr/bin/env python3
import json,base64,subprocess,datetime
T=open('/home/sandbox/.vault/github-token-for-rouhous-beehive-d3ad29/password').read().strip()
REPO="rouhous/beehive"
API="https://api.github.com/repos/"+REPO
def call(path,method="GET",body=None):
    cmd=["curl","-s","-X",method,"-H","Authorization: Bearer "+T,"-H","Accept: application/vnd.github+json",API+path]
    if body is not None:
        open('/tmp/body.json','w').write(json.dumps(body))
        cmd+=["-d","@/tmp/body.json"]
    out=subprocess.run(cmd,capture_output=True,text=True).stdout
    try: return json.loads(out) if out.strip() else {}
    except Exception: return {"raw":out}
def current(path):
    r=call("/contents/"+path)
    if isinstance(r,dict) and r.get("content"):
        return base64.b64decode(r["content"])
    return None
def push(files,msg):
    ref=call("/git/ref/heads/main")
    head=ref.get("object",{}).get("sha")
    if not head: print("no head",ref); return None
    base=call("/git/commits/"+head).get("tree",{}).get("sha")
    entries=[]
    for path,content in files:
        cur=current(path)
        if cur==content:
            print("unchanged",path); continue
        blob=call("/git/blobs","POST",{"content":base64.b64encode(content).decode(),"encoding":"base64"})
        if not blob.get("sha"): print("blob fail",path,blob); return None
        entries.append({"path":path,"mode":"100644","type":"blob","sha":blob["sha"]})
    if not entries: print("nothing to push"); return "noop"
    tree=call("/git/trees","POST",{"base_tree":base,"tree":entries})
    commit=call("/git/commits","POST",{"message":msg,"tree":tree["sha"],"parents":[head]})
    r=call("/git/refs/heads/main","PATCH",{"sha":commit["sha"]})
    return r.get("object",{}).get("sha") or commit.get("sha")
slug=open('/downloads/statuspage/agents_slug.txt').read().strip()
files=[("agents-%s.json"%slug,open('/downloads/statuspage/agents.json','rb').read())]
cur=current("status.json")
if cur:
    st=json.loads(cur)
    st["updated"]=datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).strftime("%Y-%m-%dT%H:%M:%S+04:00")
    files.append(("status.json",json.dumps(st,ensure_ascii=False,indent=1).encode()))
print("commit",push(files,"agents status + stamp"))
