"""One local scheduled cycle; network and live publishing are opt-in."""
import argparse
import datetime as dt
import json
import os
import subprocess
import urllib.request
import zimeiti as z

def feedback():
    # Latest actual observation per post; no manufactured metrics.
    with z.db() as c:
        rows=c.execute("""SELECT jobs.topic, metrics.payload FROM metrics
          JOIN jobs ON jobs.id=metrics.job_id
          WHERE metrics.id IN (SELECT MAX(id) FROM metrics GROUP BY job_id)""").fetchall()
    groups={}
    for row in rows:
        m=json.loads(row["payload"]); topic=json.loads(row["topic"])
        if m.get("views",0)<100 or "completion_rate" not in m: continue
        groups.setdefault(topic["source"],[]).append(m["completion_rate"])
    # Small exploration-preserving bonus, only once 3 distinct posts qualify.
    return {k:round(2*sum(v)/len(v),3) for k,v in groups.items() if len(v)>=3}

def run(cfg, demo=False):
    report={"at":z.utc(),"demo":demo,"generated":[],"published":[],"metrics":[],"archived":[],"errors":[]}
    def action(label,i,fn):
        try:
            fn()
            report[label].append(i)
        except Exception as e:
            report["errors"].append({"stage":label,"job":i,"error":type(e).__name__})
    # Production is independent from already-approved tasks.
    if demo:
        topics=[z.DEMO]
    else:
        try:
            bonus=feedback()
            topics=sorted(z.collect(cfg),key=lambda t:-(t["score"]+bonus.get(t["source"],0)))
        except Exception as e:
            topics=[]; report["errors"].append({"stage":"collect","error":type(e).__name__})
    count=0
    for t in topics:
        if count>=max(0,int(cfg["max_jobs_per_run"])): break
        try:
            i,new=z.process(t,cfg,demo)
            if new: report["generated"].append(i); count+=1
        except Exception as e:
            report["errors"].append({"stage":"generate","job":z.identity(t),"error":type(e).__name__})
            count+=1
    if not demo:
        for row in reversed(z.status()):
            i,s=row["id"],row["state"]
            if s=="approved" and cfg.get("auto_publish_approved") and cfg["live_publish"]:
                action("published",i,lambda:z.publish(i,cfg))
            elif s in ("submitted","published") and cfg["metrics_command"]:
                with z.db() as c:
                    latest=c.execute("SELECT MAX(at) FROM metrics WHERE job_id=?",(i,)).fetchone()[0]
                if not latest or dt.datetime.fromisoformat(latest)<dt.datetime.now(dt.timezone.utc)-dt.timedelta(hours=24):
                    action("metrics",i,lambda:z.metrics(i,cfg))
            if cfg["drive_remote"] and s in ("review","approved","submitted","published"):
                action("archived",i,lambda:z.archive(i,cfg))
    report["feedback_bonus"]=feedback()
    report["status"]=z.status()
    z.jwrite(z.ROOT/"cycle.json",report)
    return report

def notion_status(cfg,report):
    # Only an explicitly designated existing paragraph block is replaced.
    block=cfg.get("notion_status_block_id","")
    if not block: return
    import re
    if not re.fullmatch(r"[a-fA-F0-9-]{32,36}",block): raise ValueError("invalid Notion block ID")
    summary="Zimeiti "+report["at"]+" | "+json.dumps({k:len(report[k]) for k in ("generated","published","metrics","archived","errors")},ensure_ascii=False)
    payload={"paragraph":{"rich_text":[{"type":"text","text":{"content":summary}}]}}
    req=urllib.request.Request("https://api.notion.com/v1/blocks/"+block,data=json.dumps(payload).encode(),
        method="PATCH",headers={"Authorization":"Bearer "+os.environ["NOTION_TOKEN"],
                                "Notion-Version":"2022-06-28","Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=20) as r: r.read()

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--demo",action="store_true")
    args=p.parse_args()
    import fcntl  # POSIX runner (Linux/macOS)
    z.ROOT.mkdir(parents=True,exist_ok=True)
    with (z.ROOT/"cycle.lock").open("a") as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError: raise SystemExit("Another cycle is running")
        cfg=z.config()
        report=run(cfg,args.demo)
        if not args.demo:
            try: notion_status(cfg,report)
            except Exception as e:
                report["errors"].append({"stage":"notion","error":type(e).__name__})
                z.jwrite(z.ROOT/"cycle.json",report)
        print(json.dumps(report,ensure_ascii=False,indent=2))
        if report["errors"]: raise SystemExit(1)

if __name__=="__main__": main()
