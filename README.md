# AIR · Green Cyclone 🌪️

เว็บทีมสีเขียว งาน One Spirit Games (16 ม.ค. 2570)
- Virtual Run: สถิติสมาชิก + ระยะรออนุมัติ เทียบทุกสี
- ตารางวันแข่ง: กดการ์ดเพื่อดูรายชื่อนักกีฬา
- QR / ปุ่มเข้ากลุ่ม (Linktree)

## อัปเดตข้อมูล

1. แก้ไฟล์ `Air_VirtualRun_ThaiFit.xlsx` และ `รายชื่อนักกีฬา.xlsx` (อยู่โฟลเดอร์แม่ของ `site/`)
2. รัน

```bash
python3 scripts/build_data.py
```

3. commit + push `data.json`

สคริปต์ต้องใช้ `openpyxl` (`pip3 install openpyxl`) และจะ **ไม่** ใส่อีเมล/รหัสพนักงานลง `data.json`

## ดูในเครื่อง

```bash
python3 -m http.server 8765
```

แล้วเปิด http://localhost:8765

## ขึ้น GitHub Pages

Settings → Pages → Deploy from branch → `main` / root

## แก้ค่าอื่นๆ

ลิงก์เข้ากลุ่ม วันแข่ง ตารางเวลา และกติกา อยู่ด้านบนของ `app.js`
