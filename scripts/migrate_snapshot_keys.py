#!/usr/bin/env python3
"""(ใช้ครั้งเดียว) แปลง key ของ snapshot จาก "ชื่อบน ThaiFit" → "เลข ticket"

ใช้:  python3 scripts/migrate_snapshot_keys.py <โฟลเดอร์ snapshots>
จับคู่ชื่อ→ticket จาก Excel (ชีตทีม Air + ชีต ThaiFit) และ private/thaifit.json (ชื่อปัจจุบัน)
key ที่เป็นตัวเลขอยู่แล้วจะข้าม · ถ้ามีชื่อที่จับคู่ไม่ได้ จะไม่เขียนไฟล์
"""
import json
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[2]


def name_to_ticket():
    m = {}
    wb = openpyxl.load_workbook(ROOT / "Air_VirtualRun_ThaiFit.xlsx", data_only=True)
    for r in wb["Air"].iter_rows(min_row=2, values_only=True):
        if r[0] is not None and r[1] and r[2]:
            m[str(r[2]).strip()] = str(r[1]).strip()
    for r in wb["ThaiFit"].iter_rows(min_row=2, values_only=True):
        if r[14] and r[15]:
            m.setdefault(str(r[15]).strip(), str(r[14]).strip())
    tf = ROOT / "private" / "thaifit.json"
    if tf.exists():
        for p in json.loads(tf.read_text(encoding="utf-8"))["people"]:
            if p["team"] == "Air":
                m.setdefault(p["name"], p["ticket"])
    return m


def convert(d, m, missing):
    out = {}
    for k, v in d.items():
        t = k if k.isdigit() else m.get(k.strip())
        if not t:
            missing.add(k)
            continue
        out[t] = v
    return out


def main(snap_dir):
    m, missing = name_to_ticket(), set()
    km_f, runs_f = snap_dir / "air_km.json", snap_dir / "air_runs.json"
    km = json.loads(km_f.read_text(encoding="utf-8"))
    for s in km["snapshots"]:
        s["km"] = convert(s["km"], m, missing)
    runs = json.loads(runs_f.read_text(encoding="utf-8")) if runs_f.exists() else None
    if runs:
        runs["runs"] = convert(runs["runs"], m, missing)
    if missing:
        sys.exit(f"จับคู่ ticket ไม่ได้ {len(missing)} ชื่อ — ไม่เขียนไฟล์")
    km_f.write_text(json.dumps(km, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    if runs:
        runs_f.write_text(json.dumps(runs, ensure_ascii=False, indent=0), encoding="utf-8")
    print(f"แปลงแล้ว · {len(km['snapshots'])} snapshot · {len(m)} ชื่อในตารางจับคู่")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
