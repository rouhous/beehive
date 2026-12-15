#!/usr/bin/env python3
import json,sys,os,datetime
tasks=json.load(open(sys.argv[1]))
base_path='/downloads/statuspage/baseline_agents.json'
base={}
if os.path.exists(base_path):
    for a in json.load(open(base_path)).get('agents',[]):
        base[a.get('agent_id')]=a
names={}
if os.path.exists('/downloads/statuspage/names.json'):
    names=json.load(open('/downloads/statuspage/names.json'))
SKIP={"Jahez chat responder","support gmail standing monitor"}
WAIT_USER="ينتظر ردك أو قرارك"
WAIT_WORLD="ينتظر جهة خارجية"
out=[]
for a in tasks.get("task_agents",[]):
    n=a.get("name") or ""
    if a.get("platform_owned") or n in SKIP: continue
    todos=[]
    for t in a.get("linked_todos") or []:
        if isinstance(t,dict):
            if (t.get("status") or "")=="open": todos.append((t.get("owner") or "", t.get("title") or ""))
        else:
            import re
            m=re.match(r"(todo-\S+) · (\w+) · owner (\w+), [^·]*· (.*)",t)
            if m and m.group(2)=="open": todos.append((m.group(3),m.group(4)))
    b=base.get(a.get("agent_id")) or {}
    nm=b.get("name")
    task=b.get("task")
    grade=b.get("grade"); subj=b.get("subject")
    if n in names:
        nm=names[n].get("name",nm); task=names[n].get("task",task)
    if n not in names:
        import re as _re
        SUB={"English":"إنجليزي","Islamic":"إسلامية","maths":"رياضيات","science":"علوم","social studies":"اجتماعيات"}
        m=_re.match(r"^G(\d+) (English|Islamic|maths|science|social studies) ministry papers$",n)
        m2=_re.match(r"^G(\d+) (English )?training and unit exams$",n)
        if m:
            g=m.group(1); sub=SUB[m.group(2)]
            nm="أوراق %s الوزارية: الصف %s"%(sub,g)
            task="يحوّل أوراق %s الوزارية للصف %s لأوراق تفاعلية على اختباراتي."%(sub,g)
        elif m2:
            g=m2.group(1)
            if m2.group(2):
                nm="الإنجليزي: الصف %s تدريب واختبارات وحدات"%g
                task="يبني تدريب واختبارات وحدات للإنجليزي للصف %s على الموقع."%g
            else:
                nm="الصف %s: تدريب واختبارات وحدات"%g
                task="يبني تدريب واختبارات وحدات للصف %s على الموقع."%g
    if not nm or not task:
        nm=nm or n; task=task or "—"
    wait=None
    if len(todos)==1:
        ow=todos[0][0]
        if ow=="user": wait=WAIT_USER
        elif ow=="world": wait=WAIT_WORLD
    ch=a.get("last_active") or b.get("changed_at")
    out.append({"agent_id":a.get("agent_id"),"name":nm,"grade":grade,"subject":subj,
                "task":task,"waiting_on":wait,"changed_at":ch})
out.sort(key=lambda r:(r.get("name") or ""))
doc={"updated_at":datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=4))).strftime("%Y-%m-%dT%H:%M:%S+04:00"),"agents":out}
json.dump(doc,sys.stdout,ensure_ascii=False,indent=1)
sys.stdout.write("\n")
