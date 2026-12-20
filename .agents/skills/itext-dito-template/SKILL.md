---
name: itext-dito-template
description: >-
  Design, inspect, pack, debug, and test iText DITO (.dito) PDF templates and
  Thai PromptPay QR codes for iText DITO Editor 2.0.5 and SDK 2.4.2 Docker
  environments. Use this skill whenever creating or modifying .dito templates,
  troubleshooting blank canvas or import errors in DITO Editor, generating
  PromptPay EMVCo QR payloads, or calling the SDK POST /api/pdf-producer API.
---

# iText DITO Template & SDK Workflow

Use this skill to author, validate, package, and end-to-end test `.dito` PDF template packages so they work cleanly in **both** iText DITO Editor 2.0.5 (UI canvas) and iText DITO SDK 2.4.2 (PDF Producer REST API).

## Non-Negotiable Compatibility Rules (Editor 2.0.5 + SDK 2.4.2)

Always enforce these verified rules when authoring or editing HTML inside `templates/<name>`:

1. **No HTML comments (`<!-- ... -->`)**: Editor 2.0.5's `JsoupNode.nextSibling()` throws `IndexOutOfBoundsException` during `.dito` import if any comment node exists.
2. **Use `pt` (never `mm`) in `@page` (`page-properties`)**: Editor 2.0.5 has a 100x unit conversion bug for `mm` (`4mm` -> `1512px`), pushing canvas content off-screen into a blank white page. Convert `mm` to `pt` (`1mm ≈ 2.835pt`) and write `@page` on a single line:
   ```html
   <style data-dito-internal-style="page-properties">@page{ margin-top: 14pt; margin-right: 11pt; margin-bottom: 14pt; margin-left: 11pt; size: 227pt 524pt; }</style>
   ```
3. **Place `page-properties` last among `<style>` tags**: Otherwise SDK 2.4.2 logs a `warn` severity production report entry.
4. **Use `table-head` + `<th>` + bottom `<footer>`**:
   - Place `<footer data-dito-element="page-footer">` at the **very end of `<body>`** (right before `</body>`) — Editor 2.0.5 auto-moves top-placed footers and prompts to re-save.
   - Use `<thead data-dito-element="table-head">` (not `table-header`) and `<th data-dito-element="table-cell" scope="col" style="font-weight:inherit">` (not `<td>`) inside `<thead>`; always include `th` in table CSS selectors (e.g., `.table thead th, .table thead td`) because Editor 2.0.5 auto-converts `<thead>` `<td>` cells to `<th>`.
   - Add `thead { display: table-header-group; }` and `tr { page-break-inside: avoid; }` for multi-page overflow tables.
5. **Layout & Fonts**:
   - Prefer `table` / `block` / `inline-block` CSS (avoid Flexbox/Tailwind).
   - Declare all 4 weights under one `font-family: "Sarabun"` with `font-weight` and `font-style`, and quote the font name on `<body>` (`style="font-family:'Sarabun';font-size:12px"`).
   - Keep `resources/` paths lowercase and exact-case (`resources/fonts/...`, `resources/images/...`) because Linux containers are case-sensitive.
   - Keep embedded images under 200 KB so generated PDFs stay small.
6. **QR Codes & Thai Text / PromptPay**:
   - SDK 2.4.2 `BarcodeQRRenderer` accepts **ISO-8859-1 only** — raw Thai characters trigger `severity: error`.
   - For **Thai PromptPay QR**, generate valid EMVCo ASCII + CRC-16/CCITT-FALSE payloads using [promptpay-qr.py](./scripts/promptpay-qr.py).
   - If raw Thai text must be embedded in a QR code, convert UTF-8 bytes to Latin-1 (`text.encode("utf-8").decode("latin-1")`) before sending to the API, or render a QR PNG/Base64 image externally.

## Standard Workflow

Run the bundled scripts from this skill's `scripts/` directory ([dito-tool.py](./scripts/dito-tool.py), [promptpay-qr.py](./scripts/promptpay-qr.py)):

### 1. Inspect or Unpack an Existing `.dito` Package
```bash
python3 scripts/dito-tool.py inspect <file.dito>
python3 scripts/dito-tool.py unpack <file.dito> <src_dir>
```

### 2. Author / Edit Templates & Data
- Place extensionless HTML5 files under `<src_dir>/templates/<template-name>` (exact name used in API `templateName`).
- Place sample JSON datasets under `<src_dir>/data/<name>.json`.
- For Thai PromptPay QR payloads (Tag 29 Transfer or Tag 30 Bill Payment):
  ```bash
  python3 scripts/promptpay-qr.py transfer --target 0812345678 --amount 590.00
  python3 scripts/promptpay-qr.py bill --biller-id 010756600012301 --ref1 4580128891 --ref2 STMT202612 --amount 34000.00
  ```
- Consult [dito-anatomy-and-gotchas.md](./references/dito-anatomy-and-gotchas.md) for `data-dito-*` bindings, `data-dito-calc` functions (`sum`, `size`, `concat`, `moneyToText(..., 'th-th')`), and conditional style/visibility JSON schemas.

### 3. Pack & Lint
```bash
python3 scripts/dito-tool.py pack <src_dir> <out.dito>
python3 scripts/dito-tool.py inspect <out.dito>
```
Ensure `Lint Check: OK` with zero warnings (no `<!-- -->`, no `mm` in `@page`, no case-mismatch paths, no oversized images).

### 4. Validate End-to-End Against Live Editor & SDK
1. **Editor 2.0.5 Import + Canvas Visibility Check**:
   - Import test must return `HTTP 201 Created`:
     ```bash
     curl -sS -i -X POST http://127.0.0.1:9080/api/workspaces -F "packageFile=@<out.dito>"
     ```
   - **Important:** `HTTP 201` alone does *not* guarantee the template renders visibly on the Editor canvas (e.g., `@page` unit bugs push content off-screen with `width: 0`). Whenever changing `@page`, margins, or top-level layout, verify the rendered canvas DOM/bounding box (`[data-dito-element="subform"]` has `width > 0` and on-screen `x`/`y`, with zero console errors) or visually inspect in the Editor UI.
   - **Round-Trip Normalization Check:** When introducing new HTML structures (e.g., `<thead>`, `<footer>`, new DITO elements), export the `.dito` back out of Editor 2.0.5 and diff it against the packed source to catch silent Editor normalizations early. Pack `.dito` archives with explicit directory entries (`templates/`, `data/`, `resources/.../`) and no trailing newline in `meta.json` (handled automatically by `scripts/dito-tool.py pack`).
2. **SDK 2.4.2 PDF Generation Test** (copy `.dito` into SDK `work/` first):
   - Use `POST http://127.0.0.1:8070/api/pdf-producer` with `X-DITO-API-Version: 2.4.2`.
   - Inspect response headers `X-DITO-Producer-Report-ID` and `X-DITO-Producer-Highest-Severity` (target: no `error`/`warn`; verify details via `GET /api/pdf-producer/reports/{id}`).
   - Visually inspect generated PDF pages to verify page count, overflow behavior, Thai glyph rendering, and barcode/QR clarity.
   - See [pdf-producer-api.md](./references/pdf-producer-api.md) for all supported headers, `properties` (`pdfVersion`, `bookmarks`, `encryption`), Stream vs File output modes, and ready-to-use JSON examples.
