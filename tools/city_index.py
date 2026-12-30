"""Compile offline city and airport indexes from GeoNames and OurAirports.
Run from repository root with python3 tools/city_index.py
"""
from pathlib import Path
import csv, math, re, zipfile, unicodedata, urllib.request, collections
base=Path('work')
base.mkdir(exist_ok=True)
for file,url in [('cities.zip','https://download.geonames.org/export/dump/cities15000.zip'),('airports.csv','https://raw.githubusercontent.com/davidmegginson/ourairports-data/main/airports.csv')]:
    if not (base/file).exists(): urllib.request.urlretrieve(url,base/file)
# Translations only. These do not affect matching or hierarchy.
zh={'Chapel Hill':'教堂山','Palo Alto':'帕洛阿尔托','Luoyang':'洛阳','New York City':'纽约','Istanbul':'伊斯坦布尔','Virginia Beach':'弗吉尼亚海滩','Rio de Janeiro':'里约热内卢','Frankfurt am Main':'法兰克福','Wilmington':'威尔明顿','Miami':'迈阿密','Chicago':'芝加哥','Hong Kong':'香港','Seoul':'首尔','Los Angeles':'洛杉矶','Paris':'巴黎','Berlin':'柏林','London':'伦敦','San Francisco':'旧金山','Tokyo':'东京'}
def norm(t):
    return ''.join(c for c in unicodedata.normalize('NFKD',t.casefold()) if c.isalnum())
def km(a,b):
    dx=abs(float(a[1])-float(b[1]))
    return 111*math.hypot(float(a[0])-float(b[0]),min(dx,360-dx)*math.cos(math.radians(float(a[0]))))
places=[]
aliases=collections.defaultdict(list)
for l in zipfile.ZipFile(base/'cities.zip').read('cities15000.txt').decode().splitlines():
    r=l.split('\t')
    if not r[17] or not r[8]:continue
    names=[v for v in r[3].split(',') if re.fullmatch('[一-鿿]{2,15}',v)]
    name=r[2] or r[1]
    cn=zh.get(name,min(names,key=len,default='-'))
    row=[r[4],r[5],name,r[17],cn,r[8],r[7],r[10] or '-',r[11] or '-',r[14],r[0]]
    places.append(row)
    if r[7] in ('PPLX','PPLL','PPLH','PPLQ'):continue
    for variant in {r[1],r[2],*r[3].split(',')}:
        if variant:aliases[r[8],norm(variant)].append(row)
airports=[]
for ap in csv.DictReader((base/'airports.csv').open()):
    if ap['type'] not in ('large_airport','medium_airport') or ap['scheduled_service']!='yes':continue
    key=norm(re.split(r'[(,/]',ap['municipality'])[0].strip())
    pos=[ap['latitude_deg'],ap['longitude_deg']]
    candidates=[p for p in aliases.get((ap['iso_country'],key),[]) if km(pos,p)<110]
    if not candidates:continue
    p=min(candidates,key=lambda p:(norm(p[2])!=key,km(pos,p)))
    airports.append(pos+[p[-1],'3.5' if ap['type']=='large_airport' else '1.6'])
with (base/'places.tsv').open('w') as f:
    for row in places+airports:f.write('\t'.join(row)+'\n')
print(len(places),'places,',len(airports),'airports')

# A separate index for sub-city detail; never let extra records change city voting.
subfile=base/'cities500.zip'
if not subfile.exists(): urllib.request.urlretrieve('https://download.geonames.org/export/dump/cities500.zip',subfile)
district_zh={'Sultanahmet':'苏丹艾哈迈德','Rumelikavağı':'鲁梅利卡瓦厄','Yıldız':'耶尔德兹','Salacak':'萨拉贾克','Downtown Brooklyn':'布鲁克林市中心','Gramercy Park':'格拉梅西公园','Anadoluhisarı':'安纳多卢堡','Eminönü':'埃米诺努','Times Square':'时代广场','Park Slope':'公园坡','West Town':'西镇','Copacabana':'科帕卡巴纳','Cidade Universitária':'大学城','Brooklyn Heights':'布鲁克林高地','Chicago Loop':'卢普区','Upper West Side':'上西区'}
with (base/'places.tsv').open('a') as out:
    for line in zipfile.ZipFile(subfile).read('cities500.txt').decode().splitlines():
        r=line.split('\t')
        if r[7]!='PPLX' and not (r[8]=='CN' and r[7] in ('PPLA3','PPLA4')):continue
        variants=[v for v in r[3].split(',') if re.fullmatch('[一-鿿]{2,14}',v)]
        cn=district_zh.get(r[1],min(variants,key=len,default='-'))
        out.write('\t'.join(['AREA',r[4],r[5],r[1],cn,r[8],r[10] or '-',r[11] or '-'])+'\n')
