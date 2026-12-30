"""Render the bundled replay in an isolated WebKit view. Never execute input HTML."""
import argparse, base64, json, os, re, subprocess, sys, tempfile, zipfile
from pathlib import Path
from imageio_ffmpeg import get_ffmpeg_exe

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'.agents/skills/my-life-on-earth/scripts'))
from moments import attach, distance_labels
from yearbook import encode
cli=argparse.ArgumentParser()
cli.add_argument('html',type=Path)
cli.add_argument('output',type=Path)
cli.add_argument('--private',action='store_true')
cli.add_argument('--lang',choices=['en','zh'],default='en')
cli.add_argument('--overview',help='18 approved photo page numbers in order, separated by commas')
cli.add_argument('--public-captions',type=Path)
args=cli.parse_args()
os.umask(0o077)
if args.output.exists() or args.output.suffix!='.mp4':cli.error('Use an unused .mp4 path')
short=bool(args.overview)
if short and args.private:cli.error('Overview cannot contain private notes')
if not short and args.public_captions:cli.error('Select pages first')
src=args.html.read_text()
def read(key,default):
    if key not in src:return default
    raw=src.split(key,1)[1]
    if raw.startswith('/*'):raw=raw.split('*/',1)[1]
    return json.JSONDecoder().raw_decode(raw)[0]
year=re.search(r'Date.UTC\((\d{4}),0,1\)',src)[1]
album=read('const album=',[])
rows=read('const rows=',[])
notes=read('const pageNotes=',{}) if args.private else {}
mem=read('const moments=',{}) if args.private else {}
del src
pages=[(i,p) for i,g in enumerate(album) for p in g if p[1]]
if not pages:cli.error('No photo pages')
if short:
    ids=[int(t)-1 for t in args.overview.split(',')]
    if len(ids)!=18 or ids!=sorted(set(ids)) or min(ids)<0 or max(ids)>=len(pages):cli.error('Select 18 valid pages')
    texts=json.loads(args.public_captions.read_text()) if args.public_captions else ['']*18
    if not isinstance(texts,list) or len(texts)!=18 or not all(isinstance(t,str) and len(t)<=42 for t in texts):cli.error('Expected 18 reviewed captions')
    atlas=[];album=[];prev=-1
    for n,line in zip(ids,texts):
        i,p=pages[n]
        if i!=prev:
            prev=i;album.append([]);atlas.append([p[0],*rows[i][1:3],0,*rows[i][4:7]])
        atlas[-1][3]+=len(p[1])
        notes[f'{len(album)-1}:{len(album[-1])}']=[line,line]
        album[-1].append([p[0],p[1],line,line,p[4],['','']])
    rows=atlas
seconds=60 if short else 9+len(pages)*5
ff=get_ffmpeg_exe()
with zipfile.ZipFile(ROOT/'downloads/My-Life-on-Earth-Mac.zip') as z:
    s=z.read('My Life on Earth.app/Contents/Resources/template.html').decode()
s=distance_labels(s.replace('__YEAR__',year))
if mem:s=attach(s,mem)
if short:
    s=s.replace('time=.85','time=.50').replace('4.4+.54*photos.length','1.88').replace('time+2.25','time+1.0').replace('t.leave+.68','t.leave+.15').replace('t.leave)-.32','t.leave)-.15')
css="""body:after,#mist,aside,footer,#flip,#tag{display:none!important}
body{background:url(data:image/jpeg;base64,PAPER) center/cover!important}
#decor *,#friends,.haze{filter:none!important}figure{transition:none!important}
#finale{scrollbar-width:none!important}""".replace('PAPER',base64.b64encode((ROOT/'assets/wash.jpg').read_bytes()).decode())
s=s.replace('<style>',"""<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; font-src data:; media-src data:; script-src 'unsafe-inline'; style-src 'unsafe-inline'"><script>function say(x){webkit.messageHandlers.movie.postMessage(x)}
window.onerror=()=>say(-2);window.onunhandledrejection=()=>say(-2)</script><style>""",1).replace('</style>',css+'</style>',1)
s=s.replace('Math.min(devicePixelRatio,2)','1').replace('antialias:true','antialias:false').replace('requestAnimationFrame(frame)}','}')
js=(ROOT/'tools/record.js').read_text().replace('ISSHORT',str(short).lower()).replace('CHINESE',str(args.lang=='zh').lower()).replace('MOVIE_SECONDS',str(seconds))
def render(work):
    exe=work/'renderer'
    subprocess.run(['swiftc','-O',ROOT/'tools/ReplayFrames.swift','-o',exe],check=True)
    clips=[]
    for first in range(0,seconds*24,2160):
        end=min(first+2160,seconds*24)
        clock=js.replace('START_FRAME',str(first)).replace('END_FRAME',str(end))
        template=s.replace('frame(0)\n',clock+'\n')
        values={'PHOTO_DATA':album,'POINTS_DATA':rows,'/*PAGE_NOTES*/{}':notes}
        if short and not args.public_captions:template=template.replace('</style>','section{display:none!important}</style>',1)
        path=work/'replay.html'
        path.write_text(re.sub('|'.join(map(re.escape,values)),lambda m:encode(values[m.group()]),template))
        target=work/f'{first}.mp4'
        for attempt in range(2):
            with subprocess.Popen([exe,path],stdout=subprocess.PIPE) as render:
                with subprocess.Popen([ff,'-v','error','-y','-f','mjpeg','-framerate','24','-i','pipe:0','-vf','scale=1280:720','-pix_fmt','yuv420p','-c:v','libx264','-preset','veryfast','-crf','18',target],stdin=render.stdout) as enc:
                    render.stdout.close()
                    try:ok=render.wait(timeout=360)==0
                    except subprocess.TimeoutExpired:render.kill();ok=False
                    if enc.wait()==0 and ok:break
        else:raise RuntimeError(f'Could not render segment at {first/24}s')
        clips.append("file '"+target.name+"'")
    manifest=work/'clips.txt'
    manifest.write_text('\n'.join(clips)+'\n')
    subprocess.run([ff,'-loglevel','error','-n','-f','concat','-i',manifest,'-stream_loop','-1','-i',ROOT/'assets/Cloud-Waltz.mp3','-map','0:v','-map','1:a','-map_metadata','-1','-c:v','copy','-t',str(seconds),'-af',f'volume=.43,afade=in:d=0.5,afade=out:st={seconds-3}:d=3','-c:a','aac','-b:a','128k','-movflags','+faststart',args.output],check=True)
with tempfile.TemporaryDirectory() as work:render(Path(work))
