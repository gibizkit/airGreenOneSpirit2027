#!/usr/bin/env python3
"""สร้าง data.json ให้หน้าเว็บ — เลือกแหล่งข้อมูลได้ 2 แบบ

ใช้:
  python3 scripts/build_data.py --api
      อ่าน $AIR_WORK_DIR/private/thaifit.json (จาก fetch_thaifit.py)
         + $AIR_WORK_DIR/private/air_static.json (จาก export_static.py / GitHub Secret)
      ใช้บน GitHub Actions — ไม่ต้องมี Excel
  python3 scripts/build_data.py [Air_VirtualRun_ThaiFit.xlsx] [รายชื่อนักกีฬา.xlsx]
      แบบเดิม อ่านจาก Excel (ค่าเริ่มต้นหาไฟล์ในโฟลเดอร์แม่ของ site/)

AIR_WORK_DIR ไม่ตั้ง = โฟลเดอร์แม่ของ site/ · snapshot ประวัติอยู่ที่ $AIR_WORK_DIR/snapshots/
ไม่มีการเขียนอีเมลหรือรหัสพนักงานลง data.json
"""
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import challenges as ch

SITE = Path(__file__).resolve().parent.parent
ROOT = SITE.parent
WORK = Path(os.environ.get("AIR_WORK_DIR") or ROOT)
API_MODE = "--api" in sys.argv
_ARGS = [a for a in sys.argv[1:] if not a.startswith("--")]
VR_FILE = Path(_ARGS[0]) if len(_ARGS) > 0 else ROOT / "Air_VirtualRun_ThaiFit.xlsx"
ATH_FILE = Path(_ARGS[1]) if len(_ARGS) > 1 else ROOT / "รายชื่อนักกีฬา.xlsx"
SNAP_DIR = WORK / "snapshots"                    # นอก site/ ไม่ขึ้น git
SNAP_FILE = SNAP_DIR / "air_km.json"
RUNS_FILE = SNAP_DIR / "air_runs.json"
THAIFIT_FILE = WORK / "private" / "thaifit.json"
STATIC_FILE = WORK / "private" / "air_static.json"
CHALLENGE_FILE = SITE / "challenges.json"

TEAMS = [("Air", "Air (เขียว)", "air"), ("Aqua", "Aqua (น้ำเงิน)", "aqua"),
         ("Earth", "Earth (เหลือง)", "earth"), ("Fire", "Fire (แดง)", "fire")]

# ชีต -> (key ในเว็บ, แถวหัวตาราง (1-based), คอลัมน์ที่เป็น checkbox บอกฐาน/ช่วง เริ่มที่ index)
SPORTS = {
    "volleyball": ("GIANT VOLLEYBALL", 2),
    "hyspirit": ("HYSPIRIT", 3),
    "light": ("LIGHT MISSION CHALLENGE", 2),
    "tug": ("ชักเย่อ", 2),
    "spirits": ("5 SPIRITS", 4),
    "parade": ("Parade", None),  # หัวตารางแถว 1: #, Email, Name, ... (ห้ามดึงเบอร์โทร/รหัสพนักงาน)
    "any": ("เล่นอะไรก็ได้", 1),
}


# จำนวนสมาชิกสีเขียวทั้งหมด (ตัวเลขทางการที่กิ๊บให้มา 1 ธ.ค. 2569)
AIR_TOTAL = 360

# ชื่อเล่นที่หาจากไฟล์ไม่เจอ (key = ชื่อภาษาอังกฤษตัวเล็ก)
NICK_OVERRIDES = {
    "pornsumar assavapokee": "ก้อย",
}


def now_bkk():
    """เวลาไทยแบบ naive — เครื่อง GitHub Actions ใช้ UTC จึงห้ามใช้ datetime.now() ตรงๆ"""
    return datetime.now(timezone.utc).replace(tzinfo=None) + timedelta(hours=7)


def num(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


# ---------- แหล่งข้อมูล: ทั้งสองแบบคืนโครงเดียวกัน ----------
# {"updated": "2 ธ.ค. 2026 21:04 น.", "rows": [{ticket, team, tf, strava, approved, pending, completed}],
#  "nick": {ticket: (ชื่อเล่น, ชื่ออังกฤษ)}, "runs": {...} | None}

def excel_source():
    import openpyxl
    wb = openpyxl.load_workbook(VR_FILE, data_only=True)
    updated = None
    try:
        note = wb["สรุปทุกสี"]["A2"].value or ""
        m = re.search(r"ณ (.+?) ·", note)
        updated = m.group(1).strip() if m else None
    except KeyError:
        pass
    rows = []
    for sheet, _, _ in TEAMS:
        for r in wb[sheet].iter_rows(min_row=2, values_only=True):
            if r[0] is None:
                continue
            rows.append({"ticket": str(r[1] or "").strip(), "team": sheet, "tf": str(r[2] or "").strip(),
                         "strava": r[3] == "Y", "approved": num(r[4]), "pending": num(r[5]),
                         "completed": r[7] == "Y"})
    nick = {}
    for r in wb["ThaiFit"].iter_rows(min_row=2, values_only=True):
        if r[14] not in (None, ""):
            nick[str(r[14]).strip()] = (str(r[9] or "").strip(), str(r[7] or "").strip())
    runs = json.loads(RUNS_FILE.read_text(encoding="utf-8")) if RUNS_FILE.exists() else None
    return {"updated": updated, "rows": rows, "nick": nick, "runs": runs}


def _utc_to_bkk(iso):
    return datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S") + timedelta(hours=7)


def api_source(static):
    raw = json.loads(THAIFIT_FILE.read_text(encoding="utf-8"))
    at = _utc_to_bkk(raw["fetched"])
    updated = f"{at.day} {ch.TH_MON_S[at.month]} {at.year} {at:%H:%M} น."
    rows = [{"ticket": p["ticket"], "team": p["team"], "tf": p["name"], "strava": p["strava"],
             "approved": p["approved"], "pending": p["pending"], "completed": p["completed"]}
            for p in raw["people"]]
    # แต่ละครั้งที่วิ่งของทีม Air (เหรียญ My First …) · นับเฉพาะ approved/waiting · key = ticket
    runs = {}
    for p in raw["people"]:
        if p["team"] != "Air":
            continue
        runs[p["ticket"]] = sorted([[round(float(km or 0), 2), _utc_to_bkk(d).strftime(ch.FMT), st]
                                  for km, d, st in p.get("runs", []) if st in ("approved", "waiting") and d],
                                 key=lambda x: x[1])
    runs = {"fetched": at.strftime(ch.FMT), "runs": runs}
    SNAP_DIR.mkdir(parents=True, exist_ok=True)
    RUNS_FILE.write_text(json.dumps(runs, ensure_ascii=False, indent=0), encoding="utf-8")
    nick = {t: tuple(v) for t, v in static["air"].items()}
    return {"updated": updated, "rows": rows, "nick": nick, "runs": runs}


def _who(src, r):
    nk, en = src["nick"].get(r["ticket"], ("", ""))
    return nk, en or " ".join(r["tf"].split())


def virtual_run(src):
    teams = []
    for sheet, label, key in TEAMS:
        rows = [r for r in src["rows"] if r["team"] == sheet]
        approved = sum(r["approved"] for r in rows)
        pending = sum(r["pending"] for r in rows)
        teams.append({
            "key": key,
            "label": label,
            "members": len(rows),
            "strava": sum(1 for r in rows if r["strava"]),
            "submitted": sum(1 for r in rows if r["approved"] + r["pending"] > 0),
            "pending": round(pending, 2),
            "approved": round(approved, 2),
            "finished": sum(1 for r in rows if r["completed"]),
            "total": round(approved + pending, 2),
        })
    return {"updated": src["updated"], "airTotal": AIR_TOTAL, "teams": teams,
            "daily": daily_totals(teams),
            "noStrava": no_strava(src), "top": top_runners(src)}


def daily_totals(teams):
    """ยอดรวมล่าสุดของแต่ละวัน ทุกสี {"YYYY-MM-DD": {"air": km, ...}} — เก็บต่อเนื่องใน data.json เอง
    (อ่านของเดิมจาก site/data.json แล้วทับยอดของวันนี้) ใช้คำนวณ วิ่งเพิ่มวันนี้ / เฉลี่ยต่อวัน บนเว็บ"""
    old = {}
    f = SITE / "data.json"
    if f.exists():
        try:
            old = json.loads(f.read_text(encoding="utf-8")).get("virtualRun", {}).get("daily", {}) or {}
        except (ValueError, AttributeError):
            old = {}
    old[now_bkk().strftime("%Y-%m-%d")] = {t["key"]: t["total"] for t in teams}
    return dict(sorted(old.items()))


def air_rows(src):
    return [r for r in src["rows"] if r["team"] == "Air"]


def no_strava(src):
    """สมาชิก Air ที่สมัคร thai.fit แล้วแต่ยังไม่ Link Strava · ชื่อเล่น + ชื่ออังกฤษ"""
    out = []
    for r in air_rows(src):
        if r["strava"]:
            continue
        nk, name = _who(src, r)
        out.append({"nick": nk, "name": name})
    out.sort(key=lambda p: p["name"].lower())
    return out


def top_runners(src, n=10):
    """นักวิ่งตัวตึงทีม Air เรียงตามระยะรวม"""
    out = []
    for r in air_rows(src):
        km = r["approved"] + r["pending"]
        if km <= 0:
            continue
        nk, name = _who(src, r)
        out.append({"nick": nk, "name": name, "km": round(km, 2),
                    "approved": round(r["approved"], 2), "pending": round(r["pending"], 2)})
    out.sort(key=lambda p: -p["km"])
    return out[:n]


def air_people(src):
    """สมาชิก Air ทุกคน: key = ticket, ชื่อเล่น, ชื่ออังกฤษ, ระยะรวม (สำหรับ Green Challenges)"""
    out = []
    for r in air_rows(src):
        if not r["tf"]:
            continue
        nk, en = src["nick"].get(r["ticket"], ("", ""))
        # key = เลข ticket (ไม่เปลี่ยนแม้คนจะแก้ชื่อบน thai.fit) · tf = ชื่อบน ThaiFit ไว้ค้นหา
        out.append({"key": r["ticket"], "tf": r["tf"], "nick": nk, "name": en or r["tf"],
                    "km": round(r["approved"] + r["pending"], 2), "approved": round(r["approved"], 2)})
    return out


def green_challenges(src):
    people = air_people(src)
    at = ch.parse_updated(src["updated"]) or now_bkk()
    snaps = ch.record_snapshot(SNAP_FILE, at.strftime(ch.FMT), {p["key"]: p["km"] for p in people})
    config = json.loads(CHALLENGE_FILE.read_text(encoding="utf-8"))
    seen = ch.record_approvals(SNAP_FILE, src["runs"])
    return ch.build(config, people, snaps, now_bkk(), src["runs"], seen)


ROLE_SKIP = {"line check", "remark", "เข้ากรุ๊ป line", "gender", "total", "ขาด", "to team", "email", "ส่วนสูง"}


def sheet_people(ws):
    """อ่านรายชื่อจากชีตกีฬา: หาแถวหัวตารางที่มี "ชื่อ-สกุล" แล้วจับคอลัมน์ตามชื่อหัว (ทนต่อการแทรกคอลัมน์/แถว)
    คืน [{name, nick, g, mail, role?}] · ข้ามแถวว่าง, แถวหัวซ้ำ, แถวคั่นอย่าง "ชุดที่ 2" """
    rows = list(ws.iter_rows(values_only=True))
    hi = next((i for i, r in enumerate(rows) if any(str(v or "").strip() == "ชื่อ-สกุล" for v in r)), None)
    if hi is None:
        return []
    head = [str(v or "").strip() for v in rows[hi]]
    low = [h.lower() for h in head]
    ci = lambda *ns: next((low.index(n) for n in ns if n in low), None)
    i_name, i_nick, i_mail, i_g = ci("ชื่อ-สกุล"), ci("ชื่อเล่น"), ci("email"), ci("เพศ")
    roles = [i for i, h in enumerate(low) if h and i not in (i_name, i_nick, i_mail, i_g)
             and i > i_name and h not in ROLE_SKIP]
    cell = lambda r, i: str(r[i]).strip() if i is not None and i < len(r) and r[i] not in (None, 0) else ""
    out = []
    for r in rows[hi + 1:]:
        name = cell(r, i_name)
        if not name or name == "ชื่อ-สกุล" or name.startswith("ชุดที่") or name.isdigit():
            continue
        g = cell(r, i_g).upper()
        p = {"name": name, "nick": cell(r, i_nick), "g": g if g in ("M", "F") else "", "mail": cell(r, i_mail).lower()}
        rl = [head[i] for i in roles if i < len(r) and r[i] is True]
        if rl:
            p["role"] = rl[0]
        out.append(p)
    return out


def people_lookup(wb):
    """email -> (ชื่อเล่น, เพศ, ชื่ออังกฤษ) จากชีตกีฬาอื่น + ชีต ThaiFit ใช้เติมข้อมูลให้ Parade"""
    look = {}
    import openpyxl
    try:
        vr = openpyxl.load_workbook(VR_FILE, data_only=True)["ThaiFit"]
        for r in vr.iter_rows(min_row=2, values_only=True):
            if r[12]:
                look[str(r[12]).strip().lower()] = [str(r[9] or "").strip(), "", str(r[7] or "").strip()]
    except (KeyError, FileNotFoundError):
        pass
    for key, (sheet, hdr) in SPORTS.items():
        if hdr is None or sheet not in wb.sheetnames:
            continue
        for p in sheet_people(wb[sheet]):
            if "@" in p["mail"]:
                e = look.setdefault(p["mail"], ["", "", ""])
                e[0] = e[0] or p["nick"]
                e[1] = e[1] or p["g"]
                e[2] = e[2] or p["name"]
    return look


def parade(wb, sheet, look):
    rows = list(wb[sheet].iter_rows(values_only=True))
    head = [str(h or "").strip().lower() for h in rows[0]]
    ci = lambda n: head.index(n) if n in head else None
    first = lambda *ns: next((ci(n) for n in ns if ci(n) is not None), None)
    i_mail, i_name = ci("email"), ci("name")
    i_nick, i_g = first("ชื่อเล่น", "nickname", "nick"), first("เพศ", "gender", "sex")
    cell = lambda r, i: str(r[i] or "").strip() if i is not None and i < len(r) else ""
    people = []
    for r in rows[1:]:
        name, mail = cell(r, i_name), cell(r, i_mail).lower()
        if not name and not mail:
            continue
        nick, g, en = look.get(mail, ["", "", ""])
        name = name or en
        # ค่าในชีต Parade มาก่อน > ชื่อเล่นที่แก้มือ > ที่หาเจอจากชีตอื่น
        nick = cell(r, i_nick) or NICK_OVERRIDES.get(name.lower(), "") or nick
        g = cell(r, i_g).upper()[:1] or g
        people.append({"name": name, "nick": nick, "g": g if g in ("M", "F") else ""})
    return people


def athletes():
    import openpyxl
    wb = openpyxl.load_workbook(ATH_FILE, data_only=True)
    look = people_lookup(wb)
    out = {}
    for key, (sheet, hdr) in SPORTS.items():
        if sheet not in wb.sheetnames:
            out[key] = []
            continue
        if hdr is None:
            out[key] = parade(wb, sheet, look)
            continue
        people = [{k: v for k, v in p.items() if k != "mail"} for p in sheet_people(wb[sheet])]
        out[key] = people
    return out


def mask(name):
    """ปิดชื่อจริง: 3 ตัวแรกของชื่อ + * และ 3 ตัวแรกของนามสกุล + *  เช่น "Paitoon Kurusa" -> "Pai* Kur*" """
    w = str(name or "").split()
    m = lambda x: x[:3] + "*"
    return f"{m(w[0])} {m(w[-1])}" if len(w) > 1 else (m(w[0]) if w else "")


def mask_all(obj):
    """แทนค่า "name" ทุกจุดด้วยชื่อที่ปิดแล้ว ก่อนเขียนลง data.json (เว็บสาธารณะ)"""
    if isinstance(obj, dict):
        return {k: (mask(v) if k == "name" else mask_all(v)) for k, v in obj.items()}
    if isinstance(obj, list):
        return [mask_all(v) for v in obj]
    return obj


def main():
    if API_MODE:
        static = json.loads(STATIC_FILE.read_text(encoding="utf-8"))
        src, ath = api_source(static), static["athletes"]
    else:
        src, ath = excel_source(), athletes()
    data = {
        "generated": now_bkk().strftime("%Y-%m-%d %H:%M"),
        "virtualRun": virtual_run(src),
        "athletes": ath,
    }
    vr_out = data["virtualRun"]
    vr_out["noStrava"], vr_out["top"] = mask_all(vr_out["noStrava"]), mask_all(vr_out["top"])
    data["athletes"] = mask_all(data["athletes"])
    data["challenges"] = mask_all(green_challenges(src))
    dest = SITE / "data.json"
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
    vr = data["virtualRun"]["teams"][0]
    print(f"เขียน {dest.name} แล้ว · Air สมาชิก {vr['members']} รออนุมัติ {vr['pending']} km")
    c = data["challenges"]
    print(f"  challenges: snapshot {c['trackingSince']} → {c['asOf']} · feed {len(c['feed'])} รายการ")
    for k, v in data["athletes"].items():
        print(f"  {k}: {len(v)} คน")


if __name__ == "__main__":
    main()
