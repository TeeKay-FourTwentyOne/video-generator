"""Authored local trailer lettering. Original references and earlier overlays are preserved."""
from pathlib import Path
import math,random
from PIL import Image,ImageFont,ImageDraw,ImageFilter
W=Path('data/workspace/ah-humbug-v1');E=W/'edit/v2';E.mkdir(parents=True,exist_ok=True)
F=Path('/System/Library/Fonts/Supplemental')
def font(size,style='monster'):
 return ImageFont.truetype(str(F/('Phosphate.ttc' if style=='monster' else 'SignPainter.ttc' if style=='script' else 'Futura.ttc')),size,index=1 if style in ('monster','script') else 4)
def word(text,width,height,style='monster',tilt=0,seed=4):
 rng=random.Random(seed);f=font(240,style)
 if style=='script':
  box=f.getbbox(text);mask=Image.new('L',(box[2]-box[0]+40,box[3]-box[1]+40));ImageDraw.Draw(mask).text((20-box[0],20-box[1]),text,font=f,fill=255)
 else:
  letters=[]
  for c in text:
   if c==' ':letters.append(Image.new('L',(70,320)));continue
   bbox=f.getbbox(c);g=Image.new('L',(bbox[2]-bbox[0]+32,bbox[3]-bbox[1]+40));ImageDraw.Draw(g).text((16-bbox[0],20-bbox[1]),c,font=f,fill=255)
   if style=='monster':g=g.rotate(rng.uniform(-5,5),resample=Image.Resampling.BICUBIC,expand=True)
   letters.append(g)
  mask=Image.new('L',(sum(x.width-5 for x in letters)+20,360));x=10
  for c,g in zip(text,letters):mask.paste(g,(x,250 if c=='.' else 20+rng.randint(0,12)),g);x+=g.width-5
 box=mask.getbbox();mask=mask.crop(box).resize((width,height),Image.Resampling.LANCZOS)
 # Slight tapered optical distortion; type remains readable and deliberately uneven.
 if style=='monster':
  mask=mask.transform(mask.size,Image.Transform.AFFINE,(1,.04,-height*.02,0,1,0),Image.Resampling.BICUBIC)
 pad=40;layer=Image.new('RGBA',(width+pad*2,height+pad*2))
 stroke=mask.filter(ImageFilter.MaxFilter(13));black=Image.new('RGBA',mask.size,(0,0,0));black.putalpha(stroke)
 for off in range(19,0,-3):layer.alpha_composite(black,(pad+off,pad+off))
 layer.alpha_composite(black,(pad,pad));white=Image.new('RGBA',mask.size,(255,255,255));white.putalpha(mask);layer.alpha_composite(white,(pad,pad))
 return layer.rotate(tilt,resample=Image.Resampling.BICUBIC,expand=True)
def put(im,text,y,width,height,tilt=0,style='monster',x=540,seed=4):
 a=word(text,width,height,style,tilt,seed);im.alpha_composite(a,(round(x-a.width/2),round(y-a.height/2)))
def page(name,items,bg=None):
 im=bg or Image.new('RGBA',(1080,1920))
 for item in items:put(im,**item)
 im.save(E/(name+'.png'));return im
def item(text,y,w,h,**kw):return dict(text=text,y=y,width=w,height=h,**kw)
page('s01',[item('This',155,370,140,tilt=7,style='script',x=280),item('CHRISTMAS...',390,940,230,tilt=6)])
mask=Image.new('L',(1080,1920));ImageDraw.Draw(mask).rectangle((690,0,1080,800),fill=210);mask=mask.filter(ImageFilter.GaussianBlur(65));base=Image.new('RGBA',(1080,1920));base.putalpha(mask)
page('s02a',[item('IT CAME',150,690,130,tilt=3,style='bold'),item('FROM...',345,880,200,tilt=5)],base.copy())
page('s02b',[item('OLD MAN',1250,420,95,style='bold',x=330,tilt=4),item('SCROOGE’S',1420,910,205,tilt=4),item('COUNTING-HOUSE!',1640,990,150,tilt=3,style='bold')],base.copy())
page('s06a',[item('GOODWILL',190,890,170,tilt=3,style='bold'),item('TO',380,200,100,x=260,style='bold'),item('NONE!',585,930,300,tilt=8)])
page('s06b',[item('TERROR',245,940,320,tilt=7),item('TO ALL!',565,780,200,tilt=-4,style='bold')])
page('s08',[item('MUST',1410,320,95,style='bold',x=315,tilt=4),item('DESTROY',1565,920,200,tilt=5),item('CHRISTMAS!',1765,860,125,style='bold',tilt=3)])
page('s09',[item('NO',1500,260,130,style='bold',x=290,tilt=6),item('REFUNDS!',1680,880,210,tilt=7)])
im=Image.new('RGBA',(1080,1920),(6,6,6,255));d=ImageDraw.Draw(im)
# Sharp unequal rays suggest an optical explosion, with a dark center for the title.
for i in range(28):
 a=i*2*math.pi/28+.07;inner=490+(i%4)*22;outer=1600
 x,y=540+math.cos(a)*inner,930+math.sin(a)*inner
 d.polygon([(x,y),(540+math.cos(a-.009)*outer,930+math.sin(a-.009)*outer),(540+math.cos(a+.009)*outer,930+math.sin(a+.009)*outer)],fill=(105,105,105,255))
page('title',[item('AAH!',620,820,390,tilt=7,seed=14),item('HUMBUG!',1070,970,340,tilt=-5,seed=13),item('A MONSTER',1460,470,95,style='bold',tilt=3),item('OF A CHRISTMAS!',1600,880,140,style='bold',tilt=3)],im)
print('Created v2 lettering assets.')
