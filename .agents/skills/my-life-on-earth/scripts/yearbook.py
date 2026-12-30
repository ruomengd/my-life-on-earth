"""Skill bridge. The Photos app and the browser agent have separate responsibilities."""
import argparse, base64, collections, datetime as dt, json, os, re, subprocess, sys, tempfile, uuid, zipfile
from pathlib import Path

ROOT=Path(__file__).resolve().parents[4]
HOME=Path.home()/'Library/Application Support/My Life on Earth'
RUNS=HOME/'Runs'
ARCHIVE=ROOT/'downloads/My-Life-on-Earth-Mac.zip'
def require(ok,message):
    if not ok: raise SystemExit(message)

def encode(value):
    return json.dumps(value,ensure_ascii=True,separators=(',',':')).replace('<',r'\u003c')

def write(p,data):
    with p.open('x',encoding='utf8') as f:
        f.write(data)

def run_dir(value):
    tag=str(uuid.UUID(value)).upper()
    d=RUNS/tag
    require(d.is_dir() and not d.is_symlink(),'Unknown run')
    return d

def read_pages(text,year):
    require('Date.UTC(%s,0,1)'%year in text,'Wrong replay year')
    data=text.split('const album=',1)[1]
    a,b=data.split(';const rows=',1)
    album=json.loads(a)
    rows=json.loads(b.split(',T=THREE',1)[0])
    require(len(album)==len(rows) and len(rows)>0,'Invalid album')
    result=[]
    for i,(r,pages) in enumerate(zip(rows,album)):
        for j,(label,photos,cn,en,pose,area) in enumerate(pages):
            if not photos:continue
            date=dt.datetime.strptime(str(year)+' '+label,'%Y %b %d').date().isoformat()
            result.append(dict(id=f'{i}:{j}',date=date,city=r[4],country=r[6],scene=pose,description=[cn,en],photos=len(photos)))
    require(result,'No selected photos. Check local originals and dates.')
    return result

def start(args):
    year=args.year
    require(1900<=year<=dt.date.today().year,'Check the year')
    tag=str(uuid.uuid4()).upper()
    d=RUNS/tag
    d.mkdir(mode=0o700,parents=True)
    print('RUN='+tag,flush=True)
    write(d/'year',str(year))
    path=d/f'My Life on Earth {year}.html'
    if args.demo:
        with zipfile.ZipFile(ARCHIVE) as z:
            s=z.read('My Life on Earth.app/Contents/Resources/template.html').decode()
        image='data:image/png;base64,'+base64.b64encode((ROOT/'assets/companions.png').read_bytes()).decode()
        atlas=[['Jan 01',48.86,2.35,1,'Paris','巴黎','FR'],['Jan 02',35.91,-79.06,1,'Chapel Hill','教堂山','US']]
        a=[[[r[0],[image],'示例','Example',pose,['','']]] for r,pose in zip(atlas,['picnic','night'])]
        write(path,s.replace('__YEAR__',str(year)).replace('POINTS_DATA',encode(atlas)).replace('PHOTO_DATA',encode(a)))
        write(d/'status','demo')
    else:
        require(sys.platform=='darwin','Apple Photos generation needs a local Mac.')
        write(d/'pending','')
        with tempfile.TemporaryDirectory() as tmp:
            subprocess.run(['ditto','-xk',str(ARCHIVE),tmp],check=True)
            app=Path(tmp)/'My Life on Earth.app'
            subprocess.run(['codesign','--verify','--strict',str(app)],check=True)
            subprocess.run(['open','-n','-W',str(app),'--args','--yearbook',str(year),tag],check=True)
        require((d/'status').exists(),'App did not finish. Check macOS permissions.')
    status=(d/'status').read_text()
    require(status in ('demo','complete','limited'),status)
    pages=read_pages(path.read_text(),year)
    write(d/'pages.json',json.dumps(pages,ensure_ascii=False,indent=2))
    print(status,len(pages),'photo groups',d)

def conversations(path,year):
    def streams():
        limit=128*1024*1024
        if path.suffix.lower()=='.zip':
            total=0
            with zipfile.ZipFile(path) as z:
                for item in z.infolist():
                    if not re.search(r'(^|/)conversations(?:[-_]\d+)?\.json$',item.filename,re.I):continue
                    total+=item.file_size
                    require(item.file_size<=limit and total<=4*limit,'Export too large')
                    with z.open(item) as f:yield json.load(f)
        else:
            require(path.stat().st_size<=limit,'File too large')
            yield json.loads(path.read_text())
    days=collections.Counter()
    seen=set()
    chats=set()
    for group in streams():
        for chat in group:
            mapping=chat.get('mapping') or {}
            key=chat.get('current_node')
            if key in mapping:
                nodes={}
                while key in mapping and key not in nodes:
                    nodes[key]=mapping[key];key=mapping[key].get('parent')
            else:nodes=mapping
            for uid,node in nodes.items():
                m=node.get('message') or {}
                if (m.get('author') or {}).get('role')!='user' or (m.get('metadata') or {}).get('is_visually_hidden_from_conversation'):continue
                if not isinstance(m.get('create_time'),(int,float)):continue
                day=dt.datetime.fromtimestamp(m['create_time']).date()
                cid=chat.get('conversation_id') or chat.get('id') or next(iter(nodes))
                if day.year!=year or (cid,uid) in seen:continue
                seen.add((cid,uid));chats.add(cid);days[day.isoformat()]+=1
    require(days,'No dated user messages in selected year')
    return dict(days=days,messages=sum(days.values()),chats=len(chats))

def check_date(s,year):
    day=dt.date.fromisoformat(s)
    require(day.year==year and s==day.isoformat(),'Invalid chat date')
    return day

def request(args):
    from moments import prompt
    from receive import receive
    d=run_dir(args.run)
    year=int((d/'year').read_text())
    dates={x['date'] for x in json.loads((d/'pages.json').read_text())}
    path=d/'prompt.txt'
    require(not path.exists() and not (d/'response.txt').exists(),'Request already prepared. Never send twice.')
    write(path,prompt(year,dates,args.name))
    print(path,flush=True)
    receive(d/'response.txt')
    require((d/'response.txt').exists(),'Import timed out. Save the existing reply to response.txt without resending.')

def finish(args):
    d=run_dir(args.run)
    year=int((d/'year').read_text())
    text=(d/f'My Life on Earth {year}.html').read_text()
    pages=read_pages(text,year)
    keys={x['id'] for x in pages}
    dates={x['date'] for x in pages}
    def read(file,default):
        return json.loads((d/file).read_text()) if (d/file).exists() else default
    notes=read('notes.json',{})
    require(set(notes)<=keys,'Unknown frame')
    def bilingual(pair):
        require(isinstance(pair,list) and len(pair)==2 and all(isinstance(t,str) and 0<len(t.strip())<=180 for t in pair),'Expected short zh/en pairs')
    for pair in notes.values():bilingual(pair)
    links=conversations(args.chats,year) if args.chats else None
    sampled=read('dates.json',[])
    if not links and sampled:
        links={'days':{check_date(t,year).isoformat():1 for t in sampled}}
    if links:
        links['stories']=read('stories.json',[])
        for story in links['stories']:
            bilingual([story['zh'],story['en']])
            require(story['chat'] in links['days'] and story['photo'] in dates and story['chat']<=story['photo'],'Unverified story dates')
    letter=(d/'letter.txt').read_text().strip() if (d/'letter.txt').exists() else ''
    entries={}
    if (d/'response.txt').exists():
        from moments import parse,attach
        entries,annual=parse((d/'response.txt').read_text(),dates,year)
        letter=letter or annual
        print('reflections',len(entries),'of',len(dates),'missing',sorted(dates-set(entries)))
    require(len(letter.encode())<=250000,'Letter too long')
    if args.name and letter:require(args.name in letter,'Check preferred spelling')
    source=getattr(args,'assistant',None) or ''
    require(len(source)<=64 and not any(ord(c)<32 for c in source),'Use a short assistant name')
    text=text.replace('/*ASSISTANT_SOURCE*/""',encode(source))
    markers={'/*CHAT_STATS*/null':links,'/*PAGE_NOTES*/{}':notes,'/*LOCAL_LETTER*/""':letter}
    for token in markers:require(text.count(token)==1,'Expected fresh app template')
    text=re.sub('|'.join(map(re.escape,markers)),lambda m:encode(markers[m.group()]),text)
    from moments import distance_labels
    text=distance_labels(text)
    if entries:text=attach(text,entries)
    out=d/f'Private-{year}-{uuid.uuid4().hex[:8]}.html'
    write(out,text)
    print(out)
    print('frames',len(keys),'custom',len(notes),'chat dates',len(links['days']) if links else 0,'letter',bool(letter))

if __name__=='__main__':
    os.umask(0o077)
    cli=argparse.ArgumentParser()
    modes=cli.add_subparsers(required=True)
    first=modes.add_parser('start');first.add_argument('year',type=int);first.add_argument('--demo',action='store_true');first.set_defaults(action=start)
    ask=modes.add_parser('request');ask.add_argument('run');ask.add_argument('--name');ask.set_defaults(action=request)
    end=modes.add_parser('finish');end.add_argument('run');end.add_argument('--name');end.add_argument('--assistant');end.add_argument('--chats',type=Path);end.set_defaults(action=finish)
    args=cli.parse_args()
    args.action(args)
