---
description: Persistent project memory and guardrails for the iText DITO (Editor 2.0.5 + SDK 2.4.2) Docker workshop workspace.
---

# Project Memory — iText DITO Workshop Workspace

## Workspace Architecture & Services
- **Root Stack:** `docker-compose.yml` launches both services on shared network `itextnet` using `bellsoft/liberica-openjre-alpine:17.0.19` (native ARM64/AMD64 JRE, non-root `USER dito`, `HEALTHCHECK` on `:8081/healthcheck`).
- **Editor 2.0.5 (`itext-dito-editor-mac-arm-2.0.5/`):**
  - UI: `http://127.0.0.1:9080` | Admin/Healthcheck: `http://127.0.0.1:9081/healthcheck`
  - Workspace import API: `POST /api/workspaces` with multipart field `packageFile=@file.dito`
- **SDK 2.4.2 (`itext-dito-sdk-mac-arm-2.4.2/`):**
  - API: `http://127.0.0.1:8070/api/*` (`X-DITO-API-Version: 2.4.2`)
  - Swagger UI: `http://127.0.0.1:8070/api/docs/` *(Note: the embedded `kb.itextpdf.com` externalDocs link inside `dito-sdk-docker.jar` is a legacy 404 — intentionally keep vendor JAR unmodified and refer to `lesson/api/PDF_PRODUCER_PARAMS.md`.)*
  - Admin/Healthcheck: `http://127.0.0.1:8071/healthcheck`
  - Config mounts are separated: `./config:/opt/dito/config:ro` (contains `config-docker.yml`, `user.config.yml`, local `license.json`), `./work:/var/opt/dito:rw`, `./log:/var/log/dito:rw`.

## Security, Git & CVE Rules
- **NEVER commit** `config/license.json`, `*license*.json`, `*.jar`, `log/`, or `work/`. Both sub-repos have clean histories, `.gitignore`, `.dockerignore`, `.gitattributes` (LF), and GitHub Actions CI (`gitleaks`, `hadolint`, `shellcheck`, `docker compose config`, `trivy`).
- **Secret History Check:** Deleting a secret file in a later commit does not remove it from Git history — always verify with `gitleaks detect --source . --redact -v` before pushing.
- Keep all exposed host ports bound to `127.0.0.1` (Local Lab Only — the pre-built 2021/2022 commercial JARs contain known dependency CVEs such as `commons-text 1.8`, `snakeyaml`, `batik`, `jetty 9.4` EOL).
- **Container & Shell Hygiene:** Never overlap bind mounts (keep config `/opt/dito/config` separate from work `/var/opt/dito`). Use `#!/bin/sh` with `set -eu` (not `#!/bin/ash`) so `shellcheck` passes in CI, and use `JAVA_OPTS` with `-XX:MaxRAMPercentage=75.0` (never pass `$JAVA_TOOL_OPTIONS` on the `java` command line).

## Verified iText DITO 2.0.5 / 2.4.2 Template Rules (Critical!)
1. **No HTML comments (`<!-- ... -->`) in templates:** Editor 2.0.5's `JsoupNode.nextSibling()` throws `IndexOutOfBoundsException` during `.dito` import if HTML comments exist.
2. **Never use `mm` in `@page` (`page-properties`):** Editor 2.0.5 has a **100x unit conversion bug** for `mm` (`4mm` -> `1512px`), pushing canvas content off-screen into a blank white page. Always use **`pt`** (`1mm ≈ 2.835pt`) in single-line format: `@page{ margin-top: 14pt; ...; size: A4; }`.
3. **Style order:** Place `<style data-dito-internal-style="page-properties">` **last** among `<style>` tags in `<head>` to avoid SDK production warnings.
4. **Element names, placement & CSS:**
   - Place `<footer data-dito-element="page-footer">` at the **very end of `<body>`** (right before `</body>`), otherwise Editor 2.0.5 auto-moves it and flags unsaved changes.
   - Use `<thead data-dito-element="table-head">` (not `table-header`) with `<th data-dito-element="table-cell" scope="col" style="font-weight:inherit">` (not `<td>` — Editor 2.0.5 auto-converts `<td>` inside `<thead>` to `<th>`, which breaks `thead td`-only CSS selectors unless `th` is styled too).
   - Use table/block layout (not Flexbox/Tailwind). Quote body font family (`style="font-family:'Sarabun';..."`). Declare all 4 weights under one `font-family: "Sarabun"` with `font-weight`/`font-style`. Paths under `resources/` are **case-sensitive** in Linux Docker (`resources/fonts/`).
5. **QR Code & Thai / PromptPay:**
   - SDK 2.4.2 `BarcodeQRRenderer` validates **ISO-8859-1** only — raw Thai characters fail with `severity: error`.
   - **PromptPay QR (EMVCo Tag 29 / Tag 30)** is pure ASCII + CRC-16/CCITT-FALSE and works natively (`lesson/scripts/promptpay-qr.py`).
   - Workaround for raw Thai text in QR: encode UTF-8 bytes as Latin-1 (`text.encode("utf-8").decode("latin-1")`), or URL-encode / render QR image from backend.
6. **Packaging & Round-Trip Parity:** Include explicit ZIP directory entries (`templates/`, `data/`, `resources/.../`) and omit trailing newline in `meta.json` (handled by `dito-tool.py pack`); verify new template patterns via Editor import -> export diff so Editor does not flag unsaved changes.

## Lesson Assets & Tooling
- Unpacked source (8 templates, 9 JSON datasets): `lesson/sample-invoice-src/`
- Built package: `lesson/dist/lesson-demo.dito` (mirrored to `itext-dito-sdk-mac-arm-2.4.2/work/lesson-demo.dito`)
- CLI tools: `lesson/scripts/dito-tool.py` (`inspect`/`unpack`/`pack`) and `lesson/scripts/promptpay-qr.py`
- API tests: `lesson/api/test-api.sh`, `lesson/api/requests.http`, `lesson/api/PDF_PRODUCER_PARAMS.md`
- Detailed procedural runbook: activate skill `itext-dito-template` (`.agents/skills/itext-dito-template/SKILL.md`).
