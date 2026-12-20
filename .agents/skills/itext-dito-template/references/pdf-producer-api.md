# iText DITO SDK 2.4.2 — `POST /api/pdf-producer` Reference

## Headers
- `Content-Type: application/json` (required)
- `Accept: application/pdf` (Stream Mode — returns PDF bytes + `X-DITO-Producer-Report-ID` & `X-DITO-Producer-Highest-Severity`) **or** `Accept: application/json` (File Mode — saves PDF under SDK `work/` and returns `{ "path", "report" }`)
- `X-DITO-API-Version: 2.4.2` (recommended; supported `1.1.8`–`2.4.2`)

## Request Body Schema
- **Template selector** (provide **either** `templateProjectPath` + `templateName` **or** `templateAlias`, never all three):
  - `templateProjectPath` (`string`): relative path to `.dito` inside SDK `work/`
  - `templateName` (`string`): extensionless template name inside `templates/`
  - `templateAlias` (`string`): alias registered via `POST /api/deployments`
- `data` (`object | array | string`, default `{}`): inline JSON data, or `string` path to a `.json` file inside `work/`
- `path` (`string`, File Mode only): output PDF path relative to `work/` (creates intermediate dirs, auto-deduplicates collisions)
- `properties` (`object`, optional):
  - `pdfVersion`: `"1.7"` (default) or `"2.0"`
  - `bookmarks.enabled`: `boolean`
  - `encryption`:
    - `ownerPassword` (`string`, required when `encryption` is set)
    - `userPassword` (`string`, optional; empty string = no open password)
    - `printingAllowed` (`boolean`, default `true`)
    - `contentCopyingAllowed` (`boolean`, default `true`)
    - `editingAllowed` (`boolean`, default `false`)
    - `screenReaderAccessAllowed` (`boolean`, default `true`)

## Full-Parameter Example (Stream Mode)
```json
{
  "templateProjectPath": "lesson-demo.dito",
  "templateName": "promptpay-qr",
  "properties": {
    "pdfVersion": "2.0",
    "bookmarks": { "enabled": true },
    "encryption": {
      "ownerPassword": "demo-owner-secret",
      "userPassword": "demo-user-1234",
      "printingAllowed": true,
      "contentCopyingAllowed": false,
      "editingAllowed": false,
      "screenReaderAccessAllowed": true
    }
  },
  "data": { "order": { "amount": 590.00 } }
}
```

## Other Useful SDK Endpoints
- `GET /api/status` — SDK version, health, loaded `userConfiguration`
- `GET /api/license` — loaded license metadata
- `GET /api/pdf-producer/reports` & `GET /api/pdf-producer/reports/{report-id}` — cached production reports
- `POST /api/admin/register` (`{"subject":"..."}`) -> Bearer token for `POST /api/deployments` (`multipart/form-data`: `template_project` + `descriptor` JSON)
- `GET /api/docs/` — built-in Swagger UI (note: embedded `kb.itextpdf.com` link inside 2.4.2 JAR is a legacy 404; leave JAR unmodified)
