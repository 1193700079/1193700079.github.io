#!/usr/bin/env python3
"""Generate hand-drawn cream-paper covers for every blog post (1200x675 SVG).

Style: .claude/skills/blog-handdrawn-figures/SKILL.md (commerce-style family).
Config: tools/covers.json  (title / sub / hook / motif / accent / cap / fig).
After writing SVGs, run: python3 tools/embed-fonts.py assets/blog/covers/*.svg

Usage: python3 tools/make-covers.py [id ...]   (no args = all posts)
"""
import json
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "assets", "blog", "covers")

INK, MUTED, BODY, CARD, SEP = "#2B2B33", "#6D6D78", "#3A3A44", "#FFFDF8", "#C9C2B0"
PAL = {
    "blue": ("#3E7CB1", "#DCEBF7", "#2F5E8A"),
    "amber": ("#D99A34", "#FBEFD2", "#8A6A20"),
    "purple": ("#7C6BCB", "#E9E4FA", "#4A3F7A"),
    "green": ("#3E9E84", "#DCF2E7", "#2A6E5C"),
    "red": ("#DE6A5C", "#FBE1DA", "#8A3F34"),
}
CATPAL = {
    "cypher-benchmark": "red", "LLM 训练": "green", "推理优化": "blue",
    "架构与机制": "purple", "Loop Transformer": "purple", "AI 安全": "red",
    "实时生成": "amber", "多模态生成": "amber", "工程实践": "blue", "论文周报": "purple",
}


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tw(s, size):
    """rough text width"""
    w = 0.0
    for ch in s:
        o = ord(ch)
        if o >= 0x2E80 or ch in "，。、·？！：；…→×∀∃⊢":
            w += 1.0
        elif ch == " ":
            w += 0.3
        elif ch.isdigit():
            w += 0.55
        elif ch.isupper():
            w += 0.62
        elif ch in ".,:;'’“”()（）/+-—–%":
            w += 0.38
        else:
            w += 0.5
    return w * size


def spark(x, y, s=1.0, fill="#D99A34", op=0.85):
    return f'<use href="#spark" transform="translate({x},{y}) scale({s})" fill="{fill}" opacity="{op}"/>'


def card(x, y, w, h, rot=0.0, fill=CARD, stroke=INK, sw=2.6, rx=14):
    cx, cy = x + w / 2, y + h / 2
    shadow = f'<rect x="{x+5}" y="{y+7}" width="{w}" height="{h}" rx="{rx}" fill="{stroke}" opacity="0.14"/>'
    return (f'<g transform="rotate({rot} {cx} {cy})">{shadow}'
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/></g>')


def txt(x, y, s, size=16, fill=BODY, bold=False, anchor="middle", fam="LXGW WenKai", ls=0):
    w = ' font-weight="700"' if bold else ""
    l = f' letter-spacing="{ls}"' if ls else ""
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="{fam}" font-size="{size}"{w}{l} fill="{fill}">{esc(s)}</text>'


def arrow(d, color, sw=3.0, marker=True, dash=None, rough=False):
    m = f' marker-end="url(#ah-{color_name(color)})"' if marker else ""
    da = f' stroke-dasharray="{dash}"' if dash else ""
    f = ' filter="url(#rough)"' if rough else ""
    return f'<path d="{d}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round"{m}{da}{f}/>'


def color_name(c):
    for k, (ink, _, _) in PAL.items():
        if c == ink:
            return k
    return "ink"


# ---------------- motif library (local coords ~0..320 x 0..300) ----------------

def m_loop(a, al, label):
    return f'''
{arrow("M 288,62 A 158,158 0 1 0 318,177", a, 3.4, rough=True)}
<g transform="rotate(-0.8 168 163)">
  <rect x="71" y="104" width="204" height="132" rx="16" fill="{al}" opacity="0.45"/>
  <rect x="66" y="97" width="204" height="132" rx="16" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  {txt(168, 147, label, 27, INK, True)}
  <line x1="96" y1="165" x2="240" y2="165" stroke="{SEP}" stroke-width="1.6" stroke-dasharray="2 6"/>
  {txt(168, 199, "注意力 + FFN", 16.5)}
  <g transform="rotate(6 249 92)" filter="url(#rough)">
    <rect x="220" y="77" width="58" height="30" rx="15" fill="#FBEFD2" stroke="#D99A34" stroke-width="1.8"/>
  </g>
  {txt(249, 98, "×N", 17, "#8A6A20", True)}
</g>
{spark(332, 21, 0.9)}{spark(6, 311, 0.7, "#7C6BCB", 0.8)}'''


def m_chip(a, al, label):
    pins = ""
    for i in range(4):
        px = 105 + i * 37
        pins += f'<line x1="{px}" y1="57" x2="{px}" y2="75" stroke="{INK}" stroke-width="2.4"/>'
        pins += f'<line x1="{px}" y1="225" x2="{px}" y2="243" stroke="{INK}" stroke-width="2.4"/>'
        py = 95 + i * 37
        pins += f'<line x1="67" y1="{py}" x2="85" y2="{py}" stroke="{INK}" stroke-width="2.4"/>'
        pins += f'<line x1="235" y1="{py}" x2="253" y2="{py}" stroke="{INK}" stroke-width="2.4"/>'
    return f'''
<g transform="rotate(-0.6 160 150)">
  <rect x="90" y="80" width="150" height="150" rx="18" fill="{al}" opacity="0.45" transform="translate(5,7)"/>
  <rect x="85" y="75" width="150" height="150" rx="18" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <rect x="110" y="100" width="100" height="100" rx="10" fill="{al}" stroke="{a}" stroke-width="2"/>
  {txt(160, 158, label, 25, INK, True)}
</g>
{pins}{spark(272, 58, 0.9)}{spark(42, 244, 0.7, a, 0.8)}'''


def m_stairs(a, al, label):
    steps = ""
    for i, (x, y, h) in enumerate([(40, 220, 42), (102, 170, 92), (164, 120, 142), (226, 70, 192)]):
        steps += f'<g transform="rotate({[-0.4,0.3,-0.3,0.4][i]} {x+30} {y+h/2})"><rect x="{x}" y="{y}" width="60" height="{h}" rx="8" fill="{al if i==3 else CARD}" stroke="{INK}" stroke-width="2.2"/></g>'
    return f'''{steps}
{arrow("M52,208 L112,158 L172,108 L232,58", a, 3.0)}
<line x1="256" y1="70" x2="256" y2="26" stroke="{INK}" stroke-width="2.4"/>
<path d="M256,26 L292,36 L256,48 Z" fill="{a}" stroke="{INK}" stroke-width="1.6"/>
{spark(52, 60, 0.8)}'''


def m_doc(a, al, label):
    lines = "".join(f'<line x1="100" y1="{y}" x2="{210 if i%2==0 else 185}" y2="{y}" stroke="{SEP}" stroke-width="2" stroke-dasharray="2 6"/>' for i, y in enumerate([112, 134, 156, 178]))
    return f'''
<g transform="rotate(0.6 155 150)">
  <rect x="85" y="55" width="150" height="200" rx="10" fill="{al}" opacity="0.4" transform="translate(5,7)"/>
  <rect x="80" y="50" width="150" height="200" rx="10" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <path d="M190,50 L230,90 L190,90 Z" fill="{al}" stroke="{INK}" stroke-width="1.8"/>
  {lines}
</g>
<circle cx="228" cy="222" r="34" fill="{al}" fill-opacity="0.35" stroke="{a}" stroke-width="3"/>
<line x1="253" y1="247" x2="278" y2="272" stroke="{a}" stroke-width="4.5" stroke-linecap="round"/>
{spark(58, 42, 0.8)}'''


def m_plug(a, al, label):
    return f'''
<path d="M40,150 Q8,150 8,192 Q8,234 44,234" fill="none" stroke="{INK}" stroke-width="2.4"/>
<rect x="40" y="120" width="92" height="60" rx="12" fill="{al}" stroke="{INK}" stroke-width="2.4"/>
<line x1="132" y1="136" x2="164" y2="136" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/>
<line x1="132" y1="164" x2="164" y2="164" stroke="{INK}" stroke-width="3.4" stroke-linecap="round"/>
<rect x="192" y="108" width="84" height="84" rx="14" fill="{CARD}" stroke="{INK}" stroke-width="2.4"/>
<circle cx="218" cy="136" r="5.5" fill="{INK}"/><circle cx="218" cy="164" r="5.5" fill="{INK}"/>
<path d="M166,150 L176,141 L173,152 L188,146" fill="none" stroke="{a}" stroke-width="2.6" stroke-linecap="round"/>
{spark(262, 74, 0.9)}{spark(60, 66, 0.65, a, 0.8)}'''


def m_branch(a, al, label):
    rows = ""
    for i, (name, n) in enumerate([("编码", "×1"), ("解码", "×4"), ("检测", "×4")]):
        y = 38 + i * 88
        rows += f'''<g transform="rotate({[0.4,-0.3,0.3][i]} 250 {y+27})">
<rect x="200" y="{y}" width="104" height="54" rx="10" fill="{al}" stroke="{a}" stroke-width="2"/>
{txt(252, y+24, n, 18, INK, True)}{txt(252, y+44, name, 12.5, MUTED)}</g>
{arrow(f"M104,150 Q150,{y+27} 196,{y+27}", a, 2.4)}'''
    return f'''
{card(20, 118, 84, 64, -0.5)}
{txt(62, 156, "输入", 17, INK, True)}
{rows}{spark(160, 20, 0.7)}'''


def m_shield(a, al, label):
    return f'''
<g transform="rotate(-0.5 160 155)">
  <path d="M160,40 L250,75 L250,150 Q250,225 160,265 Q70,225 70,150 L70,75 Z" fill="{al}" stroke="{INK}" stroke-width="2.8"/>
  <path d="M120,150 L150,182 L205,115" fill="none" stroke="{a}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/>
</g>
<line x1="272" y1="60" x2="284" y2="48" stroke="{a}" stroke-width="2.4" stroke-linecap="round"/>
<line x1="48" y1="60" x2="36" y2="48" stroke="{a}" stroke-width="2.4" stroke-linecap="round"/>
{spark(288, 120, 0.7)}'''


def m_play(a, al, label):
    return f'''
<g transform="rotate(-0.5 160 145)">
  <rect x="55" y="77" width="220" height="150" rx="16" fill="{al}" opacity="0.45" transform="translate(5,7)"/>
  <rect x="50" y="70" width="220" height="150" rx="16" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <path d="M135,115 L135,175 L192,145 Z" fill="{a}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>
</g>
<g filter="url(#rough)"><rect x="212" y="52" width="66" height="28" rx="14" fill="#FBE1DA" stroke="#DE6A5C" stroke-width="1.8"/></g>
{txt(245, 72, "LIVE", 14.5, "#8A3F34", True)}
<path d="M85,252 Q160,232 235,252" fill="none" stroke="{a}" stroke-width="2.6" opacity="0.75"/>
<path d="M105,272 Q160,256 215,272" fill="none" stroke="{a}" stroke-width="2.2" opacity="0.5"/>
{spark(40, 52, 0.8)}'''


def m_brain(a, al, label):
    return f'''
<path d="M160,60 Q230,55 250,110 Q285,130 265,175 Q270,225 220,235 Q190,265 150,245 Q100,255 85,215 Q45,195 65,150 Q55,100 105,85 Q125,55 160,60 Z" fill="{al}" stroke="{INK}" stroke-width="2.6"/>
<path d="M120,120 Q150,100 170,130 Q195,150 175,180" fill="none" stroke="{a}" stroke-width="2.6" stroke-linecap="round"/>
<path d="M110,175 Q130,195 155,180" fill="none" stroke="{a}" stroke-width="2.4" stroke-linecap="round"/>
<path d="M200,110 Q215,125 205,145" fill="none" stroke="{a}" stroke-width="2.2" stroke-linecap="round"/>
{spark(282, 66, 0.9)}{spark(48, 246, 0.7, a, 0.8)}'''


def m_layers(a, al, label):
    return f'''
<g transform="rotate(0.5 160 185)"><rect x="70" y="150" width="180" height="72" rx="12" fill="{al}" opacity="0.55" stroke="{INK}" stroke-width="2.2"/></g>
<g transform="rotate(-0.4 170 145)"><rect x="80" y="110" width="180" height="72" rx="12" fill="{al}" opacity="0.8" stroke="{INK}" stroke-width="2.2"/></g>
<g transform="rotate(0.3 180 105)">
  <rect x="95" y="75" width="180" height="72" rx="12" fill="{al}" opacity="0.4" transform="translate(5,7)"/>
  <rect x="90" y="70" width="180" height="72" rx="12" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <line x1="110" y1="95" x2="250" y2="95" stroke="{SEP}" stroke-width="2" stroke-dasharray="2 6"/>
  <line x1="110" y1="117" x2="220" y2="117" stroke="{SEP}" stroke-width="2" stroke-dasharray="2 6"/>
</g>
{arrow("M285,105 Q305,150 285,192", a, 2.6, rough=True)}
{spark(52, 62, 0.8)}'''


def m_db(a, al, label):
    return f'''
<path d="M75,95 L75,200 A85,26 0 0 0 245,200 L245,95" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
<ellipse cx="160" cy="95" rx="85" ry="26" fill="{al}" stroke="{INK}" stroke-width="2.6"/>
<path d="M75,148 A85,26 0 0 0 245,148" fill="none" stroke="{SEP}" stroke-width="1.8" stroke-dasharray="3 6"/>
{arrow("M278,110 L278,192", a, 2.8)}
{txt(160, 182, label, 18, INK, True)}
{spark(52, 52, 0.8)}{spark(280, 250, 0.65, a, 0.8)}'''


def m_chat(a, al, label):
    return f'''
<g transform="rotate(-0.5 160 130)">
  <path d="M60,70 h200 a16,16 0 0 1 16,16 v90 a16,16 0 0 1 -16,16 h-130 l-30,34 v-34 h-40 a16,16 0 0 1 -16,-16 v-90 a16,16 0 0 1 16,-16 Z" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <circle cx="160" cy="131" r="34" fill="none" stroke="{a}" stroke-width="2.2" stroke-dasharray="6 5"/>
  <circle cx="160" cy="131" r="24" fill="{al}" stroke="{a}" stroke-width="2.6"/>
  <circle cx="160" cy="131" r="7" fill="{a}"/>
</g>
<g transform="rotate(0.8 250 232)"><rect x="210" y="210" width="84" height="44" rx="12" fill="{al}" stroke="{a}" stroke-width="2"/>
{txt(252, 240, "…", 22, INK, True)}</g>
{spark(48, 48, 0.8)}'''


def m_trophy(a, al, label):
    return f'''
<path d="M110,60 h100 v50 q0,52 -50,52 q-50,0 -50,-52 Z" fill="{al}" stroke="{INK}" stroke-width="2.6"/>
<path d="M110,72 Q68,78 80,112 Q88,136 116,130" fill="none" stroke="{INK}" stroke-width="2.4"/>
<path d="M210,72 Q252,78 240,112 Q232,136 204,130" fill="none" stroke="{INK}" stroke-width="2.4"/>
<rect x="150" y="162" width="20" height="30" fill="{CARD}" stroke="{INK}" stroke-width="2.2"/>
<rect x="118" y="192" width="84" height="18" rx="6" fill="{CARD}" stroke="{INK}" stroke-width="2.4"/>
{spark(160, 104, 1.15, a, 0.95)}{spark(268, 58, 0.8)}{spark(56, 210, 0.65, a, 0.8)}'''


def m_rocket(a, al, label):
    return f'''
<g transform="rotate(-3 160 140)">
  <path d="M120,160 L88,208 L120,196 Z" fill="{al}" stroke="{INK}" stroke-width="2.2"/>
  <path d="M200,160 L232,208 L200,196 Z" fill="{al}" stroke="{INK}" stroke-width="2.2"/>
  <path d="M160,38 Q202,90 202,150 L202,192 L118,192 L118,150 Q118,90 160,38 Z" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <circle cx="160" cy="118" r="21" fill="{al}" stroke="{a}" stroke-width="2.6"/>
  <path d="M143,196 Q160,252 177,196 Q160,218 143,196 Z" fill="{a}" opacity="0.85"/>
</g>
<line x1="96" y1="242" x2="76" y2="266" stroke="{MUTED}" stroke-width="2.2" stroke-linecap="round"/>
<line x1="224" y1="242" x2="244" y2="266" stroke="{MUTED}" stroke-width="2.2" stroke-linecap="round"/>
{spark(258, 66, 0.9)}'''


def m_compress(a, al, label):
    return f'''
<rect x="105" y="95" width="120" height="120" rx="14" fill="{al}" opacity="0.45" transform="translate(5,7)"/>
<rect x="100" y="90" width="120" height="120" rx="14" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
{txt(160, 160, label, 21, INK, True)}
{arrow("M160,28 L160,74", a, 3.0)}
{arrow("M160,272 L160,226", a, 3.0)}
{arrow("M28,150 L84,150", a, 3.0)}
{arrow("M292,150 L236,150", a, 3.0)}
{spark(272, 58, 0.8)}'''


def m_flow(a, al, label):
    out = ""
    for i in range(4):
        x, y = 45 + i * 80, 150 + (-6 if i % 2 else 6)
        out += f'<circle cx="{x}" cy="{y}" r="27" fill="{al}" stroke="{INK}" stroke-width="2.4"/>{txt(x, y+7, str(i+1), 21, INK, True)}'
        if i < 3:
            out += arrow(f"M{x+31},{y} L{x+49},{150 + (-6 if (i+1)%2 else 6)}", a, 2.6, rough=False)
    return out + spark(160, 62, 0.8)


def m_balance(a, al, label):
    return f'''
<line x1="160" y1="62" x2="160" y2="222" stroke="{INK}" stroke-width="3"/>
<line x1="118" y1="232" x2="202" y2="232" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
<line x1="62" y1="102" x2="258" y2="72" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>
<circle cx="160" cy="62" r="7" fill="{a}"/>
<line x1="70" y1="101" x2="70" y2="146" stroke="{INK}" stroke-width="2"/>
<path d="M38,146 Q70,180 102,146 Z" fill="{al}" stroke="{a}" stroke-width="2.6"/>
<line x1="250" y1="73" x2="250" y2="116" stroke="{INK}" stroke-width="2"/>
<path d="M218,116 Q250,150 282,116 Z" fill="{al}" stroke="{a}" stroke-width="2.6"/>
{spark(160, 262, 0.7)}'''


def m_axes(a, al, label):
    return f'''
{arrow("M90,220 L272,220", INK, 2.6)}
{arrow("M90,220 L90,48", INK, 2.6)}
<path d="M200,220 A110,110 0 0 0 90,110" fill="none" stroke="{a}" stroke-width="3" marker-end="url(#ah-{color_name(a)})"/>
<rect x="112" y="176" width="26" height="26" rx="5" fill="{al}" stroke="{a}" stroke-width="1.8" transform="rotate(-2 125 189)"/>
<rect x="146" y="142" width="26" height="26" rx="5" fill="{al}" stroke="{a}" stroke-width="1.8" transform="rotate(2 159 155)"/>
{txt(238, 120, "正交", 16, MUTED)}
{spark(268, 62, 0.8)}'''


def m_wave(a, al, label):
    bars = ""
    hs = [22, 48, 72, 96, 62, 86, 42, 56, 26]
    for i, h in enumerate(hs):
        x = 42 + i * 13
        bars += f'<line x1="{x}" y1="{232-h/2}" x2="{x}" y2="{232+h/2}" stroke="{a}" stroke-width="4" stroke-linecap="round" opacity="{0.55+0.05*(i%3)}"/>'
    return f'''
<g transform="rotate(0.5 220 120)">
  <rect x="155" y="75" width="140" height="100" rx="12" fill="{al}" opacity="0.45" transform="translate(5,7)"/>
  <rect x="150" y="70" width="140" height="100" rx="12" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <path d="M205,100 L205,140 L240,120 Z" fill="{a}"/>
</g>
{bars}
<path d="M60,120 Q90,100 120,120" fill="none" stroke="{a}" stroke-width="2.4" opacity="0.7"/>
<path d="M70,96 Q95,80 120,96" fill="none" stroke="{a}" stroke-width="2" opacity="0.45"/>
{spark(292, 210, 0.75)}'''


def m_spiral(a, al, label):
    return f'''
<path d="M160,150 Q190,150 190,120 Q190,80 140,80 Q80,80 80,150 Q80,232 170,232 Q272,232 272,120 Q272,18 148,18" fill="none" stroke="{a}" stroke-width="3.4" stroke-linecap="round" marker-end="url(#ah-{color_name(a)})" filter="url(#rough)"/>
<circle cx="160" cy="150" r="15" fill="{al}" stroke="{INK}" stroke-width="2.2"/>
<circle cx="160" cy="150" r="5" fill="{a}"/>
{spark(56, 254, 0.8)}{spark(292, 262, 0.65, a, 0.8)}'''


def m_scissors(a, al, label):
    return f'''
<path d="M36,138 Q100,128 148,140" fill="none" stroke="#DE6A5C" stroke-width="3" stroke-dasharray="9 7"/>
<path d="M176,142 Q232,152 288,138" fill="none" stroke="#DE6A5C" stroke-width="3" stroke-dasharray="9 7"/>
<line x1="104" y1="76" x2="212" y2="200" stroke="{INK}" stroke-width="3.6" stroke-linecap="round"/>
<line x1="218" y1="76" x2="110" y2="200" stroke="{INK}" stroke-width="3.6" stroke-linecap="round"/>
<circle cx="161" cy="139" r="7.5" fill="{a}" stroke="{INK}" stroke-width="1.8"/>
<circle cx="96" cy="222" r="20" fill="{al}" stroke="{INK}" stroke-width="2.8"/>
<circle cx="226" cy="222" r="20" fill="{al}" stroke="{INK}" stroke-width="2.8"/>
{spark(280, 62, 0.8)}'''


def m_chart(a, al, label):
    pts = [(75, 210), (120, 180), (165, 186), (210, 120), (262, 68)]
    poly = " ".join(f"{x},{y}" for x, y in pts)
    dots = "".join(f'<circle cx="{x}" cy="{y}" r="5.5" fill="{CARD}" stroke="{a}" stroke-width="2.6"/>' for x, y in pts)
    return f'''
<line x1="60" y1="120" x2="280" y2="120" stroke="{SEP}" stroke-width="1.6" stroke-dasharray="3 6"/>
<line x1="60" y1="180" x2="280" y2="180" stroke="{SEP}" stroke-width="1.6" stroke-dasharray="3 6"/>
{arrow("M60,240 L284,240", INK, 2.4, rough=False)}
{arrow("M60,240 L60,44", INK, 2.4, rough=False)}
<polyline points="{poly}" fill="none" stroke="{a}" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>
{dots}{spark(284, 36, 0.7)}'''


def m_gauge(a, al, label):
    ticks = ""
    import math
    for deg in range(180, -1, -30):
        r1, r2 = 88, 100
        x1, y1 = 160 + r1 * math.cos(math.radians(deg)), 200 - r1 * math.sin(math.radians(deg))
        x2, y2 = 160 + r2 * math.cos(math.radians(deg)), 200 - r2 * math.sin(math.radians(deg))
        ticks += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{INK}" stroke-width="2.2"/>'
    return f'''
<path d="M60,200 A100,100 0 0 1 260,200 Z" fill="{al}" opacity="0.5"/>
<path d="M60,200 A100,100 0 0 1 260,200" fill="none" stroke="{INK}" stroke-width="3"/>
{ticks}
<line x1="160" y1="200" x2="226" y2="118" stroke="{a}" stroke-width="4.2" stroke-linecap="round"/>
<circle cx="160" cy="200" r="9" fill="{INK}"/>
{txt(160, 252, label, 16.5, MUTED)}
{spark(284, 76, 0.75)}'''


def m_tiles(a, al, label):
    out = ""
    for r in range(2):
        for c in range(4):
            x, y = 40 + c * 68, 82 + r * 66
            hot = (r == 0 and c == 1)
            out += f'<rect x="{x}" y="{y}" width="58" height="56" rx="10" fill="{al if hot else CARD}" stroke="{a if hot else INK}" stroke-width="{2.8 if hot else 2.2}" transform="rotate({[-0.5,0.4,-0.3,0.5][c]} {x+29} {y+28})"/>'
    return out + spark(300, 56, 0.8) + spark(30, 240, 0.65, a, 0.8)


def m_image(a, al, label):
    return f'''
<g transform="rotate(0.5 160 150)">
  <rect x="65" y="77" width="200" height="160" rx="12" fill="{al}" opacity="0.45" transform="translate(5,7)"/>
  <rect x="60" y="70" width="200" height="160" rx="12" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <path d="M80,205 L130,132 L165,177 L196,140 L240,205 Z" fill="{al}" stroke="{a}" stroke-width="2.2" stroke-linejoin="round"/>
  <circle cx="216" cy="106" r="16" fill="#FBEFD2" stroke="#D99A34" stroke-width="2.2"/>
</g>
{spark(284, 58, 0.85)}{spark(44, 250, 0.65, a, 0.8)}'''


def m_split(a, al, label):
    return f'''
<rect x="65" y="87" width="200" height="140" rx="14" fill="{al}" opacity="0.4" transform="translate(5,7)"/>
<rect x="60" y="80" width="200" height="140" rx="14" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
<path d="M60,94 a14,14 0 0 1 14,-14 h86 v140 h-86 a14,14 0 0 1 -14,-14 Z" fill="{al}" opacity="0.6"/>
<line x1="160" y1="80" x2="160" y2="220" stroke="{a}" stroke-width="2.8" stroke-dasharray="9 7"/>
{txt(110, 158, "MIG", 21, INK, True)}
{txt(212, 158, "TP", 21, INK, True)}
{spark(288, 62, 0.8)}{spark(40, 244, 0.65, a, 0.8)}'''


def m_exam(a, al, label):
    checks = ""
    for i, y in enumerate([178, 204, 230]):
        checks += f'<path d="M96,{y} l6,7 l11,-13" fill="none" stroke="{a}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><line x1="124" y1="{y}" x2="{212 if i!=1 else 186}" y2="{y}" stroke="{SEP}" stroke-width="2" stroke-dasharray="2 6"/>'
    return f'''
<g transform="rotate(-0.6 160 152)">
  <rect x="80" y="52" width="170" height="215" rx="10" fill="{al}" opacity="0.4" transform="translate(5,7)"/>
  <rect x="75" y="45" width="170" height="215" rx="10" fill="{CARD}" stroke="{INK}" stroke-width="2.6"/>
  <line x1="95" y1="82" x2="225" y2="82" stroke="{SEP}" stroke-width="2"/>
  <text x="160" y="152" text-anchor="middle" font-family="MaShanZheng" font-size="56" fill="{a}">A+</text>
  {checks}
</g>
<circle cx="222" cy="232" r="23" fill="#FBE1DA" fill-opacity="0.7" stroke="#DE6A5C" stroke-width="2.2" filter="url(#rough)"/>
{txt(222, 239, "阅", 15, "#8A3F34", True)}
{spark(278, 46, 0.8)}'''


def blue_mug(a, al):
    """The same blue-handled mug across the video-understanding covers."""
    return f'''
<ellipse cx="187" cy="250" rx="98" ry="17" fill="{al}"/>
<g stroke="{INK}" stroke-width="3" stroke-linejoin="round">
  <path d="M236 153 Q296 129 287 181 Q282 210 236 213" fill="none" stroke-width="18"/>
  <path d="M236 153 Q296 129 287 181 Q282 210 236 213" fill="none" stroke="#85BADE" stroke-width="12"/>
  <path d="M113 130 L123 223 C125 253 238 254 240 223 L250 130 Z" fill="{CARD}"/>
  <ellipse cx="181.5" cy="130" rx="68.5" ry="21" fill="#DCEBF7"/>
  <path d="M133 138 Q176 122 230 136" fill="none" stroke="#3E7CB1" stroke-width="2"/>
  <path d="M136 163 L141 215 Q142 225 155 227" fill="none" stroke="{al}" stroke-width="8" stroke-linecap="round"/>
</g>
{spark(273, 92, 0.9)}{spark(71, 226, 0.65, a)}'''


def m_gaze(a, al, _label):
    return f'''
{blue_mug(a, al)}
<path d="M13 62 Q62 4 118 62 Q65 116 13 62Z" stroke="{INK}" stroke-width="3" fill="{CARD}"/>
<circle cx="71" cy="64" r="20" fill="{al}" stroke="{INK}" stroke-width="2.5"/>
<circle cx="77" cy="68" r="11" fill="{INK}"/><circle cx="80" cy="64" r="3" fill="white"/>
<path d="M94 78 L174 126" stroke="{a}" stroke-width="3" stroke-dasharray="6 7" stroke-linecap="round"/>
<circle cx="181" cy="130" r="8" fill="{a}" stroke="{CARD}" stroke-width="2"/>'''


def m_wrist(a, al, _label):
    return f'''
{blue_mug(a, al)}
{card(16, 33, 184, 62, -0.2)}
<path d="M30 66 H51 L58 61 L66 72 L77 42 L87 87 L96 52 L105 75 L117 63 L127 68 L140 58 L146 74 L154 63 L165 66 H187"
      stroke="{a}" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
<path d="M42 95 Q35 171 92 184" fill="none" stroke="{a}" stroke-width="2.6" stroke-dasharray="5 6"/>
<circle cx="93" cy="184" r="5" fill="{a}"/>'''


def m_anticipation(a, al, _label):
    return f'''
{blue_mug(a, al)}
<path d="M75 127 V217" stroke="{a}" stroke-width="2.7" stroke-dasharray="5 6" fill="none"/>
<circle cx="75" cy="75" r="51" fill="{al}" stroke="{INK}" stroke-width="3"/>
<circle cx="75" cy="75" r="42" fill="{CARD}"/>
<path d="M75 34 A41 41 0 0 1 111 95 L75 75 Z" fill="{al}"/>
<path d="M75 39 V75 L106 93" stroke="{INK}" stroke-width="3.5" stroke-linecap="round" fill="none"/>
<circle cx="75" cy="75" r="5" fill="{a}"/>
{txt(179, 82, "−1 s", 29, a, True)}'''


def m_last_photo(a, al, _label):
    # A 6 x 5 contact sheet. Only the last cell is still waiting.
    rows = [card(12, 27, 291, 226, -1.5), '<g transform="rotate(-1.5 158 140)">']
    for i in range(30):
        x, y = 27 + (i % 6) * 44, 44 + (i // 6) * 39
        if i == 29:
            rows.append(f'<rect x="{x}" y="{y}" width="37" height="31" rx="5" '
                        f'fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="4 4"/>')
            continue
        tint = [al, PAL["green"][1], PAL["amber"][1]][(i + i // 6) % 3]
        rows.append(f'<g transform="translate({x} {y})"><rect width="37" height="31" rx="5" '
                    f'fill="{tint}" stroke="{INK}" stroke-width="1.6"/>'
                    f'<path d="M3 26 L14 {10+i%7} L21 21 L27 15 L34 26 Z" fill="{a}" opacity=".72"/>'
                    f'<circle cx="{26-i%9}" cy="7" r="3.2" fill="#D99A34"/></g>')
    rows += ['</g>', arrow('M191,284 Q259,304 266,242', PAL['red'][0], 4, rough=True),
             spark(290, 7, 1.3)]
    return ''.join(rows)


def m_save_again(a, al, _label):
    return (card(13, 58, 175, 183, -10, al) + card(75, 37, 168, 186, 6) +
            f'<g transform="rotate(6 159 130)"><rect x="90" y="52" width="138" height="120" '
            f'rx="6" fill="{al}" stroke="{INK}" stroke-width="2.5"/>'
            '<circle cx="186" cy="86" r="17" fill="#D99A34"/>'
            f'<path d="M91 127 Q130 100 167 126 T227 120 V171 H91 Z" fill="{a}"/>'
            '<path d="M105 146 Q125 130 150 143 T213 143" stroke="#FFFDF8" fill="none" stroke-width="5"/>'
            + txt(159, 207, "#7", 30, INK, True) + '</g>' +
            arrow('M245,82 C331,118 313,243 224,248', PAL["red"][0], 7, rough=True) +
            spark(38, 23, 1.3))


def m_missing_three(a, al, _label):
    return (card(24, 42, 138, 177, -12, al) + card(120, 70, 145, 184, 9) +
            f'<g stroke="{INK}" fill="none" stroke-linecap="round" stroke-width="10">'
            '<path d="M97 127 C18 96 106 36 113 96 C119 134 32 143 91 181 Q99 185 110 181"/>'
            f'<path d="M166 126 C216 77 259 141 188 158 C256 152 222 246 153 204" stroke="{a}"/>'
            '</g>' + txt(282, 85, "?", 78, PAL["red"][0], True) + spark(51, 255, 1.4))


def m_draft_tokens(a, al, _label):
    parts = [spark(274, 27, 1.3), card(3, 58, 309, 92, -1)]
    for i, s in enumerate("甲乙丙丁"):
        x = i * 73 + 16
        parts += [card(x, 73, 62, 60, (-1)**i * 3, al if i < 2 else CARD),
                  txt(x + 31, 115, s, 32, INK, True)]
    parts += [arrow('M28,171 L43,183 L70,153', PAL["green"][0], 6, marker=False),
              arrow('M101,171 L116,183 L143,153', PAL["green"][0], 6, marker=False),
              arrow('M166,78 L218,130 M218,78 L166,130', PAL["red"][0], 5, marker=False),
              arrow('M238,104 L290,104', PAL["red"][0], 4, marker=False),
              arrow('M194,143 L186,186', a, 4),
              card(150, 201, 64, 62, -6, PAL["green"][1]), txt(182, 244, "戊", 32, INK, True)]
    return ''.join(parts)


MOTIFS = {
    "last-photo": m_last_photo, "save-again": m_save_again,
    "missing-three": m_missing_three, "draft-tokens": m_draft_tokens,
    "gaze": m_gaze, "wrist": m_wrist, "anticipation": m_anticipation,
    "loop": m_loop, "chip": m_chip, "stairs": m_stairs, "doc": m_doc, "plug": m_plug,
    "branch": m_branch, "shield": m_shield, "play": m_play, "brain": m_brain,
    "layers": m_layers, "db": m_db, "chat": m_chat, "trophy": m_trophy,
    "rocket": m_rocket, "compress": m_compress, "flow": m_flow, "balance": m_balance,
    "axes": m_axes, "wave": m_wave, "spiral": m_spiral, "scissors": m_scissors,
    "chart": m_chart, "gauge": m_gauge, "tiles": m_tiles, "image": m_image,
    "split": m_split, "exam": m_exam,
}
DEFAULT_LABEL = {"loop": "Block", "chip": "GPU", "db": "缓存", "compress": "8-bit", "gauge": "实测口径"}


def render(cfg, meta):
    accent = cfg["accent"]
    a, al, adark = PAL[accent]
    cat = meta.get("category") or ""
    pill_role = CATPAL.get(cat, accent)
    pa, pl, pd = PAL[pill_role]
    pill_text = cat if cat else "技术笔记"
    pw = tw(pill_text, 18) + 48

    title = cfg["title"]
    units = tw(title, 1)
    size = max(72, min(116, 680 / units))
    title_w = tw(title, size)
    underline_end = 66 + title_w * 0.97

    label = cfg.get("label") or DEFAULT_LABEL.get(cfg["motif"], "")
    motif = MOTIFS[cfg["motif"]](a, al, label)
    date = meta["date"][:10].replace("-", ".")

    markers = "".join(
        f'<marker id="ah-{k}" viewBox="0 0 12 12" refX="9" refY="6" markerWidth="7.5" markerHeight="7.5" orient="auto-start-reverse">'
        f'<path d="M1.4,1.4 L10.6,6 L1.4,10.6" fill="none" stroke="{v[0]}" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/></marker>'
        for k, v in list(PAL.items()) + [("ink", (INK, "", ""))]
    )

    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="675" viewBox="0 0 1200 675">
<defs>
  <pattern id="dots" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="1.1" fill="#D9D2C0" opacity="0.55"/></pattern>
  <filter id="rough" x="-8%" y="-8%" width="116%" height="116%"><feTurbulence type="fractalNoise" baseFrequency="0.017" numOctaves="3" seed="11" result="n"/><feDisplacementMap in="SourceGraphic" in2="n" scale="3.2"/></filter>
  <filter id="soft" x="-40%" y="-40%" width="180%" height="180%"><feGaussianBlur stdDeviation="26"/></filter>
  <filter id="grain"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncA type="linear" slope="0.05"/></feComponentTransfer></filter>
  {markers}
  <path id="spark" d="M0,-11 L3,-3 L11,0 L3,3 L0,11 L-3,3 L-11,0 L-3,-3 Z"/>
</defs>
<rect width="1200" height="675" fill="#FDFAF2"/>
<rect width="1200" height="675" fill="url(#dots)"/>
<g filter="url(#soft)">
  <ellipse cx="960" cy="130" rx="280" ry="150" fill="{al}" opacity="0.55"/>
  <ellipse cx="170" cy="590" rx="260" ry="130" fill="#FBE1DA" opacity="0.45"/>
  <ellipse cx="600" cy="350" rx="300" ry="170" fill="#FFF4DC" opacity="0.4"/>
</g>
<g filter="url(#rough)"><rect x="64" y="58" width="{pw:.0f}" height="44" rx="22" fill="{pl}" stroke="{pa}" stroke-width="1.8"/></g>
{txt(64 + pw/2, 87, pill_text, 20, pd)}
<text x="62" y="320" font-family="MaShanZheng" font-size="{size:.0f}" fill="{INK}">{esc(title)}</text>
<path d="M66,352 Q{66+title_w*0.45:.0f},370 {underline_end:.0f},348" fill="none" stroke="#DE6A5C" stroke-width="8" stroke-linecap="round" opacity="0.5" filter="url(#rough)"/>
{txt(66, 416, cfg["sub"], 26, MUTED, anchor="start", ls=3)}
<g transform="translate(750,150) scale(1.3)">{motif}</g>
{spark(120, 560, 1.1, a, 0.7)}{spark(210, 600, 0.8, "#7C6BCB", 0.6)}
<rect width="1200" height="675" filter="url(#grain)" opacity="0.5"/>
</svg>
'''


def main():
    posts = {p["id"]: p for p in json.load(open(os.path.join(ROOT, "_data", "blog.json")))["posts"]}
    cfgs = json.load(open(os.path.join(ROOT, "tools", "covers.json")))
    only = set(sys.argv[1:])
    written = []
    for cfg in cfgs:
        cid = cfg["id"]
        if only and cid not in only:
            continue
        if cid not in posts:
            print(f"!! {cid} not in blog.json, skipped")
            continue
        svg = render(cfg, posts[cid])
        path = os.path.join(OUT, cid + ".svg")
        with open(path, "w", encoding="utf-8") as f:
            f.write(svg)
        written.append(path)
    print(f"wrote {len(written)} covers")
    subprocess.run([sys.executable, os.path.join(ROOT, "tools", "embed-fonts.py")] + written, check=True)


if __name__ == "__main__":
    main()