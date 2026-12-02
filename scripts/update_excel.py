#!/usr/bin/env python3
"""อัปเดต Air_VirtualRun_ThaiFit.xlsx จาก thai.fit — รันเองในเครื่อง ไม่ใช้ Claude / ไม่เสีย token

ใช้:  python3 scripts/update_excel.py            (ดึงข้อมูลใหม่จาก thai.fit ก่อน ~1 นาที)
      python3 scripts/update_excel.py --cached   (ใช้ private/thaifit.json ที่ดึงไว้แล้ว)

ทำอะไร:
 1. backup ไฟล์เดิมไว้ที่ กีฬาสี2027/backups/ (เก็บ 30 ไฟล์ล่าสุด)
 2. ชีต Air / Aqua / Earth / Fire: เขียนใหม่ทั้งชีตจาก API (เรียงตามชื่อ)
 3. ชีต "สรุปทุกสี": ขยายช่วงสูตรให้ถึงแถวสุดท้าย + เวลาที่ดึง (A2)
 4. ชีต ThaiFit: ระยะอนุมัติแล้ว/รออนุมัติ + Link Strava ของทุกแถวที่มี Ticket
    สมาชิก Air ที่สมัครใหม่: จับคู่อัตโนมัติเฉพาะ "ชื่อตรงกันเป๊ะ" (EN/TH/Strava) ที่เหลือจะแสดงรายชื่อให้จับคู่เอง
 5. ตรวจผลกับ API แล้วสรุปเทียบรอบก่อน
ถ้าเปิดไฟล์ค้างใน Excel อยู่ จะไม่แก้ไฟล์ (ปิด Excel ก่อน)
"""
import json
import re
import shutil
import subprocess
import sys
from copy import copy
from datetime import datetime, timedelta
from pathlib import Path

import openpyxl
from openpyxl.comments import Comment
from openpyxl.formatting.formatting import ConditionalFormattingList

import challenges as ch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
XLSX = ROOT / "Air_VirtualRun_ThaiFit.xlsx"
RAW = ROOT / "private" / "thaifit.json"
BACKUPS = ROOT / "backups"
KEEP = 30
TEAMS = ("Air", "Aqua", "Earth", "Fire")
TITLES = ("นางสาว", "นาง", "นาย", "น.ส.", "ms.", "mrs.", "mr.", "miss")


def norm(s):
    s = re.sub(r"\s+", " ", str(s or "")).strip().lower()
    for t in TITLES:
        if s.startswith(t):
            s = s[len(t):].strip()
            break
    return s


def th_time(iso):
    at = datetime.strptime(iso[:19], "%Y-%m-%dT%H:%M:%S") + timedelta(hours=7)
    return f"{at.day} {ch.TH_MON_S[at.month]} {at.year} {at:%H:%M} น."


def col_map(ws):
    return {str(c.value).strip(): c.column for c in ws[1] if c.value}


def team_stats(rows):
    """rows = [(ticket, name, strava Y/N, approved, pending, completed Y/N)]"""
    ap = sum(r[3] or 0 for r in rows)
    pe = sum(r[4] or 0 for r in rows)
    return {"members": len(rows), "strava": sum(r[2] == "Y" for r in rows),
            "submitted": sum((r[3] or 0) + (r[4] or 0) > 0 for r in rows),
            "approved": round(ap, 2), "pending": round(pe, 2), "total": round(ap + pe, 2)}


def read_team(ws):
    return [(str(r[1]).strip(), r[2], r[3], r[4] or 0, r[5] or 0, r[7])
            for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None]


def write_team(ws, people):
    style = [(copy(c.font), copy(c.fill), copy(c.border), copy(c.alignment), c.number_format, copy(c.protection))
             for c in ws[2][:8]]
    old_cf = [(str(cf.sqref), list(cf.rules)) for cf in ws.conditional_formatting]
    people = sorted(people, key=lambda p: p["name"].lower())
    for i, p in enumerate(people, start=1):
        r = i + 1
        vals = [i, p["ticket"], p["name"], "Y" if p["strava"] else "N", round(p["approved"], 2),
                round(p["pending"], 2), f"=E{r}+F{r}", "Y" if p["completed"] else "N"]
        for j, v in enumerate(vals, start=1):
            c = ws.cell(r, j, v)
            c.font, c.fill, c.border, c.alignment, c.number_format, c.protection = style[j - 1]
    last = len(people) + 1
    if ws.max_row > last:
        ws.delete_rows(last + 1, ws.max_row - last)
    ws.auto_filter.ref = f"A1:H{last}"
    ws.conditional_formatting = ConditionalFormattingList()
    for ref, rules in old_cf:
        ref = f"D2:D{last}" if ref.startswith("D") else ref
        for rule in rules:
            ws.conditional_formatting.add(ref, rule)
    return last


def update_summary(ws, lasts, updated):
    for row in ws.iter_rows(min_row=5, max_row=8):
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                c.value = re.sub(r"\b(Air|Aqua|Earth|Fire)!([A-H])2:([A-H])\d+",
                                 lambda m: f"{m[1]}!{m[2]}2:{m[3]}{lasts[m[1]]}", c.value)
    note = ws["A2"].value or ""
    ws["A2"] = (re.sub(r"ณ .+? ·", f"ณ {updated} ·", note) if "ณ " in note
                else f"ดึงจาก thai.fit (AIVR27) ณ {updated} · เปิดส่งผล 1 ธ.ค. 2026 00:00 น.")


def update_thaifit(ws, air, updated):
    cm = col_map(ws)
    need = ["สมัคร thai.fit แล้ว", "Link Strava แล้ว", "ระยะอนุมัติแล้ว (km)", "ระยะรออนุมัติ (km)",
            "Name (EN)", "Name (TH)", "Nickname", "Ticket", "ชื่อบน THAIFIT", "ชื่อบน Strava", "หมายเหตุ"]
    miss = [h for h in need if h not in cm]
    if miss:
        sys.exit(f"ชีต ThaiFit ไม่มีหัวคอลัมน์: {miss} — ไม่แก้ไฟล์")
    C = {h: cm[h] for h in need}
    by_ticket = {p["ticket"]: p for p in air}
    seen, free = set(), []
    for r in range(2, ws.max_row + 1):
        t = ws.cell(r, C["Ticket"]).value
        t = str(t).strip() if t not in (None, "") else ""
        if not t:
            if ws.cell(r, C["Name (EN)"]).value or ws.cell(r, C["Name (TH)"]).value:
                free.append(r)
            continue
        seen.add(t)
        p = by_ticket.get(t)
        _fill(ws, r, C, p)
    # สมาชิก Air ที่ยังไม่อยู่ในชีต → จับคู่เฉพาะชื่อตรงกันเป๊ะ และต้องเจอแค่แถวเดียว
    matched, unmatched = [], []
    for p in air:
        if p["ticket"] in seen:
            continue
        keys = {k for k in (norm(p["name"]), norm(p.get("stravaName"))) if k}
        hits = [r for r in free if keys & {norm(ws.cell(r, C["Name (EN)"]).value), norm(ws.cell(r, C["Name (TH)"]).value)}]
        if len(hits) == 1:
            r = hits[0]
            free.remove(r)
            ws.cell(r, C["Ticket"], int(p["ticket"]) if p["ticket"].isdigit() else p["ticket"])
            ws.cell(r, C["ชื่อบน THAIFIT"], p["name"])
            ws.cell(r, C["หมายเหตุ"], "ชื่อตรงกัน (อัตโนมัติ)")
            _fill(ws, r, C, p)
            matched.append((p, ws.cell(r, C["Nickname"]).value or ""))
        else:
            unmatched.append((p, len(hits)))
    for h in ("ระยะอนุมัติแล้ว (km)", "ระยะรออนุมัติ (km)"):
        cell = ws.cell(1, C[h])
        cell.comment = Comment(f"ดึงจาก thai.fit ล่าสุด {updated}", cell.comment.author if cell.comment else "update_excel.py")
    return matched, unmatched


def _fill(ws, r, C, p):
    if not p:  # มี ticket ในชีต แต่ไม่อยู่ทีม Air บน thai.fit แล้ว — ไม่แตะ
        return
    ws.cell(r, C["สมัคร thai.fit แล้ว"], "Y")
    ws.cell(r, C["Link Strava แล้ว"], "Y" if p["strava"] else "N")
    if p["strava"] and p.get("stravaName"):
        ws.cell(r, C["ชื่อบน Strava"], p["stravaName"])
    for h, k in (("ระยะอนุมัติแล้ว (km)", "approved"), ("ระยะรออนุมัติ (km)", "pending")):
        c = ws.cell(r, C[h], round(p[k], 2))
        c.number_format = "0.00"


def prune_backups():
    files = sorted(BACKUPS.glob("Air_VirtualRun_ThaiFit_*.xlsx"))
    for f in files[:-KEEP]:
        f.unlink()


def main():
    if not XLSX.exists():
        sys.exit(f"ไม่เจอ {XLSX}")
    if (XLSX.parent / f"~${XLSX.name}").exists():
        sys.exit("ไฟล์ Excel เปิดค้างอยู่ — ปิด Excel ก่อนแล้วรันใหม่ (ไม่ได้แก้ไฟล์)")
    if "--cached" not in sys.argv:
        print("ดึงข้อมูลจาก thai.fit … (~1 นาที)", flush=True)
        subprocess.run([sys.executable, str(HERE / "fetch_thaifit.py"), str(RAW)], check=True)
    raw = json.loads(RAW.read_text(encoding="utf-8"))
    people, updated = raw["people"], th_time(raw["fetched"])
    if any("approved" not in p for p in people):
        sys.exit("ข้อมูล thai.fit ไม่ครบ — ไม่แก้ไฟล์")

    BACKUPS.mkdir(exist_ok=True)
    backup = BACKUPS / f"Air_VirtualRun_ThaiFit_{datetime.now():%Y%m%d_%H%M%S}.xlsx"
    shutil.copy2(XLSX, backup)
    prune_backups()

    wb = openpyxl.load_workbook(XLSX)
    before = {t: team_stats(read_team(wb[t])) for t in TEAMS}
    lasts = {t: write_team(wb[t], [p for p in people if p["team"] == t]) for t in TEAMS}
    update_summary(wb["สรุปทุกสี"], lasts, updated)
    air = [p for p in people if p["team"] == "Air"]
    matched, unmatched = update_thaifit(wb["ThaiFit"], air, updated)
    wb.calculation.fullCalcOnLoad = True   # ให้ Excel คำนวณสูตรใหม่ตอนเปิด
    try:
        wb.save(XLSX)
    except PermissionError:
        sys.exit("บันทึกไม่ได้ — ไฟล์อาจเปิดค้างใน Excel (ไฟล์เดิมยังอยู่ครบ)")

    # ---------- ตรวจผล ----------
    wb2 = openpyxl.load_workbook(XLSX)
    after = {t: team_stats(read_team(wb2[t])) for t in TEAMS}
    api = {t: team_stats([(p["ticket"], p["name"], "Y" if p["strava"] else "N", p["approved"], p["pending"], "")
                          for p in people if p["team"] == t]) for t in TEAMS}
    bad = [t for t in TEAMS if after[t] != api[t]]
    tf = col_map(wb2["ThaiFit"])
    tf_pending = sum(r[tf["ระยะรออนุมัติ (km)"] - 1] or 0 for r in wb2["ThaiFit"].iter_rows(min_row=2, values_only=True)
                     if isinstance(r[tf["ระยะรออนุมัติ (km)"] - 1], (int, float)))

    print(f"\n✅ อัปเดตแล้ว · ข้อมูล ณ {updated}")
    print(f"   backup: {backup}")
    print(f"\n{'ทีม':6} {'คน':>4} {'Strava':>6} {'ส่งผล':>5} {'อนุมัติ':>9} {'รออนุมัติ':>9} {'รวม km':>9}  เทียบรอบก่อน")
    for t in sorted(TEAMS, key=lambda t: -after[t]["total"]):
        a, b = after[t], before[t]
        d = a["total"] - b["total"]
        print(f"{t:6} {a['members']:>4} {a['strava']:>6} {a['submitted']:>5} {a['approved']:>9.2f} {a['pending']:>9.2f} "
              f"{a['total']:>9.2f}  {d:+.2f} km" + (f", {a['members'] - b['members']:+d} คน" if a["members"] != b["members"] else ""))
    if bad:
        print(f"\n⚠️  ตัวเลขในไฟล์ไม่ตรง API: {bad} — ตรวจไฟล์ หรือกู้จาก backup")
    if abs(tf_pending - after["Air"]["pending"]) > 0.01:
        print(f"\n⚠️  ระยะรออนุมัติในชีต ThaiFit ({tf_pending:.2f}) ≠ ชีต Air ({after['Air']['pending']:.2f}) "
              "— มีสมาชิก Air ที่ยังไม่ได้จับคู่")
    if matched:
        print(f"\n🆕 จับคู่สมาชิก Air ใหม่อัตโนมัติ {len(matched)} คน:")
        for p, nick in matched:
            print(f"   - ticket {p['ticket']} · {p['name']}" + (f" ({nick})" if nick else ""))
    if unmatched:
        print(f"\n❓ สมาชิก Air ที่จับคู่กับรายชื่อไม่ได้ {len(unmatched)} คน (ใส่ Ticket ในชีต ThaiFit เอง หรือถาม Claude):")
        for p, n in unmatched:
            why = "เจอหลายแถวชื่อซ้ำ" if n > 1 else "ไม่เจอชื่อตรงกัน"
            sv = f" · Strava: {p['stravaName']}" if p.get("stravaName") else ""
            print(f"   - ticket {p['ticket']} · {p['name']}{sv} ({why})")
    if matched:
        print("\n📌 มีการจับคู่ใหม่ → อัปเดต secret ของเว็บให้ชื่อเล่นขึ้น:")
        print("   cd site/scripts && python3 export_static.py && pbcopy < ../../private/air_static.json")
        print("   แล้ววางที่ GitHub → Settings → Secrets and variables → Actions → AIR_STATIC_JSON → Update")
    print("\nเปิดไฟล์ใน Excel แล้วสูตรจะคำนวณใหม่อัตโนมัติ")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
