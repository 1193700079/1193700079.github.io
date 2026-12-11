"""figkit — hand-drawn cream-paper figure builder for blog article figures.

Same visual family as tools/make-covers.py (covers) and the subway-runner
architecture skill. Usage:

    from figkit import Fig
    f = Fig(title="先蒸馏，后只读", sub="KNOWLEDGE WIKI VS RAG", accent="blue")
    f.panel(40, 120, 530, 480, "amber", label="传统 RAG")
    f.card(60, 170, 490, 72, "amber", num=1, title="...", lines=["..."])
    f.arrow(570, 300, 630, 300, "blue", label="对比")
    f.save("assets/blog/figures/kw-vs-rag.svg")   # auto-embeds font subsets

Canvas default 1200x675. Content area: y >= 120 (title band above), footer y ~ 645.
All coordinates are absolute canvas pixels. Text width estimate: figkit.tw(s, size).
"""
import importlib.util
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
_spec = importlib.util.spec_from_file_location(
    "make_covers", os.path.join(ROOT, "tools", "make-covers.py")
)
_mc = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mc)

PAL, INK, MUTED, BODY, CARD, SEP = _mc.PAL, _mc.INK, _mc.MUTED, _mc.BODY, _mc.CARD, _mc.SEP
esc, tw, spark = _mc.esc, _mc.tw, _mc.spark


def txt(x, y, s, size=15, fill=BODY, bold=False, anchor="middle", fam="LXGW WenKai", ls=0):
    return _mc.txt(x, y, s, size, fill, bold, anchor, fam, ls)


class Fig:
    def __init__(self, w=1200, h=675, title=None, sub=None, accent="blue",
                 footer=None, blobs=True):
        self.w, self.h = w, h
        self.body = []
        a, al, _ = PAL[accent]
        bg = [
            f'<rect width="{w}" height="{h}" fill="#FDFAF2"/>',
            f'<rect width="{w}" height="{h}" fill="url(#dots)"/>',
        ]
        if blobs:
            bg.append(
                f'<g filter="url(#soft)">'
                f'<ellipse cx="{w*0.82:.0f}" cy="{h*0.16:.0f}" rx="{w*0.22:.0f}" ry="{h*0.2:.0f}" fill="{al}" opacity="0.4"/>'
                f'<ellipse cx="{w*0.12:.0f}" cy="{h*0.88:.0f}" rx="{w*0.2:.0f}" ry="{h*0.17:.0f}" fill="#FBE1DA" opacity="0.32"/>'
                f'</g>'
            )
        self.body.extend(bg)
        if title:
            size = 40
            twidth = tw(title, size)
            self.body.append(
                f'<text x="56" y="72" font-family="MaShanZheng" font-size="{size}" fill="{INK}">{esc(title)}</text>'
            )
            self.body.append(
                f'<path d="M58,92 Q{58+twidth*0.45:.0f},106 {58+twidth*0.97:.0f},90" fill="none" '
                f'stroke="#DE6A5C" stroke-width="5.5" stroke-linecap="round" opacity="0.5" filter="url(#rough)"/>'
            )
        if sub:
            self.body.append(txt(58, 116 if title else 60, sub, 14.5, MUTED, anchor="start", ls=2.5))
        self.footer = footer

    # ---------- primitives ----------
    def raw(self, s):
        self.body.append(s)

    def txt(self, x, y, s, size=15, fill=BODY, bold=False, anchor="middle", fam="LXGW WenKai", ls=0):
        self.body.append(txt(x, y, s, size, fill, bold, anchor, fam, ls))

    def note(self, x, y, s, size=13, anchor="middle"):
        self.body.append(txt(x, y, s, size, MUTED, anchor=anchor))

    def spark(self, x, y, s=1.0, fill="#D99A34", op=0.85):
        self.body.append(spark(x, y, s, fill, op))

    def pill(self, x, y, text, accent="blue", size=15, h=34, center=False):
        """Rough-edged pill; x is left edge (or center if center=True). Returns width."""
        a, al, ad = PAL[accent]
        w = tw(text, size) + 36
        if center:
            x -= w / 2
        self.body.append(
            f'<g filter="url(#rough)"><rect x="{x:.0f}" y="{y:.0f}" width="{w:.0f}" height="{h}" rx="{h/2:.0f}" '
            f'fill="{al}" stroke="{a}" stroke-width="1.8"/></g>'
        )
        self.body.append(txt(x + w / 2, y + h / 2 + size * 0.36, text, size, ad))
        return w

    def panel(self, x, y, w, h, accent="blue", label=None, tape=True):
        a, al, _ = PAL[accent]
        self.body.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="16" fill="#FFFDF6" fill-opacity="0.7" '
            f'stroke="{a}" stroke-opacity="0.65" stroke-width="1.8" stroke-dasharray="9 8"/>'
        )
        if label:
            lw = tw(label, 17) + 34
            if tape:
                self.body.append(
                    f'<g transform="rotate(-1.2 {x+24+lw/2} {y-12})">'
                    f'<rect x="{x+24}" y="{y-26}" width="{lw:.0f}" height="30" rx="4" fill="#FFE9A8" opacity="0.9"/></g>'
                )
            self.body.append(txt(x + 24 + lw / 2, y - 5, label, 17, INK, bold=True))

    def card(self, x, y, w, h, accent="blue", title=None, en=None, lines=(),
             num=None, rot=0.0, tsize=16.5, bsize=13, fill=CARD, sw=2.3, rx=12):
        """Shadow + ink card. num -> palette number circle; title bold; en tag right;
        dashed separator; body lines at 21px pitch. Warns on overflow."""
        a, al, _ = PAL[accent]
        pad = 16
        rot = rot or (0.25 if (int(x + y) % 2 == 0) else -0.25)
        g = [f'<g transform="rotate({rot} {x+w/2} {y+h/2})">']
        g.append(f'<rect x="{x+4}" y="{y+6}" width="{w}" height="{h}" rx="{rx}" fill="{al}" opacity="0.45"/>')
        g.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"/>')
        tx = x + pad
        ty = y + 27
        if num is not None:
            g.append(f'<circle cx="{x+pad+13}" cy="{y+24}" r="13.5" fill="{a}"/>')
            g.append(txt(x + pad + 13, y + 29.5, str(num), 15, "#FFFFFF", bold=True))
            tx = x + pad + 36
        if title:
            if tw(title, tsize) > w - (tx - x) - pad - (tw(en, 11) + 12 if en else 0):
                print(f"  [figkit WARN] title overflow: {title!r}")
            g.append(txt(tx, ty, title, tsize, INK, bold=True, anchor="start"))
        if en:
            g.append(txt(x + w - pad, ty - 1, en, 11, MUTED, anchor="end"))
        if lines:
            sep_y = y + 38
            g.append(f'<line x1="{x+pad}" y1="{sep_y}" x2="{x+w-pad}" y2="{sep_y}" stroke="{SEP}" stroke-width="1.4" stroke-dasharray="2 6"/>')
            for i, ln in enumerate(lines):
                if tw(ln, bsize) > w - 2 * pad:
                    print(f"  [figkit WARN] line overflow ({tw(ln,bsize):.0f}px > {w-2*pad}px): {ln!r}")
                g.append(txt(x + pad, sep_y + 21 + i * 21, ln, bsize, BODY, anchor="start"))
        g.append("</g>")
        self.body.append("".join(g))

    @staticmethod
    def _flat(d):
        """True for a single axis-aligned straight segment: zero-area bbox would
        collapse the #rough filter region and erase the stroke."""
        m = re.match(r"^M\s*([\d.]+)[, ]([\d.]+)\s*L\s*([\d.]+)[, ]([\d.]+)$", d.strip())
        if not m:
            return False
        x1, y1, x2, y2 = map(float, m.groups())
        return x1 == x2 or y1 == y2

    def arrow(self, x1, y1, x2, y2, color=INK, label=None, sw=2.6, dash=None,
              rough=False, lsize=12.5, ldy=-8):
        cname = _mc.color_name(color) if color in [v[0] for v in PAL.values()] else "ink"
        d = f"M{x1},{y1} L{x2},{y2}"
        rough = rough and not self._flat(d)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        fl = ' filter="url(#rough)"' if rough else ""
        self.body.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{da}{fl} '
            f'marker-end="url(#ah-{cname})" stroke-linecap="round"/>'
        )
        if label:
            self.body.append(txt((x1 + x2) / 2, (y1 + y2) / 2 + ldy, label, lsize, MUTED))

    def path_arrow(self, d, color=INK, label=None, lx=None, ly=None, sw=2.6,
                   dash=None, rough=False, lsize=12.5):
        rough = rough and not self._flat(d)
        cname = _mc.color_name(color) if color in [v[0] for v in PAL.values()] else "ink"
        da = f' stroke-dasharray="{dash}"' if dash else ""
        fl = ' filter="url(#rough)"' if rough else ""
        self.body.append(
            f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}"{da}{fl} '
            f'marker-end="url(#ah-{cname})" stroke-linecap="round"/>'
        )
        if label and lx is not None:
            self.body.append(txt(lx, ly, label, lsize, MUTED))

    def bar(self, x, y, w, h, frac, accent="blue", label=None, lsize=12.5):
        """Horizontal proportion bar (budget charts etc.)."""
        a, al, _ = PAL[accent]
        self.body.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h/2}" fill="{al}" stroke="{a}" stroke-width="1.6"/>')
        self.body.append(f'<rect x="{x}" y="{y}" width="{w*frac:.0f}" height="{h}" rx="{h/2}" fill="{a}" opacity="0.85"/>')
        if label:
            self.body.append(txt(x + w / 2, y + h + 16, label, lsize, MUTED))

    # ---------- output ----------
    def svg(self):
        markers = "".join(
            f'<marker id="ah-{k}" viewBox="0 0 12 12" refX="9" refY="6" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">'
            f'<path d="M1.4,1.4 L10.6,6 L1.4,10.6" fill="none" stroke="{v[0]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></marker>'
            for k, v in list(PAL.items()) + [("ink", (INK, "", ""))]
        )
        footer = ""
        if self.footer:
            footer = txt(56, self.h - 26, self.footer, 13.5, MUTED, anchor="start")
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}">\n'
            f'<defs>\n'
            f'  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#D9D2C0" opacity="0.55"/></pattern>\n'
            f'  <filter id="rough" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency="0.017" numOctaves="3" seed="11" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2"/></filter>\n'
            f'  <filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="26"/></filter>\n'
            f'  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="linear" slope="0.05"/></feComponentTransfer></filter>\n'
            f'  {markers}\n'
            f'  <path id="spark" d="M0,-11 L3,-3 L11,0 L3,3 L0,11 L-3,3 L-11,0 L-3,-3 Z"/>\n'
            f'</defs>\n'
            + "\n".join(self.body)
            + f'\n{footer}\n<rect width="{self.w}" height="{self.h}" filter="url(#grain)" opacity="0.5"/>\n</svg>\n'
        )

    def save(self, relpath, embed=True):
        path = os.path.join(ROOT, relpath)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(self.svg())
        if embed:
            subprocess.run([sys.executable, os.path.join(ROOT, "tools", "embed-fonts.py"), path], check=True)
        return path