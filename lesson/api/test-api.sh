#!/bin/sh
set -eu

# ทดสอบ iText DITO SDK 2.4.2 REST API แบบ End-to-End และสร้างไฟล์ PDF ตัวอย่างลง lesson/out/
# การใช้งาน: ./lesson/api/test-api.sh

SDK_BASE="${SDK_BASE:-http://127.0.0.1:8070/api}"
SDK_ADMIN="${SDK_ADMIN:-http://127.0.0.1:8071}"
API_VERSION="2.4.2"

SCRIPT_DIR="$(CDPATH='' cd -- "$(dirname -- "$0")" && pwd)"
LESSON_DIR="$(dirname -- "${SCRIPT_DIR}")"
DATA_DIR="${LESSON_DIR}/sample-invoice-src/data"
OUT_DIR="${LESSON_DIR}/out"

mkdir -p "${OUT_DIR}"

echo "1) Checking SDK Healthcheck (${SDK_ADMIN}/healthcheck)..."
curl -fsS "${SDK_ADMIN}/healthcheck"
echo ""

echo "2) Checking SDK Status (${SDK_BASE}/status)..."
curl -fsS -H "X-DITO-API-Version: ${API_VERSION}" "${SDK_BASE}/status"
echo ""

produce_pdf() {
    template_name="$1"
    data_file="$2"
    out_pdf="$3"
    hdr_file="${OUT_DIR}/.${template_name}.headers"

    echo "-> Producing '${template_name}' using '${data_file}' -> '${out_pdf}'..."
    payload=$(python3 -c '
import json, sys
tpl, data_path = sys.argv[1], sys.argv[2]
with open(data_path, encoding="utf-8") as f:
    data = json.load(f)
print(json.dumps({
    "templateProjectPath": "lesson-demo.dito",
    "templateName": tpl,
    "data": data,
}, ensure_ascii=False))
' "${template_name}" "${data_file}")

    http_code=$(curl -sS -D "${hdr_file}" -o "${out_pdf}" -w "%{http_code}" \
        -X POST "${SDK_BASE}/pdf-producer" \
        -H "Content-Type: application/json" \
        -H "Accept: application/pdf" \
        -H "X-DITO-API-Version: ${API_VERSION}" \
        --data-raw "${payload}")

    if [ "${http_code}" != "200" ]; then
        echo "ERROR: HTTP ${http_code} while generating ${out_pdf}" >&2
        cat "${out_pdf}" >&2 || true
        rm -f "${hdr_file}"
        exit 1
    fi

    # ตรวจสอบว่าเป็นไฟล์ PDF จริง (%PDF-)
    if ! head -c 5 "${out_pdf}" | grep -q "%PDF-"; then
        echo "ERROR: Output file ${out_pdf} is not a valid PDF" >&2
        rm -f "${hdr_file}"
        exit 1
    fi

    report_id=$(grep -i "^X-DITO-Producer-Report-ID:" "${hdr_file}" | tr -d '\r' | awk '{print $2}' || true)
    severity=$(grep -i "^X-DITO-Producer-Highest-Severity:" "${hdr_file}" | tr -d '\r' | awk '{print $2}' || true)
    size_bytes=$(wc -c < "${out_pdf}" | tr -d ' ')
    echo "   OK (${size_bytes} bytes, severity=${severity:-N/A}, reportId=${report_id:-N/A})"
    rm -f "${hdr_file}"
}

echo "3) Generating sample PDFs (9 documents across 8 templates)..."
produce_pdf "tax-invoice" "${DATA_DIR}/tax-invoice.json" "${OUT_DIR}/tax-invoice-paid.pdf"
produce_pdf "tax-invoice" "${DATA_DIR}/tax-invoice-unpaid.json" "${OUT_DIR}/tax-invoice-unpaid.pdf"
produce_pdf "billing-statement" "${DATA_DIR}/billing-statement.json" "${OUT_DIR}/billing-statement.pdf"
produce_pdf "promptpay-qr" "${DATA_DIR}/promptpay-qr.json" "${OUT_DIR}/promptpay-qr.pdf"
produce_pdf "movie-ticket" "${DATA_DIR}/movie-ticket.json" "${OUT_DIR}/movie-ticket.pdf"
produce_pdf "receipt" "${DATA_DIR}/receipt.json" "${OUT_DIR}/receipt.pdf"
produce_pdf "monthly-report" "${DATA_DIR}/monthly-report.json" "${OUT_DIR}/monthly-report.pdf"
produce_pdf "shipping-label" "${DATA_DIR}/shipping-label.json" "${OUT_DIR}/shipping-label.pdf"
produce_pdf "certificate" "${DATA_DIR}/certificate.json" "${OUT_DIR}/certificate.pdf"

echo ""
echo "All API tests passed! Generated PDFs are in: ${OUT_DIR}"
