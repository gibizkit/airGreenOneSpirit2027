#!/usr/bin/env python3
"""Export ข้อมูลที่ไม่ค่อยเปลี่ยนจาก Excel → private/air_static.json (ใช้เป็น GitHub Secret)

ใช้:  python3 scripts/export_static.py
รันใหม่เมื่อ: มีสมาชิก Air สมัคร thai.fit เพิ่ม (จับคู่ ticket ใน Excel แล้ว) หรือรายชื่อนักกีฬาเปลี่ยน
แล้วอัปเดต secret AIR_STATIC_JSON บน GitHub ด้วยเนื้อหาไฟล์นี้

เก็บแค่: ticket → [ชื่อเล่น, ชื่ออังกฤษ] ของทีม Air และรายชื่อนักกีฬา (ชื่อ/ชื่อเล่น/เพศ/ตำแหน่ง)
ไม่มีอีเมล / รหัสพนักงาน / เบอร์โทร — ไฟล์นี้ห้ามขึ้น git (อยู่นอก site/)
"""
import json
import re
from datetime import datetime

import build_data as bd


def main():
    src = bd.excel_source()
    data = {"exported": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "air": {t: list(v) for t, v in sorted(src["nick"].items())},
            "athletes": bd.athletes()}
    text = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    if "@" in text or re.search(r"\d{9,}", text):
        raise SystemExit("เจอข้อมูลที่ดูเหมือนอีเมล/เบอร์โทร — ไม่เขียนไฟล์")
    dest = bd.WORK / "private" / "air_static.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(text, encoding="utf-8")
    n = sum(len(v) for v in data["athletes"].values())
    print(f"เขียน {dest} แล้ว · Air {len(data['air'])} ticket · นักกีฬา {n} รายการ · {len(text.encode()) / 1024:.1f} KB"
          " (GitHub Secret รับได้สูงสุด 48 KB)")


if __name__ == "__main__":
    main()
