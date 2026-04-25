# SPEC - Presentation Live MVP

## เป้าหมาย
สร้างระบบเว็บสำหรับงานบรรยาย/อบรม ที่ให้วิทยากรควบคุมสไลด์ และผู้เข้าร่วมส่ง reaction/comment ผ่านมือถือแบบเรียลไทม์

## บทบาทผู้ใช้
1. Admin
   - login เข้าระบบ
   - สร้าง session ใหม่
   - อัปโหลด PDF
   - ดูลิงก์ Presenter / Audience / Live / Moderator

2. Presenter
   - เปิดสไลด์ PDF
   - เลื่อนหน้าไปหน้าก่อน/ถัดไป หรือ jump ไปหน้าที่ต้องการ
   - การเปลี่ยนหน้า broadcast ไปยังทุก client ทันที

3. Audience
   - เข้าเว็บจาก QR Code
   - เห็นสไลด์หน้าปัจจุบันเหมือนวิทยากร
   - ส่ง reaction และ comment ได้

4. Screen Viewer
   - จอหลักสำหรับฉาย
   - เห็นสไลด์ปัจจุบัน
   - แสดง reaction ลอยขึ้นจอแบบสด
   - แสดง comment ล่าสุดที่ถูกอนุญาตให้มองเห็น

5. Moderator
   - ดูรายการคอมเมนต์
   - ซ่อน/แสดง comment บางรายการได้

## Functional Requirements
- FR-01: admin login ด้วย password จาก environment
- FR-02: สร้าง session พร้อมอัปโหลด PDF
- FR-03: อ่านจำนวนหน้า PDF อัตโนมัติ
- FR-04: presenter เปลี่ยนหน้า slide ได้
- FR-05: ผู้เข้าร่วมเห็นหน้าปัจจุบันอัตโนมัติผ่าน WebSocket
- FR-06: ผู้เข้าร่วมส่ง reaction ได้
- FR-07: live screen แสดง animation reaction แบบทันที
- FR-08: ผู้เข้าร่วมส่ง comment ได้
- FR-09: live screen แสดง comment สด
- FR-10: moderator ซ่อน/แสดง comment ได้
- FR-11: สร้าง QR code สำหรับลิงก์ audience / presenter / live / moderator

## Non-Functional Requirements
- NFR-01: ใช้งานได้บนมือถือและคอม
- NFR-02: รองรับ session ขนาดเล็กถึงกลางสำหรับ MVP
- NFR-03: ใช้ PDF.js render หน้า PDF ฝั่ง browser เพื่อลดภาระ server
- NFR-04: รองรับ SQLite และ MySQL

## สถาปัตยกรรม
- Frontend: Bootstrap + JavaScript + PDF.js
- Backend: Flask + Flask-SocketIO
- Database: SQLAlchemy (SQLite/MySQL)
- Realtime: Socket.IO
- File storage: local uploads folder

## Data Model
- SessionRoom
- Participant
- Reaction
- Comment

## ขอบเขต MVP
รวม:
- PDF upload
- slide sync realtime
- reaction/comment realtime
- QR code
- moderator toggle

ไม่รวม:
- ระบบ user role เต็มรูปแบบ
- analytics เชิงลึก
- PPTX native upload
- anti-spam ขั้นสูง
- clustered deployment
