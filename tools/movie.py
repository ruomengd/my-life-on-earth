"""Render a Chinese portrait MP4 locally from a Skill replay."""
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
args=cli.parse_args()
if args.output.exists():cli.error('Choose a new output path')
s=args.html.read_text()
def data(key):
    tag='const '+key+'='
    return json.JSONDecoder().raw_decode(s.split(tag,1)[1])[0] if tag in s else {}
album,rows=data('album'),data('rows')
notes,moments=data('pageNotes'),data('moments')
year=re.search(r'Date.UTC\((\d{4}),0,1\)',s)[1]
pages=[(i,j,x) for i,g in enumerate(album) for j,x in enumerate(g) if x[1]]
dates={x[0] for i,j,x in pages}
art=Image.open(root/'assets/companions.png').convert('RGBA')
coast=np.array(Image.open(root/'work/coast.png'))
rng=random.Random(3)
bg=Image.new('RGB',(720,1280))
d=ImageDraw.Draw(bg)
for y in range(1280):
    t=y/1280
    d.line((0,y,720,y),fill=tuple(int(a+(b-a)*t) for a,b in zip((26,52,80),(82,122,145))))
for _ in range(370):
    x,y=rng.randrange(720),rng.randrange(1280)
    r=rng.choice([1,1,1,2])
    d.ellipse((x-r,y-r,x+r,y+r),rng.choice(['#aac1c2','#fae1ad','#7eabb9']))
cream='#fff1ce'
def text(im,y,msg,size,color=cream,font=None,x=360,width=659):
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
def globe(im,i,cx,cy,r):
    lat,lon=np.radians(rows[i][1:3])
    y,x=np.mgrid[r:-r:-1,-r:r]/r
    z=np.sqrt(np.maximum(0,1-x*x-y*y))
    a=np.arcsin(np.clip(y*np.cos(lat)+z*np.sin(lat),-1,1))
    b=lon+np.arctan2(x,z*np.cos(lat)-y*np.sin(lat))
    mask=coast[np.clip(((.5-a/np.pi)*2048).astype(int),0,2047),((.5+b/(2*np.pi))*4096).astype(int)%4096]
    color=np.where((mask<128)[:,:,None],[166,202,161],[94,159,189])
    pixels=np.clip(color*(.8+.23*z+.12*y-.1*x)[:,:,None]+np.random.default_rng(1).normal(0,4,z.shape)[:,:,None],0,255)
    im.paste(Image.fromarray(pixels.astype('uint8')),(cx-r,cy-r),Image.fromarray((z>0).astype('uint8')*255))
    pen=ImageDraw.Draw(im)
    pen.ellipse((cx-r,cy-r,cx+r,cy+r),outline=cream,width=2)
    pen.ellipse((cx-8,cy-8,cx+8,cy+8),'#be4933',cream,3)
def cover(end):
    im=bg.copy()
    text(im,150,year,106,font=root/'work/caveat.ttf')
    if end:text(im,280,'这一年，慢慢翻完了',54)
    else:
        text(im,247,'My Life',100,'#fff9e7',root/'work/caveat.ttf',x=315)
        text(im,340,'on Earth',100,'#ffe0a2',root/'work/caveat.ttf',x=385)
    globe(im,pages[-1 if end else 0][0],360,580,211)
    friends(im,'night' if end else 'wave',390,835,345)
    if end:
        text(im,1055,f'{len(dates)} 个日子      {len(set((r[4],r[6]) for r in rows))} 座城市',35)
        text(im,1130,f'{sum(len(x[1]) for i,j,x in pages)} 张照片',34)
    else:text(im,1100,'一月一日    至    十二月三十一日',32)
    return im
def page(i,j,x):
    im=bg.copy()
    globe(im,i,285,166,125)
    friends(im,x[4],475,196,215)
    import datetime
    day=datetime.datetime.strptime(year+' '+x[0],'%Y %b %d')
    text(im,342,rows[i][5] or rows[i][4],48)
    text(im,400,day.strftime('%Y 年 %m 月 %d 日')+'     '+regions.get(rows[i][6],rows[i][6]),28)
    pics=[Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB') for u in x[1]]
    n=len(pics)
    def layout(split):
        if n==1:return [(360,710,644,505)]
        if n==2:return [(190,710,307,505),(530,710,307,505)] if split else [(360,574,632,235),(360,846,632,235)]
        return [(190,710,304,505),(530,576,304,233),(530,844,304,233)] if split else [(360,576,640,232),(190,844,304,233),(530,844,304,233)]
    def score(boxes):return sum(min(w/a.width,h/a.height)**2*a.width*a.height for a,(_,_,w,h) in zip(pics,boxes))
    for k,(p,(cx,cy,w,h)) in enumerate(zip(pics,max([layout(True),layout(False)],key=score))):
        p=ImageOps.contain(p,(w,h))
        p=ImageOps.expand(p,7,'#fff7ea').convert('RGBA').rotate([-1.5,2,-2][k%3],Image.Resampling.BICUBIC,expand=True)
        im.paste(p,(cx-p.width//2,cy-p.height//2),p)
    note=notes.get(f'{i}:{j}',[x[2]])[0] if args.private else ''
    mem=moments.get(day.date().isoformat()) if args.private else None
    if note:text(im,1028,note,33)
    if mem:
        pen=ImageDraw.Draw(im)
        pen.rounded_rectangle((40,1080,680,1240),9,'#e1edda')
        pen.rectangle((290,1070,430,1091),'#f4d39b')
        text(im,1115,dict(D='当天',W='那几天',M='那个月',S='那一季',Y='这一年')[mem[0]]+'   对话回忆',22,'#467068')
        msg=mem[1]
        cut=math.ceil(len(msg)/2) if len(msg)>20 else len(msg)
        for m,line in enumerate([msg[:cut],msg[cut:]]):
            if line:text(im,(1160 if cut<len(msg) else 1176)+m*40,line,29,'#213d48',width=596)
    elif not note:text(im,1110,'My Life on Earth',61,font=root/'work/caveat.ttf')
    return im
duration=4+len(pages)*5+5
cmd=[get_ffmpeg_exe(),'-loglevel','error','-n','-f','mjpeg','-framerate','8','-i','pipe:0','-stream_loop','-1','-i',str(root/'assets/Cloud-Waltz.mp3'),'-t',str(duration),'-af',f'volume=0.45,afade=t=out:st={duration-4}:d=4','-c:a','aac','-b:a','128k','-c:v','libx264','-preset','veryfast','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',str(args.output)]
def jpeg(im):
    f=io.BytesIO()
    im.save(f,'JPEG',quality=95)
    return f.getvalue()
with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
    prev=cover(False)
    proc.stdin.write(jpeg(prev)*32)
    for k,item in enumerate(pages+[None]):
        now=page(*item) if item else cover(True)
        for t in [.15,.5,.85]:proc.stdin.write(jpeg(Image.blend(prev,now,t)))
        proc.stdin.write(jpeg(now)*37)
        prev=now
        if k%25==0:print(k,len(pages),flush=True)
    proc.stdin.close()
    if proc.wait():raise SystemExit('Encoding failed')
