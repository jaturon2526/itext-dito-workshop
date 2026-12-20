# คู่มือ Parameters ทั้งหมดของ `POST /api/pdf-producer` (iText DITO SDK 2.4.2)

สรุปจาก OpenAPI Spec (`swagger.json`) และคลาส `AbstractPdfProducerRequestDescriptor` / `PdfProducerFileRequestDescriptor` / `PdfPropertiesDescriptor` ใน `dito-sdk-docker.jar` จริง

> **หมายเหตุ:** ลิงก์ `https://kb.itextpdf.com/home/ditokb/latest/manuals/itext-dito-sdk/itext-dito-docker-api` ที่แสดงใน Swagger UI ของ SDK 2.4.2 ถูกฝังมากับตัว JAR เดิมของ vendor และปัจจุบันเป็น 404 แล้ว จึงปล่อย JAR ไว้ตามเดิมโดยไม่ดัดแปลง และใช้เอกสารฉบับนี้เป็นคู่มืออ้างอิงแทนครับ

---

## 1. HTTP Headers

| Header | ค่าที่รองรับ | คำอธิบาย |
|---|---|---|
| `Content-Type` | `application/json` | **จำเป็นต้องระบุ** |
| `Accept` | `application/pdf` | **Stream Mode:** คืน binary PDF กลับมาทันที + header `X-DITO-Producer-Report-ID` และ `X-DITO-Producer-Highest-Severity` |
| `Accept` | `application/json` *(default)* | **File Mode:** บันทึก PDF ลง `work/` แล้วคืน JSON `{ "path": "...", "report": { ... } }` (ใช้ field `path` ได้ในโหมดนี้) |
| `X-DITO-API-Version` | `2.4.2` *(รองรับ `1.1.8`–`2.4.2`)* | แนะนำให้ระบุทุก request เพื่อคุมพฤติกรรม API ให้คงที่ |

---

## 2. Request Body Parameters ทั้งหมด

| Field | Type | Default | บังคับ? | คำอธิบาย |
|---|---|---|---|---|
| `templateProjectPath` | `string` | — | คู่กับ `templateName` | path ของไฟล์ `.dito` เทียบกับโฟลเดอร์ `work/` (เช่น `"lesson-demo.dito"`) |
| `templateName` | `string` | — | คู่กับ `templateProjectPath` | ชื่อ template ข้างในไฟล์ `.dito` (เช่น `"tax-invoice"`, `"promptpay-qr"`) |
| `templateAlias` | `string` | — | แทนคู่ด้านบน | ชื่อ alias ที่ deploy ไว้ผ่าน `POST /api/deployments` (**ห้ามใส่พร้อมกับ `templateProjectPath` + `templateName`**) |
| `data` | `object \| array \| string` | `{}` | Optional | ข้อมูลสำหรับผูกใน template: ถ้าส่งเป็น JSON object/array จะใช้ตรงๆ; **ถ้าส่งเป็น `string`** SDK จะมองเป็น path ไฟล์ `.json` ใน `work/` |
| `path` | `string` | `yyyy-MM-dd-HH.mm.ss.nnnnnnnnn.uuid.pdf` | Optional *(เฉพาะ File Mode)* | path ไฟล์ PDF ปลายทางใน `work/` (ใช้ได้เมื่อ `Accept: application/json`) สร้างโฟลเดอร์ให้อัตโนมัติ และถ้าชื่อซ้ำจะสร้างชื่อใหม่ไม่เขียนทับ |
| `properties.pdfVersion` | `"1.7" \| "2.0"` | `"1.7"` | Optional | เวอร์ชันมาตรฐานของไฟล์ PDF ที่สร้าง |
| `properties.bookmarks.enabled` | `boolean` | ตามค่าใน template | Optional | เปิด (`true`) หรือปิด (`false`) การสร้าง PDF Bookmarks |
| `properties.encryption.ownerPassword` | `string` | — | **บังคับเมื่อใส่ `encryption`** | รหัสผ่านเจ้าของไฟล์ (ใช้ปลดล็อกสิทธิ์ทั้งหมด) |
| `properties.encryption.userPassword` | `string` | `""` *(ไม่ล็อกการเปิดอ่าน)* | Optional | รหัสผ่านเปิดไฟล์ PDF (ถ้าเว้นว่าง = เปิดดูได้ทันที แต่ยังถูกจำกัดสิทธิ์ print/copy/edit) |
| `properties.encryption.printingAllowed` | `boolean` | `true` | Optional | อนุญาตให้สั่งพิมพ์ในโหมด user |
| `properties.encryption.contentCopyingAllowed` | `boolean` | `true` | Optional | อนุญาตให้คัดลอกข้อความ/เนื้อหาในโหมด user |
| `properties.encryption.editingAllowed` | `boolean` | `false` | Optional | อนุญาตให้แก้ไขเอกสารและ annotation ในโหมด user |
| `properties.encryption.screenReaderAccessAllowed` | `boolean` | `true` | Optional | อนุญาตให้โปรแกรมอ่านหน้าจอ (Screen Reader / Accessibility) อ่านข้อความได้ |

---

## 3. JSON ตัวอย่างพร้อมก๊อปปี้ไปวางใน Swagger UI (`http://127.0.0.1:8070/api/docs/`)

### แบบที่ 1: Stream Mode (`Accept: application/pdf`) — ใส่ `properties` ครบทุก field
```json
{
  "templateProjectPath": "lesson-demo.dito",
  "templateName": "promptpay-qr",
  "properties": {
    "pdfVersion": "2.0",
    "bookmarks": {
      "enabled": true
    },
    "encryption": {
      "ownerPassword": "demo-owner-secret",
      "userPassword": "demo-user-1234",
      "printingAllowed": true,
      "contentCopyingAllowed": false,
      "editingAllowed": false,
      "screenReaderAccessAllowed": true
    }
  },
  "data": {
    "merchant": {
      "name": "ร้านดีโต้ เลิร์นนิ่ง ช็อป (All Params)",
      "promptPayDisplay": "081-234-5678 (เบอร์ทดสอบ)"
    },
    "order": {
      "refNo": "PP-ALL-001",
      "description": "ทดสอบ PDF 2.0 + Bookmarks + Encryption ครบทุก field",
      "payerName": "คุณสมชาย ใจดี",
      "issuedAt": "19 ธันวาคม 2569",
      "amount": 590.00
    },
    "promptPay": {
      "transferPayload": "00020101021229370016A0000006770101110113006681234567853037645406590.005802TH6304F829"
    },
    "billPayment": {
      "billerId": "010756600012301",
      "ref1": "4580128891",
      "ref2": "STMT202612",
      "amount": 34000.00,
      "payload": "00020101021230670016A0000006770101120115010756600012301021045801288910310STMT2026125303764540834000.005802TH630489C2"
    }
  }
}
```

### แบบที่ 2: File Output Mode (`Accept: application/json`) — ใช้ `path` บันทึกลง `work/`
```json
{
  "templateProjectPath": "lesson-demo.dito",
  "templateName": "promptpay-qr",
  "path": "generated/promptpay-full-params.pdf",
  "properties": {
    "pdfVersion": "1.7",
    "bookmarks": {
      "enabled": false
    },
    "encryption": {
      "ownerPassword": "demo-owner-secret",
      "userPassword": "",
      "printingAllowed": true,
      "contentCopyingAllowed": true,
      "editingAllowed": false,
      "screenReaderAccessAllowed": true
    }
  },
  "data": {
    "merchant": {
      "name": "ร้านดีโต้ เลิร์นนิ่ง ช็อป (File Mode)",
      "promptPayDisplay": "081-234-5678"
    },
    "order": {
      "refNo": "PP-FILE-001",
      "description": "ทดสอบบันทึกไฟล์ลง work/generated/",
      "payerName": "คุณสมชาย ใจดี",
      "issuedAt": "19 ธันวาคม 2569",
      "amount": 590.00
    },
    "promptPay": {
      "transferPayload": "00020101021229370016A0000006770101110113006681234567853037645406590.005802TH6304F829"
    },
    "billPayment": {
      "billerId": "010756600012301",
      "ref1": "4580128891",
      "ref2": "STMT202612",
      "amount": 34000.00,
      "payload": "00020101021230670016A0000006770101120115010756600012301021045801288910310STMT2026125303764540834000.005802TH630489C2"
    }
  }
}
```
