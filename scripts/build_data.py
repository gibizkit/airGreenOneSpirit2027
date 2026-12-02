#!/usr/bin/env python3
"""อ่านไฟล์ Excel 2 ไฟล์ แล้วสร้าง data.json ให้หน้าเว็บ

ใช้:  python3 scripts/build_data.py [Air_VirtualRun_ThaiFit.xlsx] [รายชื่อนักกีฬา.xlsx]
ค่าเริ่มต้นจะหาไฟล์ในโฟลเดอร์แม่ของ site/

ไม่มีการเขียนอีเมลหรือรหัสพนักงานลง data.json
"""
import json
import re
import sys
from datetime import datetime
from pathlib import Path

import openpyxl

import challenges as ch

SITE = Path(__file__).resolve().parent.parent
ROOT = SITE.parent
VR_FILE = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "Air_VirtualRun_ThaiFit.xlsx"
ATH_FILE = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "รายชื่อนักกีฬา.xlsx"
SNAP_FILE = ROOT / "snapshots" / "air_km.json"   # นอก site/ ไม่ขึ้น git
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


def num(v):
    try:
        return float(v or 0)
    except (TypeError, ValueError):
        return 0.0


def virtual_run():
    wb = openpyxl.load_workbook(VR_FILE, data_only=True)
    updated = None
    try:
        note = wb["สรุปทุกสี"]["A2"].value or ""
        m = re.search(r"ณ (.+?) ·", note)
        updated = m.group(1).strip() if m else None
    except KeyError:
        pass
    teams = []
    for sheet, label, key in TEAMS:
        rows = [r for r in wb[sheet].iter_rows(min_row=2, values_only=True) if r[0] is not None]
        approved = sum(num(r[4]) for r in rows)
        pending = sum(num(r[5]) for r in rows)
        teams.append({
            "key": key,
            "label": label,
            "members": len(rows),
            "strava": sum(1 for r in rows if r[3] == "Y"),
            "submitted": sum(1 for r in rows if num(r[4]) + num(r[5]) > 0),
            "pending": round(pending, 2),
            "approved": round(approved, 2),
            "finished": sum(1 for r in rows if r[7] == "Y"),
            "total": round(approved + pending, 2),
        })
    return {"updated": updated, "airTotal": AIR_TOTAL, "teams": teams,
            "noStrava": no_strava(wb), "top": top_runners(wb)}


def no_strava(wb):
    """สมาชิก Air ที่สมัคร thai.fit แล้วแต่ยังไม่ Link Strava · ชื่อเล่น + ชื่ออังกฤษจากชีต ThaiFit"""
    by_ticket = {}
    for r in wb["ThaiFit"].iter_rows(min_row=2, values_only=True):
        if r[14] not in (None, ""):
            by_ticket[str(r[14]).strip()] = (str(r[9] or "").strip(), str(r[7] or "").strip())
    out = []
    for r in wb["Air"].iter_rows(min_row=2, values_only=True):
        if r[0] is None or r[3] == "Y":
            continue
        nk, en = by_ticket.get(str(r[1]).strip(), ("", ""))
        out.append({"nick": nk, "name": en or " ".join(str(r[2] or "").split())})
    out.sort(key=lambda p: p["name"].lower())
    return out


def top_runners(wb, n=10):
    """นักวิ่งตัวตึงทีม Air เรียงตามระยะรวม · จับคู่ชื่อเล่นจากชีต ThaiFit"""
    nick = {}
    if "ThaiFit" in wb.sheetnames:
        for r in wb["ThaiFit"].iter_rows(min_row=2, values_only=True):
            if r[15]:
                nick[str(r[15]).strip().lower()] = (r[9] or "", r[7] or "")
    rows = [r for r in wb["Air"].iter_rows(min_row=2, values_only=True) if r[0] is not None]
    out = []
    for r in rows:
        km = num(r[4]) + num(r[5])
        if km <= 0:
            continue
        tf = str(r[2] or "").strip()
        nk, en = nick.get(tf.lower(), ("", ""))
        out.append({"nick": str(nk).strip(), "name": str(en).strip() or tf, "km": round(km, 2),
                    "approved": round(num(r[4]), 2), "pending": round(num(r[5]), 2)})
    out.sort(key=lambda p: -p["km"])
    return out[:n]


def air_people():
    """สมาชิก Air ทุกคน: key = ชื่อบน ThaiFit, ชื่อเล่น, ชื่ออังกฤษ, ระยะรวม (สำหรับ Green Challenges)"""
    wb = openpyxl.load_workbook(VR_FILE, data_only=True)
    nick = {}
    for r in wb["ThaiFit"].iter_rows(min_row=2, values_only=True):
        if r[15]:
            nick[str(r[15]).strip().lower()] = (str(r[9] or "").strip(), str(r[7] or "").strip())
    out = []
    for r in wb["Air"].iter_rows(min_row=2, values_only=True):
        if r[0] is None or not r[2]:
            continue
        tf = str(r[2]).strip()
        nk, en = nick.get(tf.lower(), ("", ""))
        out.append({"key": tf, "nick": nk, "name": en or tf, "km": round(num(r[4]) + num(r[5]), 2),
                    "approved": round(num(r[4]), 2)})
    return out


def green_challenges(updated):
    people = air_people()
    at = ch.parse_updated(updated) or datetime.now()
    snaps = ch.record_snapshot(SNAP_FILE, at.strftime(ch.FMT), {p["key"]: p["km"] for p in people})
    config = json.loads(CHALLENGE_FILE.read_text(encoding="utf-8"))
    runs_file = ROOT / "snapshots" / "air_runs.json"   # แต่ละครั้งที่วิ่ง (scripts/save_runs.py)
    runs = json.loads(runs_file.read_text(encoding="utf-8")) if runs_file.exists() else None
    return ch.build(config, people, snaps, datetime.now(), runs)


def people_lookup(wb):
    """email -> (ชื่อเล่น, เพศ, ชื่ออังกฤษ) จากชีตกีฬาอื่น + ชีต ThaiFit ใช้เติมข้อมูลให้ Parade"""
    look = {}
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
        for r in list(wb[sheet].iter_rows(values_only=True))[hdr:]:
            if r and len(r) > 3 and r[2] and "@" in str(r[2]):
                e = look.setdefault(str(r[2]).strip().lower(), ["", "", ""])
                e[0] = e[0] or str(r[1] or "").strip()
                e[1] = e[1] or str(r[3] or "").strip().upper()
                e[2] = e[2] or str(r[0] or "").strip()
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
        rows = list(wb[sheet].iter_rows(values_only=True))
        head = rows[hdr - 1]
        people = []
        for r in rows[hdr:]:
            if not r or not r[0] or not str(r[0]).strip():
                continue
            p = {"name": str(r[0]).strip(), "nick": (str(r[1]).strip() if r[1] else ""),
                 "g": (str(r[3]).strip().upper() if len(r) > 3 and r[3] else "")}
            roles = [str(head[i]).strip() for i in range(4, min(len(head), len(r)))
                     if head[i] and r[i] is True]
            if roles:
                p["role"] = roles[0]
            people.append(p)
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
    data = {
        "generated": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "virtualRun": virtual_run(),
        "athletes": athletes(),
    }
    vr_out = data["virtualRun"]
    vr_out["noStrava"], vr_out["top"] = mask_all(vr_out["noStrava"]), mask_all(vr_out["top"])
    data["athletes"] = mask_all(data["athletes"])
    data["challenges"] = mask_all(green_challenges(vr_out["updated"]))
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
