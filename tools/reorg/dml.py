#!/usr/bin/env python3
"""DrawingML authoring primitives for Reorg: alpha, gradients, effects, custom paths.

Coordinates are logical pixels on a 1280 by 720 canvas, as in the earlier
DrawingML film. Every visible mark is a native shape; nothing is rasterized here.
"""
import hashlib
import re
import zipfile
from xml.sax.saxutils import escape

W, H = 1280, 720
import os
# Keynote snaps font sizes to whole points on import, so the slide is authored oversize:
# at 6x a one-point step is under two percent of a small label (8x is finer but the PDFs grow with the square).
SCALE = int(os.environ.get('REORG_SLIDE_SCALE', '6'))
EMU = 9525 * SCALE
TXT = 75 * SCALE
PU = 100  # path units per logical pixel
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS = f'xmlns:a="{A}" xmlns:r="{R}" xmlns:p="{P}"'
EMPTY_TREE = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm>'
              '<a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')


def digest(data):
    return hashlib.sha256(data).hexdigest()


def clr(color, alpha=1.0):
    if alpha >= 0.9995:
        return f'<a:srgbClr val="{color}"/>'
    return f'<a:srgbClr val="{color}"><a:alpha val="{max(0, round(alpha * 100000))}"/></a:srgbClr>'


def solid(color, alpha=1.0):
    return f'<a:solidFill>{clr(color, alpha)}</a:solidFill>'


NOFILL = '<a:noFill/>'


def _stops(stops):
    return '<a:gsLst>' + ''.join(
        f'<a:gs pos="{round(p * 100000)}">{clr(c, al)}</a:gs>' for p, c, al in stops) + '</a:gsLst>'


def lin(stops, angle=90.0):
    """Linear gradient. stops: (position 0..1, hex, alpha). angle in degrees, 0 = left to right."""
    return f'<a:gradFill rotWithShape="1">{_stops(stops)}<a:lin ang="{round(angle * 60000) % 21600000}" scaled="0"/></a:gradFill>'


def rad(stops, cx=0.5, cy=0.5):
    """Radial gradient; stop 0 sits at the focus (cx, cy as fractions of the shape box)."""
    l, t = round(cx * 100000), round(cy * 100000)
    return (f'<a:gradFill rotWithShape="1">{_stops(stops)}<a:path path="circle">'
            f'<a:fillToRect l="{l}" t="{t}" r="{100000 - l}" b="{100000 - t}"/></a:path></a:gradFill>')


def ln(color=None, w=1.0, alpha=1.0, cap='flat', fill=None, join='round'):
    if color is None and fill is None:
        return '<a:ln><a:noFill/></a:ln>'
    j = {'round': '<a:round/>', 'miter': '<a:miter lim="800000"/>', 'bevel': '<a:bevel/>'}[join]
    return f'<a:ln w="{max(1, round(w * EMU))}" cap="{cap}">{fill or solid(color, alpha)}<a:prstDash val="solid"/>{j}</a:ln>'


def effects(glow=None, shadow=None, soft=None, blur=None):
    """glow=(radius px, hex, alpha); shadow=(blur px, dist px, dir deg, hex, alpha); soft=radius px."""
    out = ''
    if blur:
        out += f'<a:blur rad="{round(blur * EMU)}" grow="1"/>'
    if glow:
        out += f'<a:glow rad="{round(glow[0] * EMU)}">{clr(glow[1], glow[2])}</a:glow>'
    if shadow:
        b, d, ang, c, al = shadow
        out += (f'<a:outerShdw blurRad="{round(b * EMU)}" dist="{round(d * EMU)}" dir="{round(ang * 60000)}" '
                f'algn="ctr" rotWithShape="0">{clr(c, al)}</a:outerShdw>')
    if soft:
        out += f'<a:softEdge rad="{round(soft * EMU)}"/>'
    return f'<a:effectLst>{out}</a:effectLst>' if out else ''


class Slide:
    def __init__(self, bg='FFFFFF'):
        self.bg = bg
        self.shapes = []

    def __len__(self):
        return len(self.shapes)

    def _sp(self, props, name, text=''):
        n = len(self.shapes) + 2
        nm = f' name="{escape(name)}"' if name else ' name=""'
        self.shapes.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{n}"{nm}/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>{props}</p:spPr>{text}</p:sp>')

    def prst(self, x, y, w, h, fill=NOFILL, line=None, fx='', kind='rect', rot=0, name=''):
        r = f' rot="{round(rot * 60000)}"' if rot else ''
        self._sp(f'<a:xfrm{r}><a:off x="{round(x * EMU)}" y="{round(y * EMU)}"/><a:ext cx="{max(1, round(w * EMU))}" cy="{max(1, round(h * EMU))}"/></a:xfrm>'
                 f'<a:prstGeom prst="{kind}"><a:avLst/></a:prstGeom>{fill}{line or ln()}{fx}', name)

    def rect(self, x, y, w, h, fill=NOFILL, line=None, fx='', name=''):
        self.prst(x, y, w, h, fill, line, fx, 'rect', 0, name)

    def ellipse(self, cx, cy, rx, ry, fill=NOFILL, line=None, fx='', name=''):
        self.prst(cx - rx, cy - ry, 2 * rx, 2 * ry, fill, line, fx, 'ellipse', 0, name)

    def path(self, subpaths, fill=NOFILL, line=None, fx='', name='', closed=None):
        """subpaths: one point list, or a list of them. Points are (x, y); a 3-tuple of
        points inside a list is a cubic segment (c1, c2, end). Closed when filled unless told."""
        if subpaths and not isinstance(subpaths[0], list):
            subpaths = [subpaths]
        if closed is None:
            closed = fill != NOFILL
        xs, ys = [], []
        for sub in subpaths:
            for p in sub:
                for q in (p if isinstance(p[0], tuple) else (p,)):
                    xs.append(q[0]); ys.append(q[1])
        x0, y0 = min(xs), min(ys)
        bw, bh = max(max(xs) - x0, 0.01), max(max(ys) - y0, 0.01)
        f = lambda q: f'<a:pt x="{round((q[0] - x0) * PU)}" y="{round((q[1] - y0) * PU)}"/>'
        cmds = []
        for sub in subpaths:
            for i, p in enumerate(sub):
                if i == 0:
                    cmds.append(f'<a:moveTo>{f(p)}</a:moveTo>')
                elif isinstance(p[0], tuple):
                    cmds.append(f'<a:cubicBezTo>{f(p[0])}{f(p[1])}{f(p[2])}</a:cubicBezTo>')
                else:
                    cmds.append(f'<a:lnTo>{f(p)}</a:lnTo>')
            if closed:
                cmds.append('<a:close/>')
        self._sp(f'<a:xfrm><a:off x="{round(x0 * EMU)}" y="{round(y0 * EMU)}"/><a:ext cx="{max(1, round(bw * EMU))}" cy="{max(1, round(bh * EMU))}"/></a:xfrm>'
                 f'<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst>'
                 f'<a:path w="{max(1, round(bw * PU))}" h="{max(1, round(bh * PU))}" fill="{"none" if fill == NOFILL else "norm"}" stroke="{"1" if line else "0"}">'
                 f'{"".join(cmds)}</a:path></a:pathLst></a:custGeom>{fill}{line or ln()}{fx}', name)

    def text(self, value, x, y, w, h, size=18, color='000000', alpha=1.0, bold=False, italic=False,
             align='ctr', font='Arial', spacing=0, anchor='ctr', fx='', rot=0, name=''):
        paras = []
        sz = max(100, round(size * TXT))
        spc = f' spc="{round(spacing * TXT)}"' if spacing else ''
        for t in value.split('\n'):
            paras.append(f'<a:p><a:pPr algn="{align}"/><a:r><a:rPr lang="en-US" sz="{sz}" b="{int(bold)}" i="{int(italic)}"{spc}>'
                         f'{solid(color, alpha)}{fx}<a:latin typeface="{font}"/><a:ea typeface="{font}"/><a:cs typeface="{font}"/></a:rPr>'
                         f'<a:t>{escape(t)}</a:t></a:r><a:endParaRPr lang="en-US" sz="{sz}"/></a:p>')
        tx = f'<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="{anchor}"/><a:lstStyle/>{"".join(paras)}</p:txBody>'
        r = f' rot="{round(rot * 60000)}"' if rot else ''
        self._sp(f'<a:xfrm{r}><a:off x="{round(x * EMU)}" y="{round(y * EMU)}"/><a:ext cx="{round(w * EMU)}" cy="{round(h * EMU)}"/></a:xfrm>'
                 f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/>{ln()}', name, tx)

    def xml(self):
        return (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld {NS}><p:cSld><p:bg><p:bgPr>{solid(self.bg)}'
                f'<a:effectLst/></p:bgPr></p:bg><p:spTree>{EMPTY_TREE}{"".join(self.shapes)}</p:spTree></p:cSld>'
                f'<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>').encode()


def package(slides, target, template, title='Reorg', overwrite=False):
    """Write slide XML (bytes) into the native Keynote-exported package skeleton."""
    if target.exists() and not overwrite:
        raise FileExistsError(f'{target} exists; choose a new version')
    rel = lambda i: (f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                     f'<Relationship Id="rId1" Type="{R}/slideLayout" Target="../slideLayouts/slideLayout15.xml"/></Relationships>')
    with zipfile.ZipFile(template) as z:
        native = {n: z.read(n) for n in z.namelist() if not n.startswith('ppt/slides/')}
    assert not any(n.startswith('ppt/media/') for n in native)
    n = len(slides)
    pres = native['ppt/presentation.xml'].decode()
    ids = ''.join(f'<p:sldId id="{255 + i}" r:id="frame{i}"/>' for i in range(1, n + 1))
    pres = re.sub(r'<p:sldIdLst>.*?</p:sldIdLst>', f'<p:sldIdLst>{ids}</p:sldIdLst>', pres)
    pres = re.sub(r'<p:sldSz[^>]*/>', f'<p:sldSz cx="{W * EMU}" cy="{H * EMU}"/>', pres)
    native['ppt/presentation.xml'] = pres.encode()
    pr = native['ppt/_rels/presentation.xml.rels'].decode()
    pr = re.sub(r'<Relationship[^>]*Type="[^"]*/slide"[^>]*/>', '', pr)
    pr = pr.replace('</Relationships>', ''.join(
        f'<Relationship Id="frame{i}" Type="{R}/slide" Target="slides/slide{i}.xml"/>' for i in range(1, n + 1)) + '</Relationships>')
    native['ppt/_rels/presentation.xml.rels'] = pr.encode()
    ct = native['[Content_Types].xml'].decode()
    ct = re.sub(r'<Override PartName="/ppt/slides/[^"]*"[^>]*/>', '', ct)
    ct = ct.replace('</Types>', ''.join(
        f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
        for i in range(1, n + 1)) + '</Types>')
    native['[Content_Types].xml'] = ct.encode()
    if 'docProps/core.xml' in native:
        native['docProps/core.xml'] = (
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            f'xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>{escape(title)}</dc:title><dc:creator>TK-421</dc:creator></cp:coreProperties>').encode()
    for i, s in enumerate(slides, 1):
        native[f'ppt/slides/slide{i}.xml'] = s
        native[f'ppt/slides/_rels/slide{i}.xml.rels'] = rel(i).encode()
    target.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(target, 'w', zipfile.ZIP_DEFLATED) as z:
        for name, data in native.items():
            info = zipfile.ZipInfo(name, (2026, 12, 3, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(info, data)
    return {'path': str(target), 'sha256': digest(target.read_bytes()), 'slides': n, 'embeddedImages': 0}
