#!/usr/bin/env python3
"""Embed subsetted handwriting fonts into blog SVGs (self-contained, visitor-safe).

SVGs served through <img> cannot load external resources, but data: URIs work.
This script collects every character actually used per (font-family, weight),
subsets the local TTFs to WOFF2 with fontTools, and injects @font-face rules
with base64 data URIs into the SVG's <style>. Re-run after ANY text edit.
Idempotent: the previous embedded block is replaced.

Usage:
    python3 tools/embed-fonts.py assets/blog/covers/foo.svg [more.svg ...]

Requires: fonttools, brotli  (pip3 install --user fonttools brotli)
Fonts:    ~/Library/Fonts/{MaShanZheng-Regular,LXGWWenKai-Regular,LXGWWenKai-Medium}.ttf
"""
import base64
import io
import os
import re
import sys
import xml.etree.ElementTree as ET

from fontTools import subset
from fontTools.ttLib import TTFont

SVG_NS = "http://www.w3.org/2000/svg"
XLINK_NS = "http://www.w3.org/1999/xlink"
ET.register_namespace("", SVG_NS)
ET.register_namespace("xlink", XLINK_NS)

FONT_DIR = os.path.expanduser("~/Library/Fonts")
# normalized family -> {weight bucket: file}
FONT_FILES = {
    "mashanzheng": {400: "MaShanZheng-Regular.ttf", 700: "MaShanZheng-Regular.ttf"},
    "lxgwwenkai": {400: "LXGWWenKai-Regular.ttf", 700: "LXGWWenKai-Medium.ttf"},
}
CANON_FAMILY = {"mashanzheng": "MaShanZheng", "lxgwwenkai": "LXGW WenKai"}
START = "/*EMBED-FONTS-START*/"
END = "/*EMBED-FONTS-END*/"


def norm_family(raw):
    if not raw:
        return None
    first = raw.split(",")[0]
    key = re.sub(r"[^a-z0-9]", "", first.lower())
    return key if key in FONT_FILES else None


def weight_bucket(raw):
    if not raw:
        return 400
    raw = str(raw).strip().lower()
    if raw in ("bold", "bolder"):
        return 700
    try:
        return 700 if int(float(raw)) >= 500 else 400
    except ValueError:
        return 400


def collect_chars(elem, fam=None, wt=400, buckets=None):
    if buckets is None:
        buckets = {}
    fam = norm_family(elem.get("font-family")) or fam
    wt = weight_bucket(elem.get("font-weight")) if elem.get("font-weight") else wt
    tag = elem.tag.split("}")[-1]
    if tag in ("text", "tspan") and elem.text:
        if fam:
            buckets.setdefault((fam, wt), set()).update(elem.text)
    for child in elem:
        collect_chars(child, fam, wt, buckets)
    # tail text belongs to the parent's style context
    if elem.tail and tag in ("text", "tspan") and fam:
        buckets.setdefault((fam, wt), set()).update(elem.tail)
    return buckets


def subset_b64(path, chars):
    font = TTFont(path)
    opts = subset.Options()
    opts.flavor = "woff2"
    opts.desubroutinize = True
    opts.notdef_outline = True
    opts.recalc_bounds = True
    opts.drop_tables += ["FFTM"]
    ss = subset.Subsetter(options=opts)
    ss.populate(text="".join(sorted(chars)))
    ss.subset(font)
    buf = io.BytesIO()
    font.save(buf)
    font.close()
    return base64.b64encode(buf.getvalue()).decode(), len(buf.getvalue())


def build_css(buckets):
    rules = []
    total = 0
    for (fam, wt), chars in sorted(buckets.items()):
        chars = set(chars) | {" "}
        path = os.path.join(FONT_DIR, FONT_FILES[fam][wt])
        b64, nbytes = subset_b64(path, chars)
        total += nbytes
        rules.append(
            "@font-face{font-family:'%s';font-style:normal;font-weight:%d;"
            "src:url(data:font/woff2;base64,%s) format('woff2');}"
            % (CANON_FAMILY[fam], wt, b64)
        )
    return START + "\n" + "\n".join(rules) + "\n" + END, total


def inject(svg_path):
    tree = ET.parse(svg_path)
    root = tree.getroot()
    buckets = collect_chars(root)
    if not buckets:
        print(f"  {svg_path}: no styled text found, skipped")
        return
    css, nbytes = build_css(buckets)
    # find or create <defs>/<style>
    defs = root.find(f"{{{SVG_NS}}}defs")
    if defs is None:
        defs = ET.Element(f"{{{SVG_NS}}}defs")
        root.insert(0, defs)
    style = defs.find(f"{{{SVG_NS}}}style")
    if style is None:
        style = ET.SubElement(defs, f"{{{SVG_NS}}}style")
        style.text = ""
    existing = style.text or ""
    if START in existing and END in existing:
        existing = re.sub(
            re.escape(START) + r".*?" + re.escape(END), "", existing, flags=re.S
        )
    style.text = (existing.strip() + "\n" + css + "\n").strip()
    tree.write(svg_path, encoding="unicode", xml_declaration=False)
    used = {f"{CANON_FAMILY[f]}@{w}": len(c) for (f, w), c in sorted(buckets.items())}
    print(f"  {os.path.basename(svg_path)}: {used} -> {nbytes/1024:.1f} KB woff2 embedded")


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    for p in sys.argv[1:]:
        inject(p)


if __name__ == "__main__":
    main()