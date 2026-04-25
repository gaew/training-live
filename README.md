# Presentation Live MVP

ระบบเว็บสำหรับพรีเซนต์ PDF โดยให้วิทยากรเลื่อนสไลด์ และผู้เข้าร่วมสแกน QR Code เพื่อส่ง reaction / comment แบบเรียลไทม์

## ความสามารถ MVP
- Admin login แบบง่าย
- สร้าง session ใหม่จากไฟล์ PDF
- หน้าวิทยากรสำหรับเลื่อนสไลด์
- หน้าผู้เข้าร่วมสำหรับดูสไลด์ปัจจุบันและส่ง reaction/comment
- หน้าจอ Live Screen แสดงสไลด์ + reaction ลอย + comment สด
- หน้า moderator สำหรับซ่อน/แสดง comment
- รองรับ SQLite ทันที และเปลี่ยนเป็น MySQL ได้ด้วยการตั้งค่า `DATABASE_URL`

## โครงสร้างระบบ
- `run.py` รันแอป
- `init_db.py` สร้างตารางฐานข้อมูล
- `app/` โค้ดหลักของระบบ
- `uploads/` เก็บไฟล์ PDF
- `.env.example` ตัวอย่างการตั้งค่า

## ติดตั้งบนเครื่องพัฒนา
1. ติดตั้ง Python 3.11+
2. สร้าง virtual env
3. ติดตั้ง dependency
4. คัดลอก `.env.example` เป็น `.env`
5. สร้างฐานข้อมูล
6. รันระบบ

### Windows PowerShell
```powershell
cd C:\path\to\preso_mvp
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python init_db.py
python run.py
```

เปิดใช้งานที่:
- Admin login: `http://127.0.0.1:5000/admin/login`
- รหัสผ่านเริ่มต้นดูจาก `.env` (`ADMIN_PASSWORD`)

## ตั้งค่า MySQL
สร้างฐานข้อมูลก่อน เช่น `preso_mvp`

ตัวอย่าง `.env`
```env
SECRET_KEY=your-secret
ADMIN_PASSWORD=your-admin-password
DATABASE_URL=mysql+pymysql://root:yourpass@127.0.0.1:3306/preso_mvp?charset=utf8mb4
BASE_URL=http://127.0.0.1:5000
MAX_CONTENT_LENGTH_MB=50
```

จากนั้นสั่ง:
```bash
python init_db.py
python run.py
```

## การใช้งาน
1. เข้า `/admin/login`
2. สร้าง session โดยใส่ชื่อหัวข้อและอัปโหลด PDF
3. ระบบจะสร้างลิงก์ 4 แบบ
   - Presenter
   - Audience
   - Live Screen
   - Moderator
4. นำลิงก์ Audience ไปแปลง QR หรือใช้ QR ที่ระบบสร้างให้
5. เปิด Presenter ที่เครื่องวิทยากร และเปิด Live Screen บนจอฉาย

## แนวทางติดตั้งบนเซิร์ฟเวอร์จริง
### แบบง่ายบน Windows Server
- ใช้ Python virtualenv
- ใช้ Waitress/Gevent/Eventlet หรือ reverse proxy ผ่าน Nginx/IIS
- ถ้าจะใช้ IIS อย่างจริงจังกับ Socket.IO ควรทดสอบ WebSocket ให้ครบ

### Production ที่แนะนำ
- Ubuntu / Debian
- Nginx reverse proxy
- Gunicorn + eventlet
- MySQL/MariaDB

ตัวอย่างคำสั่ง Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python init_db.py
python run.py
```

## ข้อจำกัดของ MVP นี้
- รับไฟล์ PDF เท่านั้น
- Admin login ยังเป็นแบบ password เดียว
- Comment moderation เป็นแบบซ่อน/แสดงทีหลัง
- ยังไม่มี rate limit / anti-spam ขั้นสูง
- ยังไม่มีระบบหลาย admin หรือหลายสิทธิ์

## สิ่งที่ควรทำต่อในเวอร์ชันถัดไป
- ระบบผู้ใช้/สิทธิ์ admin จริง
- รองรับ PPTX แล้วแปลงเป็น PDF อัตโนมัติ
- ระบบ poll / Q&A / vote
- anti-spam และ rate limit
- analytics ว่าสไลด์ไหนมี reaction สูง
- export comment/reaction เป็น Excel
