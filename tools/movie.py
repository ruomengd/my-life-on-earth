"""Render a Chinese landscape MP4 locally from a Skill replay."""
import argparse,base64,io,json,math,os,random,re,subprocess
from pathlib import Path
import numpy as np
from babel import Locale
regions=Locale.parse("zh_Hans").territories
from PIL import Image,ImageDraw,ImageFont,ImageOps
from imageio_ffmpeg import get_ffmpeg_exe

root=Path(__file__).resolve().parents[1]
os.umask(0o077)
cli=argparse.ArgumentParser()
cli.add_argument('html',type=Path)
cli.add_argument('output',type=Path)
cli.add_argument('--private',action='store_true',help='Embed notes and memories')
cli.add_argument('--font',default='/System/Library/Fonts/STHeiti Light.ttc')
cli.add_argument('--overview',help='18 reviewed page numbers, starting at 1, comma separated. Omits labels, pins and notes by default.')
cli.add_argument('--public-captions',type=Path,help='Include date, city and reviewed captions from a JSON array of 18 strings with --overview')
args=cli.parse_args()
if args.public_captions and not args.overview:cli.error('Use --public-captions with --overview')
captions={}

if args.private and args.overview:cli.error('Overview omits private notes')
if args.output.exists():cli.error('Choose a new output path')
s=args.html.read_text()
def data(key):
    tag='const '+key+'='
    return json.JSONDecoder().raw_decode(s.split(tag,1)[1])[0] if tag in s else {}
album,rows=data('album'),data('rows')
notes,moments=data('pageNotes'),data('moments')
year=re.search(r'Date.UTC\((\d{4}),0,1\)',s)[1]
pages=[(i,j,x) for i,g in enumerate(album) for j,x in enumerate(g) if x[1]]
if args.overview:
    ids=[int(i)-1 for i in args.overview.split(',')]
    if len(ids)!=18 or min(ids)<0 or max(ids)>=len(pages) or sorted(set(ids))!=ids:cli.error('Select 18 distinct pages in chronological order')
    pages=[pages[k] for k in ids]
    if args.public_captions:
        lines=json.loads(args.public_captions.read_text())
        if not isinstance(lines,list) or len(lines)!=18 or not all(isinstance(v,str) and 0<len(v)<=42 and '\n' not in v for v in lines):cli.error('Expected 18 short reviewed captions')
        captions={(i,j):line for (i,j,_),line in zip(pages,lines)}
dates={x[0] for i,j,x in pages}
art=Image.open(root/'assets/companions.png').convert('RGBA')
coast=np.array(Image.open(root/'work/coast.png'))
from PIL import ImageFilter
from functools import lru_cache
rng=random.Random(3)
rand=np.random.default_rng(41)
def wash(w,h):
    out=np.zeros((h,w),dtype=np.float32)
    for f,gain in [(14,.47),(39,.26),(115,.16),(330,.11)]:
        grid=rand.random((f//2,f),dtype=np.float32)
        out+=np.asarray(Image.fromarray(grid).resize((w,h),Image.Resampling.BICUBIC))*gain
    return out
y,x=np.mgrid[0:720,0:1280]
t=np.clip((y*.9+x*.16)/740,0,1)[:,:,None]
pixels=(1-t)*[30,48,83]+t*[119,116,149]
for cx,cy,w,h,rgb in [(820,350,590,380,[133,167,178]),(80,800,820,470,[208,137,130])]:
    a=np.clip(1-np.hypot((x-cx)/w,(y-cy)/h),0,1)[:,:,None]
    pixels=pixels*(1-a)+a*rgb
noise=(wash(1280,720)-.5)*62+rand.normal(0,3,(720,1280))
bg=Image.fromarray(np.clip(pixels+noise[:,:,None],0,255).astype('uint8'))
d=ImageDraw.Draw(bg)
for _ in range(170):
    x,y=rng.randrange(1280),rng.randrange(720)
    d.ellipse((x,y,x+1,y+1),rng.choice(['#f9d99f','#fff2d0','#a5afb9']))
for x,y,r in [(44,256,8),(334,65,11),(1180,169,12),(1080,637,9),(85,660,6),(431,496,7)]:
    d.polygon([(x-r,y),(x-2,y-2),(x,y-r*1.5),(x+2,y-2),(x+r,y),(x+2,y+2),(x,y+r*1.5),(x-2,y+2)],'#ffe6a1')
moon=Image.new('L',(100,100));pen=ImageDraw.Draw(moon)
pen.ellipse((6,6,94,94),255);pen.ellipse((25,-8,105,74),0)
bg.paste('#ffe29a',(1105,38,1205,138),moon)
cream='#fff1ce'
def text(im,y,msg,size,color=cream,font=None,x=640,width=659):
    pen=ImageDraw.Draw(im)
    while True:
        f=ImageFont.truetype(str(font or args.font),size)
        if pen.textlength(msg,f)<=width or size<=15:break
        size-=1
    pen.text((x,y),msg,font=f,anchor='mm',fill=color)
def friends(im,pose,x,y,n):
    k=['wave','picnic','look','night'].index(pose) if pose in ['wave','picnic','look','night'] else 0
    a,b=k%2*627,k//2*627
    pic=art.crop((a,b,a+627,b+627)).resize((n,n),Image.Resampling.LANCZOS)
    im.paste(pic,(x-n//2,y-n//2),pic)
script=root/'work/caveat.ttf'
@lru_cache(maxsize=2)
def surface(r):
    y,x=np.mgrid[r:-r:-1,-r:r]/r
    z=np.sqrt(np.maximum(0,1-x*x-y*y))
    grain=wash(2*r,2*r)+rand.normal(0,.044,z.shape)
    light=.89+.13*(-.52*x+.7*y+.65*z)
    def paint(one,two):
        col=np.array(one)+(np.array(two)-one)*grain[:,:,None]
        return np.clip(col*light[:,:,None]+[19,11,5]+36*(1-z[:,:,None])**3,0,255).astype('uint8')
    return x,y,z,paint([30,74,130],[135,206,214]),paint([112,167,126],[255,226,141]),Image.fromarray(((x*x+y*y<=1)*255).astype('uint8'))
@lru_cache(maxsize=3)
def world(i,r):
    lat,lon=np.radians(rows[i][1:3])
    x,y,z,sea,land,mask=surface(r)
    a=np.arcsin(np.clip(y*np.cos(lat)+z*np.sin(lat),-1,1))
    b=lon+np.arctan2(x,z*np.cos(lat)-y*np.sin(lat))
    m=coast[np.clip(((.5-a/np.pi)*2048).astype(int),0,2047),((.5+b/(2*np.pi))*4096).astype(int)%4096]
    result=Image.fromarray(np.where((m<128)[:,:,None],land,sea))
    result.paste('#fbe9b2',(0,0,2*r,2*r),Image.fromarray(m).filter(ImageFilter.FIND_EDGES).point(lambda p:p//2))
    return result,mask
def globe(im,i,r):
    ball,mask=world(i,r)
    im.paste(ball,(776-r,324-r),mask)
    pen=ImageDraw.Draw(im)
    for a in range(-34,180,3):
        pen.arc((776-r-4,320-r,780+r,328+r),a,a+1,fill='#ffedc4',width=1)
def paste(im,p,cx,cy,angle):
    p=p.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    xy=(cx-p.width//2,cy-p.height//2)
    alpha=p.getchannel('A')
    shade=alpha.filter(ImageFilter.GaussianBlur(6)).point(lambda x:x//4)
    im.paste('#142442',(xy[0]+3,xy[1]+8,xy[0]+3+p.width,xy[1]+8+p.height),shade)
    im.paste(p,xy,alpha)
def sticker(im,msg,x,y,w,color,angle,limit):
    cut=len(msg) if len(msg)<=limit else (len(msg)+1)//2
    if cut<len(msg) and msg[cut] in "，。？！、":cut+=1
    lines=[msg[:cut]]+([msg[cut:]] if cut<len(msg) else [])
    p=Image.new('RGBA',(w,40+len(lines)*36))
    pen=ImageDraw.Draw(p);pen.rectangle((0,10,w,p.height-1),color)
    pen.rectangle((w//2-42,0,w//2+42,21),'#f9e5aac9')
    for n,line in enumerate(lines):text(p,42+36*n,line,26,'#293e4b',x=w//2,width=w-28)
    paste(im,p,x,y,angle)
def brand(im):
    text(im,51,year,31,cream,script,x=118)
    text(im,109,'My Life',72,'#fff9e7',script,x=148)
    text(im,172,'on Earth',72,'#ffe0a2',script,x=189)
    ImageDraw.Draw(im).arc((71,201,308,234),181,337,fill='#e0c79b')
def cover(end):
    im=bg.copy();globe(im,pages[-1 if end else 0][0],253);brand(im)
    friends(im,'night' if end else 'wave',275,343,223)
    if end and not args.overview:
        text(im,514,f'{len(dates)} 个日子    {len(set((r[4],r[6]) for r in rows))} 座城市',31,x=245)
        text(im,563,f'{sum(len(x[1]) for i,j,x in pages)} 张照片',33,x=245)
    else:text(im,528,'明年，记得也拍给我看。' if end else '这一年，收进了相册。',32,x=244)
    return im
def page(i,j,x):
    import datetime
    im=bg.copy();globe(im,i,417);brand(im)
    friends(im,x[4],255,276,150)
    day=datetime.datetime.strptime(year+' '+x[0],'%Y %b %d')
    if not args.overview or captions:
        text(im,380,day.strftime('%m 月 %d 日'),24,x=125)
        text(im,433,rows[i][5] or rows[i][4],44,'#fffaf0',x=190,width=315)
        text(im,480,regions.get(rows[i][6],rows[i][6]),26,x=190,width=310)
    note=notes.get(f'{i}:{j}',[x[2]])[0] if args.private else captions.get((i,j),'')
    if note:sticker(im,note,205,584,320,'#fee4a6',4,11)
    mem=moments.get(day.date().isoformat()) if args.private else None
    if mem:
        label=dict(D='当天',W='那几天',M='那个月',S='那一季',Y='这一年')[mem[0]]
        sticker(im,label+'  /  '+mem[1],902,590,613,'#dcefe1',-1.5,22)
    pics=[Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB') for u in x[1]]
    widths=[min(372 if p.width>=p.height else 232,295*p.width/p.height+18) for p in pics]
    if len(pics)==1:widths=[588]
    ratio=min(1,800/sum(widths))
    left=781-sum(widths)*ratio/2
    for k,(photo,w) in enumerate(zip(pics,widths)):
        w=int(w*ratio)
        photo=ImageOps.contain(photo,(w-18,335 if len(pics)==1 else 280),Image.Resampling.LANCZOS)
        frame=Image.new('RGBA',(photo.width+18,photo.height+39))
        pen=ImageDraw.Draw(frame);pen.rectangle((0,10,frame.width,frame.height),fill='#fff5db')
        frame.paste(photo,(9,19))
        pen.rectangle((int(frame.width*.32),0,int(frame.width*.68),23),'#eacd92d9')
        cx=round(left+w/2);left+=w
        paste(im,frame,cx,296 if len(pics)==1 else [311,280,314][k],4 if len(pics)==1 else [8,-3,-10][k])
    return im
duration=60 if args.overview else 4+len(pages)*5+5
cmd=[get_ffmpeg_exe(),'-loglevel','error','-n','-f','mjpeg','-framerate','8','-i','pipe:0','-stream_loop','-1','-i',str(root/'assets/Cloud-Waltz.mp3'),'-t',str(duration),'-af',f'volume=0.45,afade=t=out:st={duration-4}:d=4','-c:a','aac','-b:a','128k','-map_metadata','-1','-vf','fps=24','-c:v','libx264','-preset','superfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(args.output)]
def jpeg(im):
    f=io.BytesIO()
    im.save(f,'JPEG',quality=95)
    return f.getvalue()
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
    prev=cover(False)
    proc.stdin.write(jpeg(prev)*(24 if args.overview else 32))
    for k,item in enumerate(pages+[None]):
        now=page(*item) if item else cover(True)
        if item:
            i,j,x=item
            mid=bg.copy()
            globe(mid,i,417)
            brand(mid)
            friends(mid,x[4],255,276,150)
            for t in (.28,.72,1.0):proc.stdin.write(jpeg(Image.blend(prev,mid,t)))
            for dy,opacity in [(34,.25),(17,.55),(5,.85)]:
                layer=mid.copy()
                layer.paste(now.crop((350,62,1234,521)),(350,62+dy))
                layer.paste(now.crop((0,363,350,720)),(0,363))
                layer.paste(now.crop((350,520,1280,720)),(350,520))
                proc.stdin.write(jpeg(Image.blend(mid,layer,opacity)))
        else:
            for t in (.08,.24,.47,.73,.90,1):proc.stdin.write(jpeg(Image.blend(prev,now,t)))
        proc.stdin.write(jpeg(now)*(18 if args.overview else 34))
        prev=now
        if k%25==0:print(k,len(pages),flush=True)
    proc.stdin.close()
    if proc.wait():raise SystemExit('Encoding failed')
