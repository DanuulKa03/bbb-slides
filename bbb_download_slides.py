#!/usr/bin/env python3
# BBB simple downloader + optional PDF packer.
# - Starts at 1, increments by 1, stops on first non-200.
# - Supports /svg or /png bases (strip trailing number if present).
# - Optional: --pdf to combine all downloaded slides into presentation.pdf
#
# Dependencies for --pdf:
#   PNG -> Pillow
#   SVG -> cairosvg + Pillow
#
# Usage examples:
#   python bbb_download_simple_pdf.py --base "https://.../svg/22" -o slides --pdf
#   python bbb_download_simple_pdf.py --base "https://.../png" -o slides --ext png --pdf --pdf-name mydeck.pdf

import argparse
import glob
import os
import sys
from urllib.parse import urlparse, urlunparse

import requests


def normalize_base(url: str) -> str:
    u = url.strip().rstrip('/')
    parsed = urlparse(u)
    parts = parsed.path.split('/')
    # allow both .../svg and .../svg/22 (strip trailing number if present)
    if parts and parts[-1].isdigit():
        parts = parts[:-1]
    # ensure ends with svg/png
    if not parts or parts[-1] not in ('svg', 'png', 'images'):
        raise SystemExit("Base URL must end with /svg or /png (можно вставить URL любого слайда; номер отрежется).")
    new_path = '/'.join(parts)
    return urlunparse((parsed.scheme, parsed.netloc, new_path, '', '', ''))


def download_slides(base: str, out_dir: str, ext_hint: str | None, ua: str) -> tuple[int, str]:
    """Download slides starting from 1. Returns (saved_count, ext)."""
    # Infer ext from base if not provided
    ext = ext_hint
    if ext is None:
        ext = 'svg' if base.endswith('/svg') else 'png' if base.endswith('/png') else 'svg'

    os.makedirs(out_dir, exist_ok=True)

    s = requests.Session()
    s.headers.update({"User-Agent": ua})

    i = 1
    saved = 0
    while True:
        url = f"{base}/{i}"
        r = s.get(url, allow_redirects=True)
        if r.status_code == 200 and r.content:
            fname = os.path.join(out_dir, f"slide-{i:03d}.{ext}")
            with open(fname, "wb") as f:
                f.write(r.content)
            print(f"[OK] {i} -> {fname}")
            saved += 1
            i += 1
            continue
        print(f"[STOP] HTTP {r.status_code} at {url}; last saved: {i-1}")
        break
    return saved, ext


def pack_pdf(out_dir: str, ext: str, pdf_name: str) -> str:
    """Combine slides in out_dir into a single PDF at pdf_name. Returns produced path."""
    slides_pattern = os.path.join(out_dir, f"slide-*.{ext}")
    files = sorted(glob.glob(slides_pattern))
    if not files:
        raise SystemExit("Нет скачанных слайдов для упаковки в PDF.")

    pdf_path = f"{out_dir}/{pdf_name}"
    if not pdf_path.lower().endswith(".pdf"):
        pdf_path += ".pdf"

    # Handle PNG directly via Pillow.
    if ext.lower() == "png":
        try:
            from PIL import Image
        except Exception:
            raise SystemExit("Для упаковки PNG в PDF нужен пакет Pillow. Установите: pip install Pillow")
        images = [Image.open(f).convert("RGB") for f in files]
        images[0].save(pdf_path, save_all=True, append_images=images[1:])
        return pdf_path

    # For SVG, convert each to PNG via CairoSVG, then pack via Pillow.
    if ext.lower() == "svg":
        try:
            import cairosvg  # noqa: F401
        except Exception:
            raise SystemExit("Для конвертации SVG нужен cairosvg. Установите: pip install cairosvg")
        try:
            from PIL import Image
        except Exception:
            raise SystemExit("Для упаковки PNG в PDF нужен Pillow. Установите: pip install Pillow")

        tmp_pngs = []
        for svg_path in files:
            png_path = svg_path[:-4] + ".png"
            # Convert SVG -> PNG
            import cairosvg
            cairosvg.svg2png(url=svg_path, write_to=png_path)
            tmp_pngs.append(png_path)

        images = [Image.open(f).convert("RGB") for f in tmp_pngs]
        images[0].save(pdf_path, save_all=True, append_images=images[1:])
        return pdf_path

    raise SystemExit(f"Неподдерживаемый формат для PDF упаковки: {ext}")


def main():
    ap = argparse.ArgumentParser(description="BBB simple downloader + PDF packer (starts at 1).")
    ap.add_argument("--base", required=True, help="Base URL ending with /svg or /png (можно вставить URL конкретного слайда).")
    ap.add_argument("-o", "--out", default="bbb_slides", help="Output directory for slides.")
    ap.add_argument("--ext", choices=["svg", "png"], default=None, help="File extension for saved slides (auto from base если не указано).")
    ap.add_argument("--ua", default="Mozilla/5.0 (compatible; BBB-Simple/1.1)", help="User-Agent header.")
    ap.add_argument("--pdf", action="store_true", help="Собрать presentation.pdf из скачанных слайдов.")
    ap.add_argument("--pdf-name", default="presentation.pdf", help="Имя итогового PDF (по умолчанию presentation.pdf).")
    args = ap.parse_args()

    base = normalize_base(args.base)
    saved, ext = download_slides(base, args.out, args.ext, args.ua)
    print(f"\nSaved slides: {saved}")
    if saved == 0:
        return

    if args.pdf:
        pdf_path = pack_pdf(args.out, ext, args.pdf_name)
        print(f"\nPDF готов: {pdf_path}")


if __name__ == "__main__":
    main()
