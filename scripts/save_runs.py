#!/usr/bin/env python3
"""เก็บ "แต่ละครั้งที่วิ่ง" ของสมาชิก Air สำหรับเหรียญ My First 5K / 10K / Half (ใช้กับ flow Excel เดิม)

ใช้:  python3 scripts/save_runs.py <runs_raw.json>
  runs_raw.json = {"fetched": ISO, "runs": {"<ticketNo>": [[km, "<ISO date UTC>", "<approve.status>"], ...]}}

เขียนลง ../snapshots/air_runs.json (นอก site/ ไม่ขึ้น git) · key = เลข ticket
นับเฉพาะ approved + waiting (rejected ไม่นับ) · เวลาแปลงเป็นเวลาไทย
(flow ใหม่บน GitHub Actions ไม่ใช้ไฟล์นี้ — build_data.py --api สร้าง air_runs.json เอง)
"""
import json
import os
import sys
from datetime import datetime, timedelta
from pathlib import Path

WORK = Path(os.environ.get("AIR_WORK_DIR") or Path(__file__).resolve().parents[2])
OUT = WORK / "snapshots" / "air_runs.json"


def bkk(iso):
    t = datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S") + timedelta(hours=7)
    return t.strftime("%Y-%m-%d %H:%M")


def main(raw_path):
    raw = json.loads(Path(raw_path).read_text(encoding="utf-8"))
    runs = {str(t).strip(): sorted([[round(float(km or 0), 2), bkk(d), st] for km, d, st in logs
                                    if st in ("approved", "waiting") and d], key=lambda x: x[1])
            for t, logs in raw["runs"].items()}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"fetched": bkk(raw["fetched"]), "runs": runs}, ensure_ascii=False, indent=0),
                   encoding="utf-8")
    print(f"เขียน {OUT.name} แล้ว · {len(runs)} คน {sum(len(v) for v in runs.values())} ครั้ง")


if __name__ == "__main__":
    main(sys.argv[1])
