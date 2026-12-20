#!/usr/bin/env python3
"""
promptpay-qr.py — สร้างและตรวจสอบ EMVCo / Thai PromptPay QR Payload (มาตรฐาน ธปท.)
รองรับทั้ง:
  1. PromptPay Transfer (Tag 29): เบอร์มือถือ (10 หลัก), เลขบัตรประชาชน/ผู้เสียภาษี (13 หลัก), e-Wallet (15 หลัก)
  2. PromptPay Bill Payment (Tag 30): Biller ID (15 หลัก) + Ref 1 + Ref 2 + ยอดเงิน
  3. ตรวจสอบความถูกต้องของ CRC-16/CCITT-FALSE (Tag 63)

Usage:
  python3 lesson/scripts/promptpay-qr.py transfer --target 0812345678 --amount 350.00
  python3 lesson/scripts/promptpay-qr.py bill --biller-id 010756600012301 --ref1 4580128891 --ref2 STMT202612 --amount 34000.00
  python3 lesson/scripts/promptpay-qr.py verify <payload>
"""

import argparse
import re
import sys


def tlv(tag: str, value: str) -> str:
    return f"{tag}{len(value):02d}{value}"


def crc16_ccitt_false(data: str) -> str:
    crc = 0xFFFF
    for byte in data.encode("ascii"):
        crc ^= byte << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def build_promptpay_transfer(target: str, amount: float | None = None) -> str:
    digits = re.sub(r"\D", "", target)
    if len(digits) == 10 and digits.startswith("0"):
        sub_tag = "01"
        formatted_target = "0066" + digits[1:]
    elif len(digits) == 13:
        sub_tag = "02"
        formatted_target = digits
    elif len(digits) == 15:
        sub_tag = "03"
        formatted_target = digits
    else:
        raise ValueError("Target must be 10-digit Thai mobile (0xxxxxxxxx), 13-digit National/Tax ID, or 15-digit e-Wallet ID")

    merchant_info = tlv("00", "A000000677010111") + tlv(sub_tag, formatted_target)
    parts = [
        tlv("00", "01"),                             # Payload Format Indicator
        tlv("01", "12" if amount is not None else "11"),  # 12=Dynamic (fixed amount), 11=Static
        tlv("29", merchant_info),                    # PromptPay Credit Transfer
        tlv("53", "764"),                            # Currency: THB (ISO 4217)
    ]
    if amount is not None:
        if amount < 0:
            raise ValueError("Amount must be non-negative")
        parts.append(tlv("54", f"{amount:.2f}"))
    parts.append(tlv("58", "TH"))                    # Country Code

    raw = "".join(parts) + "6304"
    return raw + crc16_ccitt_false(raw)


def build_promptpay_bill(biller_id: str, ref1: str, ref2: str | None = None, amount: float | None = None) -> str:
    digits = re.sub(r"\D", "", biller_id)
    if len(digits) != 15:
        raise ValueError("Biller ID must be 15 digits (13-digit Tax ID + 2-digit Suffix)")

    merchant_parts = [
        tlv("00", "A000000677010112"),  # Domestic Merchant (Bill Payment)
        tlv("01", digits),
        tlv("02", ref1),
    ]
    if ref2:
        merchant_parts.append(tlv("03", ref2))

    parts = [
        tlv("00", "01"),
        tlv("01", "12" if amount is not None else "11"),
        tlv("30", "".join(merchant_parts)),
        tlv("53", "764"),
    ]
    if amount is not None:
        if amount < 0:
            raise ValueError("Amount must be non-negative")
        parts.append(tlv("54", f"{amount:.2f}"))
    parts.append(tlv("58", "TH"))

    raw = "".join(parts) + "6304"
    return raw + crc16_ccitt_false(raw)


def verify_crc(payload: str) -> bool:
    if len(payload) < 8 or payload[-8:-4] != "6304":
        return False
    expected = crc16_ccitt_false(payload[:-4])
    return payload[-4:].upper() == expected


def main() -> int:
    parser = argparse.ArgumentParser(description="Thai PromptPay EMVCo QR Payload Generator & Verifier")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_tr = sub.add_parser("transfer", help="สร้าง PromptPay Transfer QR (Tag 29: มือถือ/บัตรประชาชน/e-Wallet)")
    p_tr.add_argument("--target", required=True, help="เบอร์มือถือ 10 หลัก, เลข 13 หลัก หรือ e-Wallet 15 หลัก")
    p_tr.add_argument("--amount", type=float, default=None, help="ยอดเงิน (บาท) หากไม่ระบุจะเป็น Static QR")

    p_bill = sub.add_parser("bill", help="สร้าง PromptPay Bill Payment QR (Tag 30: Biller ID + Ref1 + Ref2)")
    p_bill.add_argument("--biller-id", required=True, help="Biller ID 15 หลัก (Tax ID 13 หลัก + Suffix 2 หลัก)")
    p_bill.add_argument("--ref1", required=True, help="Reference 1 (เช่น เลขที่บัญชี/รหัสลูกค้า)")
    p_bill.add_argument("--ref2", default=None, help="Reference 2 (เช่น เลขที่ใบแจ้งหนี้)")
    p_bill.add_argument("--amount", type=float, default=None, help="ยอดเงิน (บาท)")

    p_ver = sub.add_parser("verify", help="ตรวจ CRC-16 ของ PromptPay QR payload")
    p_ver.add_argument("payload")

    args = parser.parse_args()
    if args.cmd == "transfer":
        print(build_promptpay_transfer(args.target, args.amount))
        return 0
    if args.cmd == "bill":
        print(build_promptpay_bill(args.biller_id, args.ref1, args.ref2, args.amount))
        return 0
    if args.cmd == "verify":
        ok = verify_crc(args.payload)
        print("VALID CRC-16" if ok else "INVALID CRC-16")
        return 0 if ok else 1
    return 1


if __name__ == "__main__":
    sys.exit(main())
