# คู่มือบทเรียนและ Workshop: การออกแบบและสร้างเอกสาร PDF ด้วย iText DITO + Docker

หลักสูตรปฏิบัติการ (Hands-on Workshop) สำหรับเรียนรู้การสร้าง PDF Template ภาษาไทยด้วย **iText DITO Editor (2.0.5)** และการสร้าง PDF อัตโนมัติผ่าน REST API ด้วย **iText DITO SDK (2.4.2)** บน Docker (รองรับ Apple Silicon ARM64 และ AMD64) พร้อมแนวทาง DevSecOps สำหรับ Git, Secrets และ CVE

---

## ภาพรวมหลักสูตร (6 โมดูล / ประมาณ 3–4 ชั่วโมง)

| โมดูล | หัวข้อ | เวลาโดยประมาณ | สิ่งที่ผู้เรียนได้ลงมือทำ |
|---|---|---|---|
| **1** | สถาปัตยกรรม iText DITO และรัน Docker Stack | 30 นาที | สตาร์ท Editor + SDK ด้วย `docker compose up -d --build`, เช็ก Healthcheck & Swagger |
| **2** | แกะโครงสร้าง `.dito` (ZIP + HTML5 + ฟอนต์ไทย) | 30 นาที | ใช้ `dito-tool.py` แกะ/ตรวจสอบ `.dito`, เข้าใจ `@page` และ `@font-face` ภาษาไทย |
| **3** | Data Binding, ตารางแบบ Loop และ Checkbox | 35 นาที | ผูก JSON data, ทำ Repeating Table (`items[*]`), และ Checkbox ในใบกำกับภาษี |
| **4** | การคำนวณ, ฟังก์ชันภาษาไทย และเงื่อนไขการแสดงผล | 40 นาที | ใช้ `sum()`, `size()`, `concat()`, `moneyToText(..., 'th-th')`, Conditional Style & Visibility |
| **5** | Barcode, QR Code และ Multi-Template Package | 35 นาที | เพิ่ม QR Code + Code128, สร้าง Template ที่ 2 (`certificate` แนวนอน) ในแพ็กเกจเดียว |
| **6** | เรียกสร้าง PDF ผ่าน SDK REST API และ DevSecOps | 45 นาที | ยิง `/api/pdf-producer`, ทดสอบ PDF Encryption, ทำ Deployment Alias, รีวิว Secret/CVE/CI |

---

## โครงสร้างไฟล์สำหรับบทเรียน (`lesson/`)

```text
lesson/
├── WORKSHOP_GUIDE.md              # คู่มือบทเรียนฉบับนี้
├── scripts/
│   └── dito-tool.py               # เครื่องมือ CLI: inspect / unpack / pack + lint ไฟล์ .dito
├── sample-invoice-src/            # ซอร์สไฟล์ที่แตกไว้แล้วสำหรับศึกษา HTML/CSS/JSON (รวม 7 Template)
│   ├── meta.json
│   ├── templates/
│   │   ├── tax-invoice            # 1) ใบกำกับภาษี / ใบแจ้งหนี้ (A4 แนวตั้ง)
│   │   ├── billing-statement      # 2) Statement 2 หน้า (หน้า 1 ล้นไปหน้า 2 + ท้ายหน้า 2 เป็นใบจ่ายเงิน)
│   │   ├── receipt                # 3) ใบเสร็จรับเงินแบบสลิป POS (80mm Thermal Slip)
│   │   ├── movie-ticket           # 4) ตั๋วหนังพร้อมรอยปรุฉีก (210mm x 85mm Custom Stub)
│   │   ├── monthly-report         # 5) รายงานสรุปยอดขายรายสาขา (A4 แนวนอน หลายหน้า + KPI Alert)
│   │   ├── shipping-label         # 6) ใบปะหน้าพัสดุ E-Commerce (4x6 นิ้ว + COD Banner)
│   │   └── certificate            # 7) ประกาศนียบัตร (A4 แนวนอน)
│   ├── data/
│   │   ├── tax-invoice.json       # ข้อมูลใบกำกับภาษี: PAID + มีส่วนลด
│   │   ├── tax-invoice-unpaid.json# ข้อมูลใบกำกับภาษี: UNPAID + ไม่มีส่วนลด
│   │   ├── billing-statement.json # ข้อมูล Statement 25 รายการ (overflow 2 หน้า + ใบจ่ายเงิน)
│   │   ├── receipt.json           # ข้อมูลใบเสร็จสลิป POS + แต้มสมาชิก
│   │   ├── movie-ticket.json      # ข้อมูลตั๋วหนัง IMAX + สิทธิ์ VIP
│   │   ├── monthly-report.json    # ข้อมูลรายงาน 14 สาขา (สีเขียว/ส้ม/แดง)
│   │   ├── shipping-label.json    # ข้อมูลใบปะหน้าพัสดุพร้อมเก็บเงินปลายทาง (COD)
│   │   └── certificate.json       # ข้อมูลใบประกาศนียบัตร
│   └── resources/
│       ├── fonts/Sarabun-*.ttf    # ฟอนต์ภาษาไทย Sarabun 4 น้ำหนัก
│       └── images/company-logo.png# โลโก้ตัวอย่างขนาดเบา (1.1 KB)
├── dist/
│   └── lesson-demo.dito           # ไฟล์ .dito พร้อมใช้งาน (pack ทั้ง 7 Template รวมในไฟล์เดียว)
└── api/
    ├── requests.http              # ชุด Request สำหรับ VS Code REST Client / IntelliJ
    └── test-api.sh                # สคริปต์ทดสอบสร้าง PDF 8 ใบอัตโนมัติลง lesson/out/
```

### ตารางเปรียบเทียบทั้ง 7 Template ตัวอย่างใน `lesson-demo.dito`

| Template | ขนาดกระดาษ (`@page`) | ฟีเจอร์ iText DITO ที่สอน |
|---|---|---|
| `tax-invoice` | A4 แนวตั้ง | Header/Footer, Repeating Table, `sum`/`size`/`concat`/`moneyToText('th-th')`, Checkbox, Conditional Style (`PAID`/`UNPAID`), Conditional Visibility, QR + Code128 |
| `billing-statement` | A4 แนวตั้ง (2 หน้า Overflow) | ตารางรายการเคลื่อนไหว 25 รายการล้นจากหน้า 1 ไปหน้า 2 พร้อม `thead` ซ้ำหัวตาราง, เลขหน้า `หน้า 1 / 2`, สีเขียวยอดติดลบ (Cashback), และ **ใบจ่ายเงิน (Pay-in Slip)** ท้ายหน้า 2 ที่ห่อ `page-break-inside: avoid` พร้อมรอยปรุฉีก, Checkbox, `moneyToText`, Counter Code128 + PromptPay QR |
| `receipt` | `80mm 185mm` (สลิป POS) | Layout กระดาษความร้อน 80mm, เส้นประ `dashed`, `sum`/`size`/`moneyToText`, กล่องแต้มสมาชิกแบบ Conditional Visibility, QR e-Tax |
| `movie-ticket` | `210mm 85mm` (ตั๋วฉีก) | Custom ticket size, ตาราง 2 ฝั่งพร้อมรอยปรุฉีก (`border-left: 2px dashed`), สีป้าย `IMAX` แบบมีเงื่อนไข, สิทธิ์ VIP แบบมีเงื่อนไข, Code128 + QR หน้าโรง |
| `monthly-report` | A4 แนวนอน | Multi-page Report, `thead` ซ้ำหัวตารางข้ามหน้า, KPI Summary Cards, **Conditional Color 3 ระดับ** (เขียว `>=100%`, ส้ม `80-99%`, แดง `<80%`), สรุปรวมท้ายตาราง |
| `shipping-label` | `100mm 150mm` (4×6 นิ้ว) | ใบปะหน้าพัสดุขนส่ง, รหัส Sorting Hub สีดำ-ขาว, Tracking Code128 ขนาดใหญ่, Packing List (`items[*]`), **Conditional COD Banner** (แสดงเมื่อ `codAmount > 0`) |
| `certificate` | A4 แนวนอน | กรอบเอกสาร, Typography หลายขนาด, ลายเซ็น, QR Code ตรวจสอบวุฒิบัตร |

---

## โมดูล 1: สถาปัตยกรรม iText DITO และรัน Docker Stack

### แนวคิดหลัก
- **iText DITO Editor (`9080`):** เครื่องมือออกแบบ Template แบบ Visual (Drag & Drop) และ Export เป็นไฟล์ `.dito`
- **iText DITO SDK (`8070`):** REST API Server (Dropwizard + iText 7 `pdfHTML`) ที่รับ `.dito` + JSON Data แล้วสร้างไฟล์ PDF ส่งกลับเป็น Binary Stream
- **การทำงานบน Apple Silicon (ARM64):** Official image เดิมรองรับเฉพาะ `amd64` เราจึงสร้าง Dockerfile ครอบด้วย `bellsoft/liberica-openjre-alpine:17.0.19` เพื่อให้รันแบบ Native ARM64 ได้เร็วและประหยัด RAM

### Lab 1: สตาร์ท Stack และตรวจสุขภาพระบบ
```bash
cd /Users/jaturonp/docker/itext-dito
docker compose up -d --build
docker compose ps

# ตรวจสอบ Healthcheck ของทั้ง 2 Service
curl -s http://127.0.0.1:9081/healthcheck && echo
curl -s http://127.0.0.1:8071/healthcheck && echo

# ตรวจสอบสถานะ SDK และ License
curl -s -H "X-DITO-API-Version: 2.4.2" http://127.0.0.1:8070/api/status && echo
```
- เปิดเบราว์เซอร์ไปที่ Editor UI: `http://127.0.0.1:9080`
- เปิดดู Swagger Docs ของ SDK: `http://127.0.0.1:8070/api/docs/`
  > **หมายเหตุสำหรับผู้เรียน:** ลิงก์ `iText Knowledge Base` ด้านบนในหน้า Swagger UI (`https://kb.itextpdf.com/home/ditokb/...`) ถูกฝังมากับ `dito-sdk-docker.jar` เวอร์ชัน 2.4.2 และปัจจุบันย้าย URL (404) แล้ว ให้ใช้คู่มือสรุปภาษาไทยใน `lesson/api/PDF_PRODUCER_PARAMS.md` และตัวอย่างใน `lesson/api/requests.http` แทนครับ

---

## โมดูล 2: แกะโครงสร้างไฟล์ `.dito` (ZIP + HTML5 + ฟอนต์ไทย)

### แนวคิดหลัก
ไฟล์ `.dito` คือ ZIP archive ที่ประกอบด้วย `meta.json`, `templates/*` (HTML5), `data/*.json` และ `resources/*`

### Lab 2: ใช้ `dito-tool.py` ตรวจสอบและเปรียบเทียบไฟล์ `.dito`
```bash
# 1) ตรวจไฟล์ตัวอย่างที่ออกแบบตาม Best Practice
python3 lesson/scripts/dito-tool.py inspect lesson/dist/lesson-demo.dito

# 2) ลองตรวจไฟล์ที่มี Gotcha จริงเพื่อดูคำเตือน (case-sensitive path, display: flex, รูปภาพใหญ่เกิน)
python3 lesson/scripts/dito-tool.py inspect itext-dito-sdk-mac-arm-2.4.2/work/Temped.dito
python3 lesson/scripts/dito-tool.py inspect itext-dito-sdk-mac-arm-2.4.2/work/test-2-2-4-2.dito
```

### จุดเน้นสำหรับผู้สอน
- ชี้ให้ดูวิธีประกาศ `@font-face` ใน `lesson/sample-invoice-src/templates/tax-invoice` ที่ใช้ชื่อ `"Sarabun"` เดียวกันทั้ง 4 น้ำหนัก (`normal`, `bold`, `italic`, `bold italic`)
- อธิบายว่าทำไม path ใน Linux Docker เป็น **case-sensitive** (`resources/fonts/` ≠ `resources/Fonts/`)

---

## โมดูล 3: Data Binding, ตารางแบบ Loop และ Checkbox

### แนวคิดหลัก
- **Scalar Binding:** `<span data-dito-bind="customer.name"></span>`
- **Repeating Table Row:** `<tr data-dito-element="table-row" data-dito-bind="items[*]">` แล้วอ้าง field ย่อยภายในแถวด้วยชื่อตรงๆ (`no`, `description`, `qty`, `unitPrice`, `amount`)
- **Checkbox:** `<div data-dito-element="checkbox" data-dito-bind="payment.isTransfer"><input type="checkbox"><label>...</label></div>`

### Lab 3: แก้ไขข้อมูลและทดลองเพิ่มรายการในตาราง
1. เปิดดู `lesson/sample-invoice-src/data/tax-invoice.json`
2. ลองเพิ่มรายการที่ 4 เข้าไปใน array `items`
3. แพ็กใหม่และคัดลอกไปที่ SDK `work/`:
   ```bash
   python3 lesson/scripts/dito-tool.py pack lesson/sample-invoice-src lesson/dist/lesson-demo.dito
   cp lesson/dist/lesson-demo.dito itext-dito-sdk-mac-arm-2.4.2/work/lesson-demo.dito
   ```
4. รัน `./lesson/api/test-api.sh` แล้วเปิด `lesson/out/tax-invoice-paid.pdf` ดูตารางที่ขยายแถวอัตโนมัติ

---

## โมดูล 4: การคำนวณ, ฟังก์ชันภาษาไทย และเงื่อนไขการแสดงผล

### แนวคิดหลัก
- **Built-in Calculations (`data-dito-calc`):**
  - `concat({{invoice.prefix}}, "-", {{invoice.number}})` — ต่อเลขที่เอกสาร
  - `sum({{items[*].amount}})` — รวมยอดเงินทั้งตารางจาก JSONPath array
  - `size({{items[*]}})` — นับจำนวนรายการใน array
  - `moneyToText({{summary.grandTotal}}, 'th-th')` — แปลงยอดเงินเป็นคำอ่านภาษาไทยอัตโนมัติ (เช่น `หนึ่งหมื่นสองพันแปดร้อยสี่สิบบาทถ้วน`)
- **Reusable Conditional Style:** เปลี่ยนสีสถานะเป็น **สีเขียว** เมื่อ `status == "PAID"` และ **สีแดง** เมื่อเป็นค่าอื่น
- **Conditional Visibility:** แสดงกล่อง `"หมายเหตุส่วนลด"` เฉพาะเมื่อ `{{summary.discount}} > 0`

### Lab 4: เปรียบเทียบผลลัพธ์จาก JSON 2 ชุด
1. รัน `./lesson/api/test-api.sh`
2. เปิดเทียบ `lesson/out/tax-invoice-paid.pdf` กับ `lesson/out/tax-invoice-unpaid.pdf`:
   - ใบ `PAID` แสดงสถานะสีเขียว + แสดงแถบสีเหลือง "หมายเหตุส่วนลด" + ติ๊ก "โอนเงิน"
   - ใบ `UNPAID` แสดงสถานะสีแดง + ซ่อนแถบ "หมายเหตุส่วนลด" อัตโนมัติ + ติ๊ก "เงินสด"
3. **โจทย์ฝึกหัด:** ลองเพิ่มเงื่อนไขใน `tax-invoice` ให้เปลี่ยนยอดสุทธิเป็นสีน้ำเงินเข้มเมื่อ `summary.grandTotal >= 10000`

---

## โมดูล 5: Barcode, QR Code และ Multi-Template Package

### แนวคิดหลัก
- ไฟล์ `.dito` หนึ่งไฟล์สามารถเก็บได้หลาย Template เพื่อแชร์ฟอนต์ (`Sarabun`) และโลโก้ (`company-logo.png`) ร่วมกัน ช่วยลดขนาดและดูแลรักษาง่าย
- ใน `lesson-demo.dito` มีทั้ง:
  - `tax-invoice` (`@page { size: A4; }` แนวตั้ง) พร้อม **QRCode** + **Code128**
  - `certificate` (`@page { size: A4 landscape; }` แนวนอน) พร้อม **QRCode** ยืนยันใบประกาศนียบัตร

### Lab 5: สร้าง Template ที่ 3 ในแพ็กเกจเดียวกัน
1. คัดลอก `lesson/sample-invoice-src/templates/certificate` เป็น `lesson/sample-invoice-src/templates/name-badge`
2. ปรับ `@page { size: A6 landscape; }` และแก้ไขข้อความเป็นป้ายชื่อผู้เข้าอบรมพร้อม QR Code
3. รัน `dito-tool.py pack` และ `dito-tool.py inspect` เพื่อตรวจสอบว่าไม่พบ warning

---

## โมดูล 6: การเรียกใช้งาน SDK REST API และ DevSecOps

### 6.1 เรียกสร้าง PDF ผ่าน REST API
- เปิดไฟล์ `lesson/api/requests.http` ใน VS Code (ติดตั้ง extension **REST Client**) หรือรันสคริปต์:
  ```bash
  ./lesson/api/test-api.sh
  ```
- ทดลองฟีเจอร์ขั้นสูงใน `requests.http`:
  - **ข้อ 6 (PDF Encryption):** ใส่รหัสผ่านเปิดไฟล์ (`userPassword`) และล็อกสิทธิ์การคัดลอก/แก้ไข (`contentCopyingAllowed: false`, `editingAllowed: false`)
  - **ข้อ 7 (Production Reports):** ดู log/warning จาก `GET /api/pdf-producer/reports`
  - **ข้อ 8–10 (Template Deployment Alias):** ลงทะเบียนรับ JWT Token -> deploy `.dito` ขึ้น SDK -> เรียกสร้าง PDF ด้วย `templateAlias` แทนการอ้าง path ไฟล์

### 6.2 DevSecOps & Security Case Study (จากโปรเจ็คจริง!)
ใช้สิ่งที่ปรับปรุงในโปรเจ็คนี้เป็นกรณีศึกษาในห้องเรียน:
1. **Secret Hygiene:** การลบไฟล์ `config/license.json` ใน commit ใหม่ **ไม่ได้ลบออกจาก Git history** — ต้องใช้ `.gitignore`, `.dockerignore`, ล้าง history และตั้ง **Gitleaks** ใน GitHub Actions CI
2. **Docker Hardening:**
   - ใช้ JRE (`liberica-openjre-alpine:17.0.19`) แทน JDK เพื่อลดขนาดและ attack surface
   - รันด้วย Non-root user (`USER dito`) + `exec java` (PID 1) + `HEALTHCHECK`
   - ระวังกับดัก `JAVA_TOOL_OPTIONS` ซ้ำ และ `-Xmx` hardcode (ควรใช้ `-XX:MaxRAMPercentage=75.0` คู่กับ memory limit)
   - ผูกพอร์ตเฉพาะ `127.0.0.1` สำหรับ Local Lab
3. **CVE & Risk Governance:**
   - แสดงผลวิเคราะห์ dependency ใน fat JAR (`commons-text 1.8` CVE-2022-42889, `snakeyaml`, `batik`, `jetty 9.4` EOL)
   - อธิบายความแตกต่างระหว่าง **Local Lab (Compensating Controls)** กับ **Production (Upgrade จาก iText Portal + สแกน Trivy ใน CI)**
