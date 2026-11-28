#!/usr/bin/env python3
"""Local incident timeline and post-incident report manager."""
import argparse, sqlite3, sys
from pathlib import Path
from datetime import datetime, timezone

def connect(path):
    db=sqlite3.connect(path)
    db.row_factory=sqlite3.Row
    db.executescript("""
    CREATE TABLE IF NOT EXISTS incidents(id INTEGER PRIMARY KEY, title TEXT NOT NULL, severity TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'open', created TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS events(id INTEGER PRIMARY KEY, incident_id INTEGER NOT NULL REFERENCES incidents(id), at TEXT NOT NULL, kind TEXT NOT NULL, detail TEXT NOT NULL);
    CREATE TABLE IF NOT EXISTS actions(id INTEGER PRIMARY KEY, incident_id INTEGER NOT NULL REFERENCES incidents(id), owner TEXT NOT NULL, task TEXT NOT NULL, done INTEGER NOT NULL DEFAULT 0);
    """)
    db.execute("PRAGMA foreign_keys=ON")
    return db

def create_incident(db,title,severity):
    if not title.strip(): raise ValueError("title cannot be empty")
    if severity not in {"low","medium","high","critical"}: raise ValueError("invalid severity")
    cur=db.execute("INSERT INTO incidents(title,severity,created) VALUES(?,?,?)",(title.strip(),severity,datetime.now(timezone.utc).isoformat()))
    db.commit(); return cur.lastrowid

def add_event(db,incident_id,detail,kind="note",at=None):
    if not detail.strip(): raise ValueError("event detail cannot be empty")
    if not db.execute("SELECT 1 FROM incidents WHERE id=?",(incident_id,)).fetchone(): raise ValueError("incident not found")
    db.execute("INSERT INTO events(incident_id,at,kind,detail) VALUES(?,?,?,?)",(incident_id,at or datetime.now(timezone.utc).isoformat(),kind,detail.strip()))
    db.commit()

def add_action(db,incident_id,task,owner):
    if not task.strip() or not owner.strip(): raise ValueError("task and owner are required")
    if not db.execute("SELECT 1 FROM incidents WHERE id=?",(incident_id,)).fetchone(): raise ValueError("incident not found")
    db.execute("INSERT INTO actions(incident_id,owner,task) VALUES(?,?,?)",(incident_id,owner.strip(),task.strip())); db.commit()

def render_report(db,incident_id):
    inc=db.execute("SELECT * FROM incidents WHERE id=?",(incident_id,)).fetchone()
    if not inc: raise ValueError("incident not found")
    events=db.execute("SELECT * FROM events WHERE incident_id=? ORDER BY at,id",(incident_id,)).fetchall()
    actions=db.execute("SELECT * FROM actions WHERE incident_id=? ORDER BY id",(incident_id,)).fetchall()
    lines=[f"# Incident {inc['id']}: {inc['title']}","",f"- Severity: {inc['severity']}",f"- Status: {inc['status']}",f"- Created: {inc['created']}","","## Timeline",""]
    lines += [f"- **{e['at']} — {e['kind']}**: {e['detail']}" for e in events] or ["_No events recorded._"]
    lines += ["","## Follow-up actions",""]
    lines += [f"- [{'x' if a['done'] else ' '}] {a['task']} — {a['owner']}" for a in actions] or ["_No actions recorded._"]
    return "\n".join(lines)+"\n"

def self_test():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        db=connect(Path(d)/"test.db"); iid=create_incident(db,"Test outage","high")
        add_event(db,iid,"Alert received",at="2026-01-01T00:00:00+00:00"); add_action(db,iid,"Add test","dev")
        report=render_report(db,iid)
        assert "Test outage" in report and "Alert received" in report and "Add test" in report
        try: create_incident(db,"","low")
        except ValueError: pass
        else: raise AssertionError("empty title accepted")
        db.close()
    print("IncidentKit self-test: OK")

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument("--db",default="incidentkit.db"); p.add_argument("--self-test",action="store_true")
    sub=p.add_subparsers(dest="cmd")
    n=sub.add_parser("new"); n.add_argument("title"); n.add_argument("--severity",choices=["low","medium","high","critical"],default="medium")
    e=sub.add_parser("event"); e.add_argument("id",type=int); e.add_argument("detail"); e.add_argument("--kind",default="note")
    a=sub.add_parser("action"); a.add_argument("id",type=int); a.add_argument("task"); a.add_argument("--owner",required=True)
    r=sub.add_parser("report"); r.add_argument("id",type=int); r.add_argument("--output",type=Path)
    sub.add_parser("list")
    x=p.parse_args()
    if x.self_test: self_test(); return 0
    if not x.cmd: p.print_help(); return 2
    try:
        db=connect(x.db)
        if x.cmd=="new": print(create_incident(db,x.title,x.severity))
        elif x.cmd=="event": add_event(db,x.id,x.detail,x.kind); print("event added")
        elif x.cmd=="action": add_action(db,x.id,x.task,x.owner); print("action added")
        elif x.cmd=="report":
            value=render_report(db,x.id)
            if x.output: x.output.write_text(value,encoding="utf-8"); print(x.output)
            else: print(value,end="")
        elif x.cmd=="list":
            for row in db.execute("SELECT id,severity,status,title FROM incidents ORDER BY id DESC"): print(f"{row['id']} [{row['severity']}/{row['status']}] {row['title']}")
        db.close(); return 0
    except (OSError,ValueError,sqlite3.Error) as exc: print(f"error: {exc}",file=sys.stderr); return 1
if __name__=="__main__": raise SystemExit(main())
