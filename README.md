# AIR · Green Cyclone 🌪️

เว็บทีมสีเขียว งาน One Spirit Games (16 ม.ค. 2570)
- Virtual Run: สถิติสมาชิก + ระยะรออนุมัติ เทียบทุกสี
- ตารางวันแข่ง: กดการ์ดเพื่อดูรายชื่อนักกีฬา
- QR / ปุ่มเข้ากลุ่ม (Linktree)

## อัปเดตข้อมูล (อัตโนมัติ)

GitHub Actions (`.github/workflows/update.yml`) รันทุกชั่วโมง 06:00–00:00 น. (เที่ยงคืน) เวลาไทย:

1. `scripts/fetch_thaifit.py` ดึงข้อมูลจาก API ของ thai.fit
2. `scripts/build_data.py --api` สร้าง `data.json` (ใช้ secret `AIR_STATIC_JSON` สำหรับชื่อเล่น/รายชื่อนักกีฬา)
3. `scripts/check_data.py` ตรวจว่าไม่มีอีเมล/เบอร์โทร และตัวเลขไม่ลดผิดปกติ — ไม่ผ่านจะไม่ push
4. บันทึกประวัติลง branch `data-history` แล้ว push `data.json` (ถ้าตัวเลขเปลี่ยน)

สั่งรันเอง: แท็บ Actions → Update virtual run data → **Run workflow**

### อัปเดต secret (เมื่อมีสมาชิก Air ใหม่ หรือรายชื่อนักกีฬาเปลี่ยน)

```bash
cd scripts && python3 export_static.py
```

แล้วคัดลอก `../private/air_static.json` (นอก repo) ไปใส่ secret `AIR_STATIC_JSON`
ที่ Settings → Secrets and variables → Actions

### อัปเดตไฟล์ Excel (รันเองในเครื่อง)

```bash
python3 scripts/update_excel.py
```

ดึง thai.fit แล้วอัปเดต `../Air_VirtualRun_ThaiFit.xlsx` (backup ไว้ที่ `../backups/` ก่อนทุกครั้ง) ต้องปิด Excel ก่อนรัน

### สร้างจาก Excel (แบบเดิม)

```bash
python3 scripts/build_data.py
```

ต้องมี `openpyxl` (`pip3 install openpyxl`) · สคริปต์ **ไม่** ใส่อีเมล/รหัสพนักงานลง `data.json`

## ดูในเครื่อง

```bash
python3 -m http.server 8765
```

แล้วเปิด http://localhost:8765

## ขึ้น GitHub Pages

Settings → Pages → Deploy from branch → `main` / root

## แก้ค่าอื่นๆ

ลิงก์เข้ากลุ่ม วันแข่ง ตารางเวลา กติกา และรายการ "กิจกรรมถัดไป" (`UPCOMING`) อยู่ด้านบนของ `app.js`
