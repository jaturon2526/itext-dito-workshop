#!/usr/bin/env python3
"""
dito-tool.py — CLI helper สำหรับ unpack, pack และตรวจสอบคุณภาพไฟล์ .dito
ใช้ประกอบบทเรียน iText DITO (ไม่ต้องติดตั้ง dependency ภายนอก ใช้ Python 3 standard library)

Usage:
  python3 lesson/scripts/dito-tool.py inspect <file.dito>
  python3 lesson/scripts/dito-tool.py unpack  <file.dito> <output_dir>
  python3 lesson/scripts/dito-tool.py pack    <source_dir> <output.dito>
"""

import argparse
import json
import pathlib
import re
import sys
import zipfile

MAX_IMAGE_WARN_BYTES = 200 * 1024  # 200 KB


def check_template_html(name: str, html: str, available_paths: set[str]) -> list[str]:
    warnings: list[str] = []

    # 1. Check relative resource references (case-sensitive for Linux Docker!)
    refs = set(re.findall(r'url\(["\']?(resources/[^)"\']+)["\']?\)', html))
    refs.update(re.findall(r'src=["\'](resources/[^"\']+)["\']', html))
    lower_map = {p.lower(): p for p in available_paths}

    for ref in sorted(refs):
        if ref not in available_paths:
            if ref.lower() in lower_map:
                warnings.append(
                    f"[{name}] Case mismatch: อ้างอิง '{ref}' แต่ไฟล์จริงชื่อ '{lower_map[ref.lower()]}' "
                    "(จะโหลดไม่ได้บน Linux Docker!)"
                )
            else:
                warnings.append(f"[{name}] Missing resource: ไม่พบไฟล์ '{ref}' ในแพ็กเกจ")

    # 2. Check common pdfHTML / Editor gotchas
    if "<!--" in html:
        warnings.append(f"[{name}] พบ HTML comment (<!-- ... -->) — iText DITO Editor 2.0.5 มีบั๊ก JsoupNode ที่อาจทำให้ import ไม่ผ่าน (ควรลบ comment ออก)")
    m_page = re.search(r'<style[^>]*page-properties[^>]*>(.*?)</style>', html, re.S)
    if m_page and re.search(r'\b\d+(\.\d+)?mm\b', m_page.group(1)):
        warnings.append(f"[{name}] พบหน่วย 'mm' ใน @page — Editor 2.0.5 มีบั๊กแปลงหน่วย mm ใหญ่เกิน 100x ทำให้หน้า canvas ขาว (ควรใช้หน่วย 'pt' แทน เช่น 1mm ≈ 2.835pt)")
    if re.search(r'<footer\b[^>]*>.*?</footer>(?!\s*</body>)', html, re.S):
        warnings.append(f"[{name}] <footer data-dito-element=\"page-footer\"> ควรอยู่ท้ายสุดก่อน </body> (ไม่งั้น Editor 2.0.5 จะย้ายตำแหน่งและแจ้งให้เซฟใหม่)")
    for m_th in re.finditer(r'<thead\b[^>]*>.*?</thead>', html, re.S):
        if re.search(r'<td\b', m_th.group(0)):
            warnings.append(f"[{name}] พบ <td> ภายใน <thead> — Editor 2.0.5 จะแปลงเป็น <th scope=\"col\" style=\"font-weight:inherit\"> อัตโนมัติ (ควรใช้ <th> และเขียน CSS selector ครอบคลุม th ด้วย)")
            break
    if "<link" in html and "class=" in html and "stylesheet" in html:
        warnings.append(f"[{name}] พบแท็ก <link ...> ปนอยู่ใน attribute (iText DITO ไม่รองรับ external stylesheet แบบนี้)")
    if re.search(r"display\s*:\s*flex", html, re.I):
        warnings.append(f"[{name}] พบ 'display: flex' — pdfHTML ใน DITO 2.x รองรับ table/block layout เสถียรกว่า Flexbox")

    return warnings


def cmd_inspect(dito_path: pathlib.Path) -> int:
    if not dito_path.is_file():
        print(f"ERROR: File not found: {dito_path}", file=sys.stderr)
        return 1

    size_kb = dito_path.stat().st_size / 1024
    print(f"=== Inspecting: {dito_path} ({size_kb:.1f} KB) ===")

    with zipfile.ZipFile(dito_path, "r") as z:
        names = set(z.namelist())
        if "meta.json" in names:
            meta = json.loads(z.read("meta.json").decode("utf-8"))
            print(f"Metadata : version={meta.get('version')}, editorVersion={meta.get('editorVersion')}, fingerprint={meta.get('fingerprint')}")
        else:
            print("WARNING  : ไม่พบ meta.json ในแพ็กเกจ")

        templates = sorted(n for n in names if n.startswith("templates/") and not n.endswith("/"))
        datas = sorted(n for n in names if n.startswith("data/") and not n.endswith("/"))
        resources = sorted(n for n in names if n.startswith("resources/") and not n.endswith("/"))

        print(f"\nTemplates ({len(templates)}):")
        for t in templates:
            info = z.getinfo(t)
            print(f"  - {t.removeprefix('templates/')} ({info.file_size} bytes)")

        print(f"\nData Collections ({len(datas)}):")
        for d in datas:
            info = z.getinfo(d)
            print(f"  - {d} ({info.file_size} bytes)")

        print(f"\nResources ({len(resources)}):")
        warnings: list[str] = []
        for r in resources:
            info = z.getinfo(r)
            print(f"  - {r} ({info.file_size / 1024:.1f} KB)")
            if r.lower().endswith((".png", ".jpg", ".jpeg", ".gif")) and info.file_size > MAX_IMAGE_WARN_BYTES:
                warnings.append(
                    f"[resource] รูปภาพ '{r}' มีขนาด {info.file_size / 1024:.1f} KB (> 200 KB) ควรย่อขนาดก่อนฝังเพื่อลดขนาด PDF"
                )

        for t in templates:
            html = z.read(t).decode("utf-8", errors="replace")
            warnings.extend(check_template_html(t, html, names))

        if warnings:
            print(f"\nWarnings ({len(warnings)}):")
            for w in warnings:
                print(f"  ! {w}")
        else:
            print("\nLint Check: OK (ไม่พบปัญหา path, รูปภาพใหญ่เกิน, หรือ CSS gotcha)")

    return 0


def cmd_unpack(dito_path: pathlib.Path, out_dir: pathlib.Path) -> int:
    if not dito_path.is_file():
        print(f"ERROR: File not found: {dito_path}", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(dito_path, "r") as z:
        for member in z.infolist():
            # Prevent Zip Slip traversal
            target = (out_dir / member.filename).resolve()
            if not str(target).startswith(str(out_dir.resolve())):
                print(f"ERROR: Unsafe zip entry skipped: {member.filename}", file=sys.stderr)
                return 1
            if member.is_dir():
                target.mkdir(parents=True, exist_ok=True)
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(z.read(member.filename))

    print(f"Unpacked '{dito_path}' -> '{out_dir}'")
    return 0


def cmd_pack(src_dir: pathlib.Path, out_path: pathlib.Path) -> int:
    if not src_dir.is_dir():
        print(f"ERROR: Source directory not found: {src_dir}", file=sys.stderr)
        return 1

    meta_file = src_dir / "meta.json"
    if not meta_file.is_file():
        print("ERROR: Missing meta.json in source directory", file=sys.stderr)
        return 1

    # Validate meta.json and data/*.json
    json.loads(meta_file.read_text(encoding="utf-8"))
    for jf in sorted((src_dir / "data").glob("*.json")) if (src_dir / "data").is_dir() else []:
        json.loads(jf.read_text(encoding="utf-8"))

    all_files = sorted(
        p for p in src_dir.rglob("*")
        if p.is_file() and p.name != ".DS_Store" and not any(part.startswith(".") for part in p.relative_to(src_dir).parts)
    )
    rel_names = {p.relative_to(src_dir).as_posix() for p in all_files}

    warnings: list[str] = []
    for p in all_files:
        rel = p.relative_to(src_dir).as_posix()
        if rel.startswith("templates/"):
            html = p.read_text(encoding="utf-8")
            warnings.extend(check_template_html(rel, html, rel_names))
        elif rel.startswith("resources/") and rel.lower().endswith((".png", ".jpg", ".jpeg")):
            if p.stat().st_size > MAX_IMAGE_WARN_BYTES:
                warnings.append(f"[resource] รูปภาพ '{rel}' ใหญ่กว่า 200 KB ({p.stat().st_size / 1024:.1f} KB)")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    dirs = sorted({
        parent.as_posix() + "/"
        for p in all_files
        for parent in p.relative_to(src_dir).parents
        if parent.as_posix() != "."
    })
    with zipfile.ZipFile(out_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for d in dirs:
            z.writestr(d, b"")
        for p in all_files:
            rel = p.relative_to(src_dir).as_posix()
            z.write(p, arcname=rel)

    print(f"Packed '{src_dir}' -> '{out_path}' ({len(all_files)} files, {out_path.stat().st_size / 1024:.1f} KB)")
    if warnings:
        print("Warnings:")
        for w in warnings:
            print(f"  ! {w}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="iText DITO .dito package inspect/unpack/pack tool")
    sub = parser.add_subparsers(dest="command", required=True)

    p_inspect = sub.add_parser("inspect", help="ตรวจสอบโครงสร้างและ lint ไฟล์ .dito")
    p_inspect.add_argument("dito_file", type=pathlib.Path)

    p_unpack = sub.add_parser("unpack", help="แตกไฟล์ .dito ออกมาเป็นโฟลเดอร์สำหรับแก้ไข")
    p_unpack.add_argument("dito_file", type=pathlib.Path)
    p_unpack.add_argument("out_dir", type=pathlib.Path)

    p_pack = sub.add_parser("pack", help="แพ็กโฟลเดอร์กลับเป็นไฟล์ .dito พร้อมตรวจสอบความถูกต้อง")
    p_pack.add_argument("src_dir", type=pathlib.Path)
    p_pack.add_argument("out_file", type=pathlib.Path)

    args = parser.parse_args()
    if args.command == "inspect":
        return cmd_inspect(args.dito_file)
    if args.command == "unpack":
        return cmd_unpack(args.dito_file, args.out_dir)
    if args.command == "pack":
        return cmd_pack(args.src_dir, args.out_file)
    return 1


if __name__ == "__main__":
    sys.exit(main())
