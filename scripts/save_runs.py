#!/usr/bin/env python3
"""เก็บ "แต่ละครั้งที่วิ่ง" ของสมาชิก Air สำหรับเหรียญ My First 5K / 10K / Half

ใช้:  python3 scripts/save_runs.py <runs_raw.json>
  runs_raw.json = {"fetched": ISO, "runs": {"<ticketNo>": [[km, "<ISO date UTC>", "<approve.status>"], ...]}}
  (ดึงจาก API ticket ของ thai.fit ใน scheduled task เดียวกับที่อัปเดต Excel)

เขียนลง ../snapshots/air_runs.json (นอก site/ ไม่ขึ้น git) · key = ชื่อบน ThaiFit (ไม่เก็บ ticket/อีเมล)
นับเฉพาะ approved + waiting (rejected ไม่นับ) · เวลาแปลงเป็นเวลาไทย
"""
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import openpyxl

SITE = Path(__file__).resolve().parent.parent
ROOT = SITE.parent
VR_FILE = ROOT / "Air_VirtualRun_ThaiFit.xlsx"
OUT = ROOT / "snapshots" / "air_runs.json"


def bkk(iso):
    t = datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S") + timedelta(hours=7)
    return t.strftime("%Y-%m-%d %H:%M")


def main(raw_path):
    raw = json.loads(Path(raw_path).read_text(encoding="utf-8"))
    ws = openpyxl.load_workbook(VR_FILE, read_only=True, data_only=True)["Air"]
    name_of = {str(r[1]).strip(): str(r[2]).strip()
               for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None and r[1] and r[2]}
    runs, missing = {}, 0
    for ticket, logs in raw["runs"].items():
        name = name_of.get(str(ticket).strip())
        if not name:
            missing += 1
            continue
        keep = sorted([[round(float(km or 0), 2), bkk(d), st] for km, d, st in logs
                       if st in ("approved", "waiting") and d], key=lambda x: x[1])
        runs[name] = keep
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"fetched": bkk(raw["fetched"]), "runs": runs}, ensure_ascii=False, indent=0),
                   encoding="utf-8")
    n = sum(len(v) for v in runs.values())
    print(f"เขียน {OUT.name} แล้ว · {len(runs)} คน {n} ครั้ง" + (f" · ไม่เจอ ticket ใน Excel {missing}" if missing else ""))


if __name__ == "__main__":
    main(sys.argv[1])
