"""Regenerate the manuscript PDFs and the matching SVGs from the archived tables.

Use Python 3.10+, ReportLab and Liberation Sans. For a standalone copy,
place screen.json, measurements.json and clip-output.txt next to this file.
Set FIG_FONT_DIR if the font files live elsewhere. No model or GPU is needed.
"""
from pathlib import Path
from statistics import geometric_mean as gm, mean
from xml.sax.saxutils import escape
from math import atan2, cos, sin
import json
import os
import re

from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas

BASE = Path(__file__).resolve().parent
OUT = BASE / 'figures'
OUT.mkdir(exist_ok=True)
SVG = Path(os.environ.get('FIG_SVG_DIR', BASE/'svg'))
SVG.mkdir(parents=True, exist_ok=True)
FONTS = Path(os.environ.get('FIG_FONT_DIR','/usr/share/fonts/truetype/liberation'))
for name in ('Regular', 'Bold', 'Italic'):
    pdfmetrics.registerFont(TTFont(name, str(FONTS / ('LiberationSans-'+name+'.ttf'))))
INK, MUTED, GRID = '#152b3c', '#475e70', '#c7d5df'
TEAL, LIGHT, BLUE, SKY = '#00796f', '#d8f0eb', '#225f9e', '#dfebf8'
RUST, PALE, GRAY, WHITE = '#a34115', '#fbe9dd', '#eff3f6', '#ffffff'
PURPLE, LILAC = '#5a5099', '#ece8f9'
DATA = BASE/'data' if (BASE/'data/screen.json').is_file() else BASE
screen = json.loads((DATA/'screen.json').read_text())
runs = json.loads((DATA/'measurements.json').read_text())
logs = (BASE/('clip-output.txt' if (BASE/'clip-output.txt').is_file() else 'evidence.txt')).read_text()
groups = screen['groups']


class Fig:
    """Coordinates are points from the top left. Both backends use vector geometry."""
    def __init__(self, name, w, h, alt):
        self.name, self.w, self.h = name, w, h
        self.p = Canvas(str(OUT/(name+'.pdf')), pagesize=(w,h), invariant=1,
                        initialFontName='Regular', pageCompression=1)
        self.p.setTitle(alt)
        self.p.setAuthor("Ruiqing Yang")
        self.xml = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*3}" height="{h*3}" viewBox="0 0 {w} {h}" role="img">',
                    f'<title>{escape(alt)}</title>']
        self.rect(0,0,w,h,WHITE)

    def text(self,x,y,s,z=8,fill=INK,face='Regular',a='start'):
        s=str(s)
        width=pdfmetrics.stringWidth(s,face,z)
        u=x-{'start':0,'middle':.5,'end':1}[a]*width
        if u < -.1 or u+width > self.w+.1 or y>self.h-1:
            raise ValueError((self.name,s,u,u+width,self.w,y))
        self.p.setFillColor(HexColor(fill))
        self.p.setFont(face,z)
        self.p.drawString(u,self.h-y,s)
        style='font-weight="700"' if face=='Bold' else ('font-style="italic"' if face=='Italic' else '')
        self.xml.append(f'<text x="{x:.2f}" y="{y:.2f}" text-anchor="{a}" {style} fill="{fill}" font-size="{z}" font-family="Liberation Sans,Arial,sans-serif">{escape(s)}</text>')

    def rect(self,x,y,w,h,fill,stroke=None,sw=.7,r=0):
        self.p.setFillColor(HexColor(fill))
        self.p.setStrokeColor(HexColor(stroke or fill))
        self.p.setLineWidth(sw)
        self.p.roundRect(x,self.h-y-h,w,h,r,stroke=int(bool(stroke)),fill=1)
        self.xml.append(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" rx="{r}" fill="{fill}" stroke="{stroke or "none"}" stroke-width="{sw}"/>')

    def line(self,x,y,x1,y1,c=INK,sw=.8,dash=False):
        self.p.setStrokeColor(HexColor(c))
        self.p.setLineWidth(sw)
        self.p.setDash([2,2] if dash else [])
        self.p.line(x,self.h-y,x1,self.h-y1)
        self.p.setDash([])
        attr='stroke-dasharray="2 2"' if dash else ''
        self.xml.append(f'<line x1="{x:.2f}" y1="{y:.2f}" x2="{x1:.2f}" y2="{y1:.2f}" stroke="{c}" stroke-width="{sw}" {attr}/>')

    def dot(self,x,y,r=2,c=TEAL,fill=None):
        self.p.setStrokeColor(HexColor(c))
        self.p.setFillColor(HexColor(fill or c))
        self.p.setLineWidth(.9)
        self.p.circle(x,self.h-y,r,stroke=1,fill=1)
        self.xml.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r}" stroke="{c}" stroke-width=".9" fill="{fill or c}"/>')

    def arrow(self,x,y,x1,y1,c=INK):
        self.line(x,y,x1,y1,c,1)
        angle=atan2(y1-y,x1-x)
        for a in [angle+.5,angle-.5]:
            self.line(x1,y1,x1-4*cos(a),y1-4*sin(a),c,1)

    def box(self,x,y,w,h,title,body,fg=BLUE,bg=SKY):
        self.rect(x,y,w,h,bg,fg,.7,2.5)
        self.text(x+w/2,y+h/2-2,title,8.8,fg,'Bold','middle')
        self.text(x+w/2,y+h/2+8,body,7.4,INK,'Regular','middle')

    def save(self):
        self.p.showPage()
        self.p.save()
        (SVG/(self.name+'.svg')).write_text('\n'.join(self.xml+['</svg>'])+'\n')


def checked(g):
    b=g['base']
    rows=[]
    for name, r in g.items():
        w=r['windows']
        assert len(w)==12 and min(w)>0 and r['min_change']>0
        t=gm(mean(w[i:i+4]) for i in (0,4,8))
        flags=[x==0 for x in r['diffs']]+[r[k]==b[k] for k in ('warm','sha')]
        rows.append((t,name,flags.index(False) if False in flags else 5,flags[-1]))
    return sorted(rows)


def overview():
    f=Fig('update-path',505,143,'A forward and gradient probe stops before the two alternative gradient norm paths.')
    f.text(2,11,'(a)  Where the diagnostic ends',9.5,INK,'Bold')
    f.text(327,11,'(b)  Endpoint matches by check',9.2,INK,'Bold')
    f.line(318,3,318,140,GRID,.75)
    f.box(3,24,78,32,'Energy & force','atomic E, force F')
    f.box(99,24,82,32,'Mixed backward','raw gradient G')
    f.arrow(81,40,98,40)
    f.arrow(181,40,208,40,BLUE)
    f.rect(210,25,94,30,GRAY,GRID,.8,2)
    f.text(257,37,'Probe returns',8.8,INK,'Bold','middle')
    f.text(257,48,'compare E, F, G',7.5,MUTED,'Regular','middle')
    f.line(140,56,140,70)
    f.line(48,70,140,70)
    f.arrow(48,70,48,80)
    f.line(140,70,143,70)
    f.arrow(143,70,143,80)
    f.text(151,69,'Real update selects one path',7.8,MUTED)
    f.box(3,81,90,29,'Explicit norm','sum of squares',TEAL,LIGHT)
    f.box(101,81,84,29,'Gram norm','factorized sum',RUST,PALE)
    f.line(48,110,48,120,TEAL)
    f.line(48,120,143,120,TEAL)
    f.line(143,110,143,120,RUST)
    f.dot(143,120,1.6,INK)
    f.arrow(143,120,204,120)
    f.box(206,102,98,35,'Clip and Adam','weights & moments',TEAL,LIGHT)
    f.text(3,136,'Same raw gradient',7.5,MUTED,'Italic')
    f.text(203,93,'One scalar can change',7.5,RUST,'Bold')
    obs=[r for g in groups.values() for r in checked(g) if r[1]!='base']
    assert len(obs)==63
    f.rect(328,20,7,7,TEAL)
    f.text(338,26,'Match',7.5)
    f.rect(375,20,7,7,RUST)
    f.text(385,26,'Mismatch at step 12,000',7.5)
    for i,label in enumerate(['Timing','+ E','+ F','+ G','+ 6k']):
        kept=[r for r in obs if r[2]>=i]
        n=sum(r[-1] for r in kept)
        y=36+i*18
        f.text(360,y+8,label,7.7,INK,'Regular','end')
        f.rect(366,y,1.63*n,11,TEAL)
        if len(kept)>n:
            f.rect(366+1.63*n,y,1.63*(len(kept)-n),11,RUST)
        f.text(366+1.63*n/2,y+8,n,7.6,WHITE,'Bold','middle')
        f.text(498,y+8,f'{len(kept)-n}/{len(kept)}',7.8,RUST if len(kept)>n else INK,'Bold','end')
    f.text(328,136,'Right labels: mismatches / retained variants',7.7,MUTED)
    f.save()


def mapping():
    f=Fig('h96-mapping',249,159,'Preserving atom stripes when four lane groups become four private accumulators.')
    f.text(2,10,'One output element  ·  N = 9 atoms',8.8,INK,'Bold')
    for x,txt in [(3,'Atom order'),(66,'Four threads'),(130,'One thread'),(192,'Same tree')]:
        f.text(x,27,txt,7.7,MUTED,'Bold')
    f.rect(126,32,53,80,LIGHT,TEAL,.75,3)
    for s in range(4):
        y=34+20*s
        f.rect(2,y,48,15,GRAY,None,.5,1)
        f.text(26,y+10.5,', '.join(map(str,range(s,9,4))),8,INK,'Bold','middle')
        f.arrow(51,y+7.5,62,y+7.5,BLUE)
        f.rect(64,y,47,15,SKY,BLUE,.55,1)
        f.text(87.5,y+10.5,'j'+(' + '+str(96*s) if s else ''),8,BLUE,'Bold','middle')
        f.arrow(112,y+7.5,125,y+7.5,MUTED)
        f.text(152,y+10.5,'q['+str(s)+']',8.6,TEAL,'Bold','middle')
        f.line(179,y+7.5,192,y+7.5)
        f.line(192,y+7.5,203,51.5+40*(s//2))
    for y in (51.5,91.5):
        f.dot(209,y,6,INK,WHITE)
        f.text(209,y+2.8,'+',9,INK,'Bold','middle')
        f.line(215,y,232,71.5)
    f.dot(238,71.5,6,INK,WHITE)
    f.text(238,74.3,'+',9,INK,'Bold','middle')
    f.line(2,119,247,119,GRID,.7)
    f.text(3,132,'Reference',7.8,BLUE,'Bold')
    f.text(63,132,'384 threads, 4 × 96 shared partial sums',7.8)
    f.text(3,145,'Private four',7.8,TEAL,'Bold')
    f.text(63,145,'128 threads, 96 active column owners',7.8)
    f.save()
def ranking():
    f=Fig('suite-matrix',505,247,'All 76 measurements by suite and increasing time. Each cell identifies the first failed check.')
    f.text(3,10,'(a)  Within-suite rank, fastest first',9.4,INK,'Bold')
    f.text(338,10,'(b)  Matched choice cost',9.4,INK,'Bold')
    f.line(328,2,328,239,GRID,.7)
    for rank in range(8):
        f.text(97+29*rank,26,rank+1,8,MUTED,'Bold','middle')
    keys=sorted(groups)
    labels='EFGSS='
    palette=[(RUST,PALE),(BLUE,SKY),(PURPLE,LILAC),('#775517','#fff1c8'),('#775517','#fff1c8'),(TEAL,LIGHT)]
    switches=[]
    y=32
    for i,k in enumerate(keys):
        if i and keys[i-1][:3]!=k[:3]:
            y+=4
        rows=checked(groups[k])
        match=next(row for row in rows if row[2]==5)
        if rows[0][1]!=match[1]:
            switches.append((k,rows[0],match))
        f.text(3,y+9.5,k,8,INK,'Bold' if rows[0][1]!=match[1] else 'Regular')
        for j,(dt,name,cut,_) in enumerate(rows):
            x=84+29*j
            fg,bg=palette[cut] if name!='base' else (MUTED,GRAY)
            win=name==match[1]
            f.rect(x,y,26,13,bg,INK if win else None,1.1,1.5)
            f.text(x+13,y+9.4,'B' if name=='base' else labels[cut],8,fg,'Bold','middle')
        y+=14.9
    f.text(336,25,'Only suites with a changed winner',7.5,MUTED)
    for i,(key,(best,bname,*_),(tm,tag,*_)) in enumerate(switches):
        y=42+i*50
        diff=100*(tm/best-1)
        f.text(337,y,key,8.4,INK,'Bold')
        f.text(500,y,f'+{diff:.3f}%',8.7,RUST,'Bold','end')
        f.rect(337,y+5,162,5.5,GRAY)
        f.rect(337,y+5,max(.8,162*diff/8),5.5,RUST)
        f.text(337,y+22,bname+'  →  '+tag,7.8,MUTED)
    f.line(337,180,499,180,GRID,.7)
    for i,(s,name) in enumerate([('E','Atomic energy'),('F','Force'),('G','Gradient'),('S','6k digest'),('=','Match'),('B','Control')]):
        x=336+87*(i%2)
        y=188+15*(i//2)
        c,d=palette['EFGS='.index(s) if s!='=' else 5] if s!='B' else (MUTED,GRAY)
        f.rect(x,y,12,11,d)
        f.text(x+6,y+8.2,s,7.5,c,'Bold','middle')
        f.text(x+15,y+8.2,name,7.4)
    f.rect(336,234,11,8,WHITE,INK,.9,1)
    f.text(352,241,'Fastest retained implementation',7.6,INK)
    f.save()


def gram():
    f=Fig('clip-control',505,147,'Gram branch coverage on device and a separate paired CPU intervention on the clipping coefficient.')
    f.text(3,11,'(a)  S5000: restore step 500, then take one update',9.3,INK,'Bold')
    f.text(273,11,'(b)  CPU: isolate the clipping coefficient',9.3,INK,'Bold')
    f.line(264,2,264,143,GRID,.7)
    f.text(3,32,'Atom count',7.5,MUTED)
    logs_by_key=screen['gram_update_checks']
    for i,k in enumerate(['gram4','gram8','gram12']):
        y=39+22*i
        f.text(3,y+11.7,k,8.2,INK,'Bold')
        for j,r in enumerate(logs_by_key[k]):
            x=49+j*23
            if not i:
                f.text(x+10,32,r['n'],8,INK,'Bold','middle')
            diff=r['abs_max']
            assert diff['grad']==0
            if not r['enabled']:
                lit,fg,bg='–',MUTED,GRAY
            elif diff['p']>0:
                lit,fg,bg='Δ',WHITE,RUST
            else:
                lit,fg,bg='=',TEAL,LIGHT
            f.rect(x,y,20,18,bg,None,.5,1.5)
            f.text(x+10,y+12,lit,9,fg,'Bold','middle')
    for x,s,c in [(3,'=  Same weights',TEAL),(79,'Δ  Different weights',RUST),(168,'–  Branch inactive',MUTED)]:
        f.text(x,119,s,7.7,c,'Bold')
    f.text(3,138,'All raw gradients match the control on these frames.',8,MUTED)
    for i,(lab,color) in enumerate([('Active clipping',RUST),('Inactive clipping',BLUE)]):
        x=275+i*100
        f.rect(x,23,9,6,color)
        f.text(x+13,29,lab,7.5,INK)
    for i,(field,name) in enumerate([('different_norm_sq','Squared norm'),('different_clip','Clip coefficient'),('different_p','Updated weights')]):
        y=42+i*28
        f.text(273,y+10,name,8,INK)
        for j,(arm,color) in enumerate([('active',RUST),('inactive',BLUE)]):
            row=next(x for x in logs.splitlines() if x.startswith(arm+' {'))
            val=int(re.search("'"+field+"': ([0-9]+)",row)[1])
            yy=y+j*9
            f.rect(344,yy,132,6.3,GRAY)
            if val:f.rect(344,yy,132*val/576,6.3,color)
            f.text(496,yy+5.8,val,7.6,color,'Bold','end')
    f.text(273,138,'Number of unequal pairs out of 576 per condition.',8,MUTED)
    f.save()


def timing():
    f=Fig('timing',505,167,'Ag-Pd within-trajectory timing deltas and independent process throughput comparisons on S5000.')
    f.text(2,11,'(a)  Ag–Pd: marginal time saved per update',9.2,INK,'Bold')
    f.text(270,11,'(b)  Combined schedule: paired throughput',9.2,INK,'Bold')
    f.line(261,2,261,158,GRID,.65)
    base=groups['A08-align']
    delta=[a-b for a,b in zip(base['prime4']['windows'],base['prime4_lane']['windows'])]
    f.text(3,26,'prime4 − prime4_lane  (µs)',8,MUTED)
    t0=32
    y=lambda v: t0+(2.5-v)*20.5
    for a in (-2,-1,0,1,2):
        f.line(22,y(a),250,y(a),INK if a==0 else GRID,.75,a!=0)
        f.text(17,y(a)+2.8,a,7.6,MUTED,'Regular','end')
    for i,val in enumerate(delta):
        x=32+19*i
        col=TEAL if val>0 else RUST
        f.line(x,y(0),x,y(val),col,1.3)
        f.dot(x,y(val),2.45,col)
        f.text(x,146,i+1,7.5,MUTED,'Regular','middle')
    f.text(136,161,'Successive blocks of 500 updates',8,INK,'Regular','middle')
    f.dot(276,24,2,BLUE,WHITE)
    f.text(283,27,'Process pair',7.6,MUTED)
    f.rect(353,21,6,6,TEAL)
    f.text(363,27,'Geometric mean of ratios',7.6,MUTED)
    xx=lambda v:331+(v+.6)*24.3
    for x in (0,1,2,3,4,5):
        f.line(xx(x),35,xx(x),132,INK if not x else GRID,.75,bool(x))
        f.text(xx(x),146,str(x),7.5,MUTED,'Regular','middle')
    for i,record in enumerate(runs['paired_v15_v16_us']):
        vals=[]
        for j in (0,2):
            arm={a['build']:gm(a['us']) for a in record['records'][j:j+2]}
            vals.append(arm['V15']/arm['V16'])
        v=100*(gm(vals)-1)
        yy=45+i*25
        f.text(270,yy+2.6,record['task']+' · '+record['card'],7.8,INK,'Bold')
        for j,r in enumerate(vals):
            x=xx(100*(r-1))
            f.line(x,yy-5 if not j else yy+5,xx(v),yy,BLUE,.85)
            f.dot(x,yy-5 if not j else yy+5,2.15,BLUE,WHITE)
        f.rect(xx(v)-2.7,yy-2.7,5.4,5.4,TEAL)
        f.text(502,yy+2.7,f'+{v:.2f}%',7.6,TEAL,'Bold','end')
    f.text(413,161,'V16 relative to V15  (%)',8,INK,'Regular','middle')
    f.save()


def residuals():
    f=Fig('force-errors',248,161,'Force RMSE by validation atom count, dev5. Point labels give the number of frames.')
    k1,k2='prime4_lane','scalar_prep_lane'
    x=lambda n:28+(n-1)*29.4
    y=lambda v:126-v*4.52
    for v in (0,5,10,15,20):
        f.line(21,y(v),242,y(v),GRID,.7,True)
        f.text(16,y(v)+2.5,v,7.6,MUTED,'Regular','end')
    f.text(2,10,'Force RMSE (meV/Å)',8.5,INK,'Bold')
    for j,(name,clr,tag) in enumerate([(k1,TEAL,'Selected'),(k2,RUST,'Faster')]):
        xx=119+j*66
        if j==0:f.dot(xx,7,2.3,clr)
        else:f.rect(xx-2.6,4.4,5.2,5.2,clr)
        f.text(xx+6,10,tag,7.7,INK)
        for n in range(1,9):
            r=runs['a08'][name]['by_atoms'].get(str(n))
            if j==0:
                f.text(x(n),140,n,8,MUTED,'Regular','middle')
                f.text(x(n),24,str(r['frames']) if r else '–',7.7,MUTED,'Regular','middle')
            if not r: continue
            xx=x(n)+(-3 if j==0 else 3)
            f.line(xx,126,xx,y(r['F']),clr,1)
            if j==0:f.dot(xx,y(r['F']),2.4,clr)
            else:f.rect(xx-2.5,y(r['F'])-2.5,5,5,clr)
    f.text(0,24,'n',7.5,MUTED,'Italic')
    f.text(130,156,'Atoms per structure',8,INK,'Regular','middle')
    f.save()


if __name__=='__main__':
    for draw in (overview,mapping,ranking,gram,timing,residuals):
        draw()
