#!/usr/bin/env python3
"""Author every film image as native DrawingML, using only the standard library."""
import argparse
import hashlib
import json
import math
import re
from pathlib import Path
import zipfile
from xml.etree import ElementTree as ET
from xml.sax.saxutils import escape

W, H, FPS, FRAMES = 1280, 720, 24, 1248
EMU = 9525
A = 'http://schemas.openxmlformats.org/drawingml/2006/main'
P = 'http://schemas.openxmlformats.org/presentationml/2006/main'
R = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
NS = f'xmlns:a="{A}" xmlns:r="{R}" xmlns:p="{P}"'
GREEN, INK, MUTED, BLUE, LIGHT = '07854B', '253746', '737D84', '7E91A0', 'E7EBEE'
EMPTY_TREE = '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fill(color):
    return f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill>' if color else '<a:noFill/>'


def stroke(color, width=1):
    if not color:
        return '<a:ln><a:noFill/></a:ln>'
    return f'<a:ln w="{round(width * EMU)}" cap="flat">{fill(color)}<a:prstDash val="solid"/><a:round/></a:ln>'


class Slide:
    def __init__(self):
        self.shapes = []

    def shape(self, properties, name, text=''):
        number = len(self.shapes) + 2
        self.shapes.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{number}" name="{escape(name)}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>{properties}</p:spPr>{text}</p:sp>')

    def rect(self, x, y, w, h, color=None, line=None, lw=1, name='Rectangle', ellipse=False):
        props = f'<a:xfrm><a:off x="{round(x*EMU)}" y="{round(y*EMU)}"/><a:ext cx="{round(w*EMU)}" cy="{round(h*EMU)}"/></a:xfrm><a:prstGeom prst="{"ellipse" if ellipse else "rect"}"><a:avLst/></a:prstGeom>{fill(color)}{stroke(line,lw)}'
        self.shape(props, name)

    def path(self, points, color=None, line=None, lw=1, close=False, name='Custom path'):
        commands = ''.join(f'<a:{"moveTo" if i == 0 else "lnTo"}><a:pt x="{round(x*1000)}" y="{round(y*1000)}"/></a:{"moveTo" if i == 0 else "lnTo"}>' for i, (x,y) in enumerate(points))
        if close:
            commands += '<a:close/>'
        props = f'<a:xfrm><a:off x="0" y="0"/><a:ext cx="{W*EMU}" cy="{H*EMU}"/></a:xfrm><a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst><a:path w="{W*1000}" h="{H*1000}" fill="{"norm" if color else "none"}" stroke="{"1" if line else "0"}">{commands}</a:path></a:pathLst></a:custGeom>{fill(color)}{stroke(line,lw)}'
        self.shape(props, name)

    def text(self, value, x, y, w, h, size=24, color=INK, bold=False, align='l', name='Text'):
        paragraphs = []
        for text in value.split('\n'):
            paragraphs.append(f'<a:p><a:pPr algn="{align}"/><a:r><a:rPr lang="en-US" sz="{round(size*75)}" b="{int(bold)}">{fill(color)}<a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:rPr><a:t>{escape(text)}</a:t></a:r><a:endParaRPr lang="en-US" sz="{round(size*75)}"/></a:p>')
        tx = '<p:txBody><a:bodyPr wrap="none" lIns="0" tIns="0" rIns="0" bIns="0" anchor="ctr"/><a:lstStyle/>' + ''.join(paragraphs) + '</p:txBody>'
        props = f'<a:xfrm><a:off x="{round(x*EMU)}" y="{round(y*EMU)}"/><a:ext cx="{round(w*EMU)}" cy="{round(h*EMU)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/>{stroke(None)}'
        self.shape(props, name, tx)

    def xml(self):
        return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:sld {NS}><p:cSld><p:bg><p:bgPr>{fill("FFFFFF")}<a:effectLst/></p:bgPr></p:bg><p:spTree>{EMPTY_TREE}{"".join(self.shapes)}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>'.encode()


def footer(s, number):
    s.path([(70,674),(1210,674)], line='D8DDE1', name='Footer rule')
    s.text('OPERATIONS  /  QUARTERLY REVIEW', 70,682,800,16,11,MUTED)
    s.text(str(number),1170,680,40,20,12,MUTED,align='r',name='Slide number')


def heading(s, title, subtitle, number):
    s.rect(70,70,7,60,BLUE,name='Template accent')
    s.text(title,97,65,1110,52,37,INK,name='Title')
    s.text(subtitle,99,119,1090,30,17,MUTED,name='Subtitle')
    footer(s,number)


def door(s, x, floor, size=1):
    # The entering figure's center reaches x; the doorway is wider than the silhouette.
    s.rect(x-19*size,floor-88*size,57*size,88*size,None,GREEN,4*size,name='Exit doorway')
    s.text('EXIT',x-28*size,floor-114*size,76*size,21*size,15*size,GREEN,True,'ctr','Exit label')
    s.path([(x-63*size,floor-45*size),(x-35*size,floor-45*size)],line=GREEN,lw=4*size,name='Exit arrow shaft')
    s.path([(x-43*size,floor-54*size),(x-34*size,floor-45*size),(x-43*size,floor-36*size)],line=GREEN,lw=4*size,name='Exit arrow head')


def figure(s, x, floor, phase=0, direction=1, jump=False, visible=True):
    if not visible:
        return
    # Five joint chains plus a separate round head preserve the exit-sign silhouette.
    p = phase * math.tau
    swing = math.cos(p)
    lift = max(0,math.sin(p))
    lean = 7 if jump else 3
    def pts(values):
        return [(x + direction*dx, floor+dy) for dx,dy in values]
    if jump:
        back_leg=[(-6,-32),(-25,-21),(-40,-27)]
        front_leg=[(-6,-32),(14,-29),(32,-11)]
        front_arm=[(3+lean,-54),(21,-57),(30,-67)]
    else:
        back_leg=[(-6,-32),(-10-15*swing,-17),(1-35*swing,-3-12*lift)]
        front_leg=[(-6,-32),(2+12*swing,-18),(4+25*swing,-2)]
        front_arm=[(3+lean,-54),(18+5*swing,-47),(25+2*swing,-60)]
    s.path(pts([(-1+lean,-51),(-21,-51),(-31,-39)]),line=GREEN,lw=10,name='Figure rear arm')
    s.path(pts(back_leg),line=GREEN,lw=11,name='Figure rear leg')
    s.path(pts(front_leg),line=GREEN,lw=11,name='Figure front leg')
    s.path(pts([(3+lean,-53),(-7,-32)]),line=GREEN,lw=17,name='Figure torso')
    s.path(pts(front_arm),line=GREEN,lw=10,name='Figure front arm')
    hx=x+direction*(11+lean)
    s.rect(hx-9,floor-81,18,18,GREEN,name='Figure head',ellipse=True)


def background(scene):
    s=Slide()
    if scene=='cover':
        s.text('QUARTERLY BUSINESS REVIEW',96,181,730,28,16,MUTED)
        s.text('Please Advance\nto the Next Slide',92,235,760,151,57,INK,name='Title')
        s.rect(96,421,92,4,BLUE)
        s.text('Operations update',96,444,600,34,23,MUTED)
        door(s,1140,260)
        footer(s,1)
    elif scene=='org':
        heading(s,'Reporting structure','Accountability across the organization',2)
        # A corporate cascade of reporting connectors doubles as stairs.
        levels=[(990,260,'Executive team'),(840,335,'Operations'),(690,410,'Delivery'),(540,485,'Implementation'),(390,560,'Support')]
        for i,(x,y,label) in enumerate(levels):
            if i<4:
                nx,ny,_=levels[i+1]
                s.path([(x+35,y),(nx,y),(nx,ny)],line='9CA8B1',lw=3,name='Reporting line')
            s.rect(x+30,y-26,172,52,'F3F5F6','B8C1C8',1,name='Organization box')
            s.text(label,x+40,y-22,152,44,17,INK,False,'ctr','Organization label')
        s.text('Roles and responsibilities remain consistent.',96,605,900,30,17,MUTED)
    elif scene=='revenue':
        heading(s,'Quarterly revenue','Performance by quarter',3)
        for yy,label in [(600,'0'),(560,'20'),(485,'40'),(410,'60'),(335,'80'),(260,'100')]:
            s.path([(256,yy),(1100,yy)],line='E4E8EB',lw=1,name='Chart grid')
            s.text(label,198,yy-12,43,24,15,MUTED,align='r')
        s.text('Index',199,204,90,24,14,MUTED)
        for i,(x,top) in enumerate([(390,560),(540,485),(690,410),(840,335),(990,260)]):
            s.rect(x-56,top,113,600-top,BLUE,name=f'Revenue bar {i}')
            s.text(['Base','Q1','Q2','Q3','Q4'][i],x-55,611,110,28,17,MUTED,align='ctr')
        s.path([(256,600),(1100,600)],line='8997A2',lw=2,name='Chart baseline')
        door(s,1140,260)
    elif scene=='actuals':
        heading(s,'Year-over-year comparison','Current performance and prior year actuals',4)
        for yy,label in [(245,'100'),(335,'75'),(425,'50'),(515,'25')]:
            s.path([(200,yy),(1160,yy)],line='E6EAED',name='Chart grid')
            s.text(label,135,yy-12,48,24,15,MUTED,align='r')
        for i,(x,top) in enumerate([(300,380),(540,310),(810,410),(1050,290)]):
            s.rect(x-78,top,156,550-top,BLUE,name=f'Comparison bar {i}')
        s.rect(200,550,960,111,'F1F3F4',name='Chart basement')
        s.path([(200,550),(1160,550)],line='8997A2',lw=3,name='Baseline above basement')
        s.text('Prior Year Actuals',220,558,450,28,21,MUTED,name='Prior Year Actuals label')
    elif scene=='questions':
        s.text('Questions?',94,221,900,110,76,INK,name='Title')
        s.text('Thank you.',100,347,600,37,23,MUTED)
        s.path([(570,575),(1040,575)],line='D1D8DD',lw=2,name='Questions floor')
        door(s,960,575)
        footer(s,5)
    else:
        raise ValueError(scene)
    return s


# Integer-frame click impulses; each owns one brief stride, followed by a hold.
MOVES=[
    (120,12,(990,260),(840,335),-1,False,'S02'),
    (180,12,(840,335),(690,410),-1,False,'S02'),
    (240,12,(690,410),(540,485),-1,False,'S02'),
    (288,12,(540,485),(390,560),-1,False,'S02'),
    (336,12,(390,560),(540,485),1,True,'S03'),
    (384,12,(540,485),(690,410),1,True,'S03'),
    (432,12,(690,410),(840,335),1,True,'S03'),
    (480,12,(840,335),(990,260),1,True,'S03'),
    (540,18,(990,260),(1140,260),1,True,'S03'),
    # The early next-slide click interrupts the jump above at frame 552.
    (552,14,(1090,226),(1140,650),1,True,'S04'),
    (624,12,(1140,650),(990,650),-1,False,'S04'),
    (684,12,(990,650),(840,650),-1,False,'S04'),
    (744,12,(840,650),(660,575),-1,False,'S05'),
    (1068,16,(660,575),(810,410),1,True,'S06'),
    (1140,16,(810,410),(960,575),1,True,'S07'),
]
SEGMENTS=[('S01','The ordinary opening',0,120),('S02','Reporting structure',120,216),('S03','Quarterly revenue',336,216),('S04','Prior Year Actuals',552,192),('S05','Questions?',744,324),('S06','Could you go back one?',1068,72),('S07','The return click',1140,108)]


def scene_at(f):
    return 'cover' if f<120 else 'org' if f<336 else 'revenue' if f<552 else 'actuals' if f<744 else 'questions' if f<1068 else 'actuals' if f<1140 else 'questions'


def pose_at(f):
    x,y,phase,direction,jump=990,260,0,1,False
    active=None
    for move in MOVES:
        start=move[0]
        if f<start:
            break
        active=move
    if active:
        start,length,(x0,y0),(x1,y1),direction,jump,shot=active
        u=min(1,max(0,(f-start)/length))
        x=x0+(x1-x0)*u
        y=y0+(y1-y0)*u
        if start!=552:
            y-= (42 if jump else 13)*math.sin(math.pi*u)
        phase=u if u<1 else 0
        jump=jump and u<1
        if start==744 and u>=.83:
            direction=1
    return x,y,phase,direction,jump,f<1156


def rels(entries):
    body=''.join(f'<Relationship Id="{rid}" Type="{R}/{typ}" Target="{target}"/>' for rid,typ,target in entries)
    return f'<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">{body}</Relationships>'


def package(slides, target, template=None):
    parts={}
    types=[('presentation.xml','presentation.main'),('slideMasters/slideMaster1.xml','slideMaster'),('slideLayouts/slideLayout1.xml','slideLayout')]
    types += [(f'slides/slide{i}.xml','slide') for i in range(1,len(slides)+1)]
    override=''.join(f'<Override PartName="/ppt/{name}" ContentType="application/vnd.openxmlformats-officedocument.presentationml.{typ}+xml"/>' for name,typ in types)
    parts['[Content_Types].xml']=f'<?xml version="1.0"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>{override}<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/></Types>'
    parts['_rels/.rels']=rels([('rId1','officeDocument','ppt/presentation.xml')])
    sids=''.join(f'<p:sldId id="{255+i}" r:id="slide{i}"/>' for i in range(1,len(slides)+1))
    parts['ppt/presentation.xml']=f'<?xml version="1.0"?><p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="master"/></p:sldMasterIdLst><p:sldIdLst>{sids}</p:sldIdLst><p:sldSz cx="{W*EMU}" cy="{H*EMU}" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>'
    parts['ppt/_rels/presentation.xml.rels']=rels([('master','slideMaster','slideMasters/slideMaster1.xml')]+[(f'slide{i}','slide',f'slides/slide{i}.xml') for i in range(1,len(slides)+1)])
    color_map='<p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" tx1="dk1" tx2="dk2"/>'
    parts['ppt/slideMasters/slideMaster1.xml']=f'<p:sldMaster {NS}><p:cSld name="Plain corporate"><p:spTree>{EMPTY_TREE}</p:spTree></p:cSld>{color_map}<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="layout"/></p:sldLayoutIdLst><p:txStyles><p:titleStyle/><p:bodyStyle/><p:otherStyle/></p:txStyles></p:sldMaster>'
    parts['ppt/slideMasters/_rels/slideMaster1.xml.rels']=rels([('layout','slideLayout','../slideLayouts/slideLayout1.xml'),('theme','theme','../theme/theme1.xml')])
    parts['ppt/slideLayouts/slideLayout1.xml']=f'<p:sldLayout {NS} type="blank" preserve="1"><p:cSld name="Blank"><p:spTree>{EMPTY_TREE}</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
    parts['ppt/slideLayouts/_rels/slideLayout1.xml.rels']=rels([('master','slideMaster','../slideMasters/slideMaster1.xml')])
    colors={'dk1':INK,'lt1':'FFFFFF','dk2':MUTED,'lt2':'F1F3F4','accent1':BLUE,'accent2':GREEN,'accent3':'A4B0B9','accent4':'C4CDD4','accent5':'506675','accent6':'8997A2','hlink':'07854B','folHlink':'07854B'}
    cs=''.join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k,v in colors.items())
    font=''.join(f'<a:{kind}Font><a:latin typeface="Arial"/><a:ea typeface="Arial"/><a:cs typeface="Arial"/></a:{kind}Font>' for kind in ['major','minor'])
    parts['ppt/theme/theme1.xml']=f'<a:theme xmlns:a="{A}" name="Ordinary"><a:themeElements><a:clrScheme name="Ordinary">{cs}</a:clrScheme><a:fontScheme name="Arial">{font}</a:fontScheme><a:fmtScheme name="Plain"><a:fillStyleLst>{fill(BLUE)*3}</a:fillStyleLst><a:lnStyleLst>{stroke(BLUE)*3}</a:lnStyleLst><a:effectStyleLst>{"<a:effectStyle><a:effectLst/></a:effectStyle>"*3}</a:effectStyleLst><a:bgFillStyleLst>{fill("FFFFFF")*3}</a:bgFillStyleLst></a:fmtScheme></a:themeElements></a:theme>'
    for i,slide in enumerate(slides,1):
        parts[f'ppt/slides/slide{i}.xml']=slide
        parts[f'ppt/slides/_rels/slide{i}.xml.rels']=rels([('layout','slideLayout','../slideLayouts/slideLayout1.xml')])
    if template:
        # Use the renderer's package skeleton for cross-application interoperability.
        # Every visible slide is still the original authored DrawingML above.
        with zipfile.ZipFile(template) as z:
            native={n:z.read(n) for n in z.namelist() if not n.startswith('ppt/slides/')}
        assert not any(n.startswith('ppt/media/') for n in native)
        pres=native['ppt/presentation.xml'].decode()
        ids=''.join(f'<p:sldId id="{255+i}" r:id="frame{i}"/>' for i in range(1,len(slides)+1))
        pres=re.sub(r'<p:sldIdLst>.*?</p:sldIdLst>',f'<p:sldIdLst>{ids}</p:sldIdLst>',pres)
        pres=re.sub(r'<p:sldSz[^>]*/>',f'<p:sldSz cx="{W*EMU}" cy="{H*EMU}"/>',pres)
        native['ppt/presentation.xml']=pres.encode()
        pr=native['ppt/_rels/presentation.xml.rels'].decode()
        pr=re.sub(r'<Relationship[^>]*Type="[^"]*/slide"[^>]*/>','',pr)
        added=''.join(f'<Relationship Id="frame{i}" Type="{R}/slide" Target="slides/slide{i}.xml"/>' for i in range(1,len(slides)+1))
        native['ppt/_rels/presentation.xml.rels']=pr.replace('</Relationships>',added+'</Relationships>').encode()
        ct=native['[Content_Types].xml'].decode()
        ct=re.sub(r'<Override PartName="/ppt/slides/[^"]*"[^>]*/>','',ct)
        added=''.join(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>' for i in range(1,len(slides)+1))
        native['[Content_Types].xml']=ct.replace('</Types>',added+'</Types>').encode()
        if 'docProps/core.xml' in native:
            native['docProps/core.xml']=b'<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:title>Please Advance to the Next Slide</dc:title><dc:creator>TK-421</dc:creator></cp:coreProperties>'
        for i,slide in enumerate(slides,1):
            native[f'ppt/slides/slide{i}.xml']=slide
            native[f'ppt/slides/_rels/slide{i}.xml.rels']=rels([('layout','slideLayout','../slideLayouts/slideLayout15.xml')])
        parts=native
    target.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(target,'w',zipfile.ZIP_DEFLATED) as z:
        for name,data in parts.items():
            if isinstance(data,str): data=data.encode()
            ET.fromstring(data)
            info=zipfile.ZipInfo(name,(2026,12,3,0,0,0))
            info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,data)
    return {'path':target.name,'sha256':digest(target.read_bytes()),'slides':len(slides),'parts':len(parts),'embeddedImages':0,'xmlWellFormed':True}


def build(root, audition=False, version='v2', template=None):
    target=root/'sources'/(('audition-' if audition else 'picture-')+version)
    if (target/'drawingml.pptx').exists():
        raise FileExistsError('Preserve prior sources; choose a new version')
    target.mkdir(parents=True,exist_ok=True)
    times=[0,200,500,600,900,1076,1160] if audition else range(FRAMES)
    slides, hashes, mapping=[],{},[]
    for f in times:
        slide=background(scene_at(f))
        figure(slide,*pose_at(f))
        xml=slide.xml()
        h=digest(xml)
        if h not in hashes:
            slides.append(xml)
            hashes[h]=len(slides)
        mapping.append({'frame':f,'slide':hashes[h],'xmlSha256':h,'scene':scene_at(f)})
    receipt=package(slides,target/'drawingml.pptx',template)
    (target/'xml').mkdir(exist_ok=True)
    for i,data in enumerate(slides,1):
        (target/'xml'/f'slide{i:04}.xml').write_bytes(data)
    timeline={'schemaVersion':1,'fps':FPS,'frames':FRAMES,'width':1920,'height':1080,'logicalWidth':W,'logicalHeight':H,'images':mapping,'clicks':[{'frame':m[0],'durationFrames':m[1],'from':m[2],'to':m[3],'shot':m[6]} for m in MOVES], 'segments':[{'shotId':s,'label':label,'frame':f,'frames':n} for s,label,f,n in SEGMENTS]}
    (target/'timeline.json').write_text(json.dumps(timeline,indent=2)+'\n')
    receipt.update({'builderSha256':digest(Path(__file__).read_bytes()),'timelineSha256':digest((target/'timeline.json').read_bytes()),'drawingMLNamespace':A,'renderStatus':'pending','artisticApproval':'pending'})
    (target/'source-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    (target/'builder.py').write_bytes(Path(__file__).read_bytes())
    print(json.dumps(receipt,indent=2))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('workspace',type=Path)
    ap.add_argument('--audition',action='store_true')
    ap.add_argument('--version',default='v2')
    ap.add_argument('--template',type=Path)
    args=ap.parse_args()
    build(args.workspace,args.audition,args.version,args.template)
