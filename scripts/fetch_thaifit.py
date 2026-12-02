#!/usr/bin/env python3
"""ดึงข้อมูล Virtual Run จาก thai.fit (AIVR27) ตรงจาก API — ไม่ต้องใช้ browser / Excel

ใช้:  python3 scripts/fetch_thaifit.py [ไฟล์ปลายทาง]
ค่าเริ่มต้น: $AIR_WORK_DIR/private/thaifit.json  (AIR_WORK_DIR ไม่ตั้ง = โฟลเดอร์แม่ของ site/)

ผลลัพธ์ (ไม่มีอีเมล/รหัสพนักงาน — มีแค่ข้อมูลที่ thai.fit เปิดสาธารณะอยู่แล้ว):
  {"fetched": "<ISO UTC>",
   "people": [{"ticket", "team": "Air|Aqua|Earth|Fire", "name", "strava": bool, "stravaName", "completed": bool,
               "approved": km, "pending": km, "runs": [[km, "<ISO UTC>", status], ...]  (เฉพาะทีม Air)}]}
ถ้าดึงไม่ครบทุก ticket จะไม่เขียนไฟล์ และจบด้วย exit code 1
"""
import json
import os
import ssl
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

CHALLENGE_ID = "uEV6ugniAh-Ug1Q6VP_ga"
CODE = "AIVR27"
API = "https://zone.thai.fit/api/2/all/challenges"
TEAMS = ("Air", "Aqua", "Earth", "Fire")
BATCH, PAUSE, RETRY = 5, 0.25, 3

WORK = Path(os.environ.get("AIR_WORK_DIR") or Path(__file__).resolve().parents[2])

try:  # Python จาก python.org บน Mac ไม่มีใบรับรอง SSL ในตัว
    import certifi
    CTX = ssl.create_default_context(cafile=certifi.where())
except ImportError:
    CTX = ssl.create_default_context()


def get(url):
    last = None
    for i in range(RETRY):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
            with urllib.request.urlopen(req, timeout=30, context=CTX) as r:
                return json.loads(r.read())
        except Exception as e:  # noqa: BLE001 — ลองใหม่ทุกกรณี
            last = e
            time.sleep(1.5 * (i + 1))
    raise RuntimeError(f"{url} → {last}")


def team_of(name):
    return next((t for t in TEAMS if str(name).startswith(t)), None)


def ticket_logs(ticket):
    logs = get(f"{API}/{CODE}/ticket/{ticket}").get("logs") or []
    approved = pending = 0.0
    runs = []
    for lg in logs:
        km = float((lg.get("activity") or {}).get("reps") or 0)
        st = (lg.get("approve") or {}).get("status")
        if st == "approved":
            approved += km
        elif st == "waiting":
            pending += km
        runs.append([round(km, 2), lg.get("date"), st])
    return round(approved, 2), round(pending, 2), runs


def main(dest):
    fetched = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rank = get(f"{API}/{CHALLENGE_ID}/ranking")
    team_name = {t["_id"]: (t.get("name") or {}).get("th", "") for t in rank.get("teams", [])}
    people = []
    for u in rank.get("userChallenges", []):
        team = team_of(team_name.get((u.get("team") or {}).get("_id"), ""))
        if not team:
            continue
        sv = u.get("strava") or {}
        people.append({"ticket": str(u["ticketNo"]), "team": team, "name": str(u.get("name") or "").strip(),  # ห้าม normalize ช่องว่าง — เป็น key ของ snapshot เดิม
                       "strava": bool(u.get("strava")),
                       "stravaName": " ".join(str(sv.get(k) or "").strip() for k in ("firstName", "lastName")).strip(),
                       "completed": bool((u.get("activity") or {}).get("completed"))})
    if not people:
        sys.exit("ranking ว่างเปล่า — ไม่เขียนไฟล์")

    failed = []
    with ThreadPoolExecutor(BATCH) as pool:
        for i in range(0, len(people), BATCH):
            chunk = people[i:i + BATCH]
            for p, res in zip(chunk, pool.map(lambda p: _safe(ticket_logs, p["ticket"]), chunk)):
                if isinstance(res, Exception):
                    failed.append(p["ticket"])
                    continue
                p["approved"], p["pending"], runs = res
                if p["team"] == "Air":
                    p["runs"] = runs
            time.sleep(PAUSE)
    if failed:
        sys.exit(f"ดึงไม่ครบ {len(failed)} ticket (เช่น {failed[:3]}) — ไม่เขียนไฟล์")

    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps({"fetched": fetched, "people": people}, ensure_ascii=False), encoding="utf-8")
    by = {t: sum(1 for p in people if p["team"] == t) for t in TEAMS}
    print(f"เขียน {dest} แล้ว · {len(people)} คน {by}")


def _safe(fn, *a):
    try:
        return fn(*a)
    except Exception as e:  # noqa: BLE001
        return e


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else WORK / "private" / "thaifit.json")
