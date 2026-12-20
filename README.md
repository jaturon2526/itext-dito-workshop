# iText DITO Workshop (Editor 2.0.5 + SDK 2.4.2 + Thai PDF Templates)

คลังสื่อประกอบการสอนและ Lab ปฏิบัติการสำหรับเรียนรู้การออกแบบ PDF Template ภาษาไทยด้วย **iText DITO Editor (2.0.5)** และการสร้าง PDF อัตโนมัติผ่าน REST API ด้วย **iText DITO SDK (2.4.2)** บน Docker (รองรับ Apple Silicon ARM64 และ AMD64)

## โครงสร้างโปรเจ็ค

- `docker-compose.yml` — รันทั้ง Editor และ SDK พร้อมกันบน network `itextnet` (ผูกพอร์ตเฉพาะ `127.0.0.1` เพื่อความปลอดภัย)
- `lesson/WORKSHOP_GUIDE.md` — คู่มือ Workshop 6 โมดูล + แบบฝึกหัด
- `lesson/sample-invoice-src/` — ซอร์สตัวอย่าง `.dito` ครบ **8 Templates** + **9 ชุดข้อมูล JSON**:
  1. `tax-invoice` — ใบกำกับภาษี / ใบแจ้งหนี้ (A4 แนวตั้ง, PAID/UNPAID)
  2. `billing-statement` — Statement 2 หน้า Overflow + ใบจ่ายเงินท้ายหน้า 2 (Pay-in Slip)
  3. `promptpay-qr` — ป้ายชำระเงิน Thai QR Payment / PromptPay (EMVCo Tag 29 + Tag 30 พร้อม CRC-16 แท้)
  4. `movie-ticket` — ตั๋วหนัง Custom Size พร้อมรอยปรุฉีก + QR/Barcode
  5. `receipt` — ใบเสร็จรับเงินแบบสลิป POS (80mm Thermal Slip)
  6. `monthly-report` — รายงานสรุปยอดขายรายสาขา (A4 แนวนอน หลายหน้า + KPI Alert 3 ระดับ)
  7. `shipping-label` — ใบปะหน้าพัสดุ E-Commerce (4×6 นิ้ว + Conditional COD Banner)
  8. `certificate` — ประกาศนียบัตร (A4 แนวนอน)
- `lesson/dist/lesson-demo.dito` — ไฟล์ `.dito` แพ็กพร้อมอัปโหลดเข้า Editor และทดสอบยิง API
- `lesson/scripts/dito-tool.py` — เครื่องมือ CLI (`inspect` / `unpack` / `pack`) พร้อมกฎ lint เฉพาะ iText DITO 2.0.5/2.4.2
- `lesson/scripts/promptpay-qr.py` — สคริปต์สร้างและตรวจ CRC-16 ของ Thai PromptPay EMVCo QR
- `lesson/api/` — ชุดทดสอบ SDK API (`requests.http`, `test-api.sh`, `PDF_PRODUCER_PARAMS.md`)
- `GEMINI.md` & `.agents/skills/itext-dito-template/` — Project Memory และ Agent Skill สำหรับทำงานกับ iText DITO

## การติดตั้งและเริ่มต้นใช้งาน (Quick Start)

1. โคลน repo นี้พร้อม sub-repos ของ Editor และ SDK มาวางข้างใน:
   ```bash
   git clone https://github.com/jaturon2526/itext-dito-workshop.git
   cd itext-dito-workshop

   git clone https://github.com/jaturon2526/itext-dito-editor-mac-arm-2.0.5.git
   git clone https://github.com/jaturon2526/itext-dito-sdk-mac-arm-2.4.2.git
   ```
2. วางไฟล์ commercial JAR และ license (ไม่ได้เก็บไว้ใน Git):
   - `itext-dito-editor-mac-arm-2.0.5/editor-server-2.0.5.jar`
   - `itext-dito-sdk-mac-arm-2.4.2/dito-sdk-docker.jar`
   - `itext-dito-sdk-mac-arm-2.4.2/config/license.json` (ดูรูปแบบจาก `config/license.json.example`)
3. คัดลอกไฟล์ `.dito` ตัวอย่างไปไว้ฝั่ง SDK แล้วสตาร์ทระบบ:
   ```bash
   mkdir -p itext-dito-sdk-mac-arm-2.4.2/work
   cp lesson/dist/lesson-demo.dito itext-dito-sdk-mac-arm-2.4.2/work/lesson-demo.dito

   docker compose up -d --build
   docker compose ps
   ```
4. ทดสอบสร้าง PDF ทั้ง 9 ใบอัตโนมัติลง `lesson/out/`:
   ```bash
   ./lesson/api/test-api.sh
   ```

## Endpoints (Local Lab Only)
- **iText DITO Editor UI:** `http://127.0.0.1:9080`
- **iText DITO SDK Swagger UI:** `http://127.0.0.1:8070/api/docs/`
- **Healthchecks:** `http://127.0.0.1:9081/healthcheck` · `http://127.0.0.1:8071/healthcheck`

> **ความปลอดภัย:** พอร์ตทั้งหมดผูกเฉพาะ `127.0.0.1` เพื่อใช้สำหรับ Local Lab / การเรียนการสอนเท่านั้น ห้าม commit `license.json` หรือ `*.jar` ลง Git
