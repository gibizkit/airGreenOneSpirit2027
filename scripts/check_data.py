#!/usr/bin/env python3
"""ตรวจ data.json ก่อน push (ใช้แทนการกดอนุมัติ) — ถ้าไม่ผ่านจะจบด้วย exit code 1 และ workflow จะไม่ push

ใช้:  python3 scripts/check_data.py <data.json ใหม่> [data.json รอบก่อน]

ตรวจ:
 1. ไม่มีอีเมล / เบอร์โทร
 2. มีครบ 4 ทีม และมีเวลาอัปเดต
 3. เทียบรอบก่อน: จำนวนคนต่อทีมต้องไม่ลดเกิน 5 คน · ระยะรวมต่อทีมต้องไม่ลดเกิน 10%
    (ระยะลดได้นิดหน่อยเพราะแอดมิน thai.fit ปฏิเสธผลที่รออนุมัติ)
"""
import json
import re
import sys
from pathlib import Path

EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
# เบอร์มือถือ/บ้านไทย 0xxxxxxxx(x) ที่ไม่ได้อยู่กลางรหัส hash (hex) หรือเลขยาวอื่น
PHONE = re.compile(r"(?<![0-9a-fA-F])0\d{1,2}-?\d{3}-?\d{3,4}(?![0-9a-fA-F])")


def fail(msg):
    print(f"❌ {msg}")
    sys.exit(1)


def main(new_path, old_path=None):
    text = Path(new_path).read_text(encoding="utf-8")
    if m := EMAIL.search(text):
        fail(f"เจอข้อความคล้ายอีเมล: …{m.group()[:3]}***")
    if m := PHONE.search(text):
        fail(f"เจอตัวเลขคล้ายเบอร์โทร: {m.group()[:3]}*******")
    new = json.loads(text)
    vr = new.get("virtualRun") or {}
    teams = {t["key"]: t for t in vr.get("teams", [])}
    if set(teams) != {"air", "aqua", "earth", "fire"}:
        fail(f"ทีมไม่ครบ: {sorted(teams)}")
    if not vr.get("updated"):
        fail("ไม่มีเวลาอัปเดต")
    if any(t["members"] <= 0 for t in teams.values()):
        fail("มีทีมที่สมาชิกเป็น 0")

    if old_path and Path(old_path).exists():
        old = {t["key"]: t for t in json.loads(Path(old_path).read_text(encoding="utf-8"))["virtualRun"]["teams"]}
        for k, t in teams.items():
            o = old.get(k)
            if not o:
                continue
            if t["members"] < o["members"] - 5:
                fail(f"{k}: สมาชิกลดจาก {o['members']} เหลือ {t['members']}")
            if o["total"] > 0 and t["total"] < o["total"] * 0.9:
                fail(f"{k}: ระยะรวมลดจาก {o['total']} เหลือ {t['total']} km")
    print("✅ ผ่าน · " + " · ".join(f"{k} {t['members']} คน {t['total']} km" for k, t in teams.items()))


if __name__ == "__main__":
    main(*sys.argv[1:3])
