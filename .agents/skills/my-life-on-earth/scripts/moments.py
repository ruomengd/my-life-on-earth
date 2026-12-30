"""One request for all photo dates and the annual letter."""

def prompt(year,dates,name):
    who=f'称呼请原样使用 {name}。' if name else '不写姓名。'
    return f"""请一次完成我的 {year} 年私人回顾。用本账号可访问的过去聊天和记忆，每个日期配一句，按下面的清单依次写完全部 {len(dates)} 天。先找当天，再用附近对话，再放宽到当月、那一季或全年。日期只是便签的位置。可以写小细节、动机、心情、原话，像朋友聊天，温暖好笑。不要凭空编造事件，推测请说我猜，原话能确认才加引号。没有依据就标空。
整份回复放在一个纯文本代码块里，不要渲染成表格，每行 MM-DD|范围|中文短句|English sentence。范围用 D 当天 W 附近几天 M 当月 S 那一季 Y 全年，尽量简短，无空行。
{', '.join(t[5:] for t in sorted(dates))}
最后单独一行写 ===LETTER===，接着写一封给我的中文年末信，写具体小事和这一年心情的变化，幽默、温暖、不煽情。{who}"""

def parse(raw,dates,year):
    rows,_,letter=raw.partition('===LETTER===')
    entries={}
    for line in rows.splitlines():
        fields=[v.strip() for v in line.strip().strip('|｜').replace('｜','|').split('|')]
        if len(fields)!=4:continue
        day,k,a,b=fields
        if len(day)==5:day=f'{year}-{day}'
        if day not in dates or k not in ('D','W','M','S','Y'):continue
        if not a or not b or a in ('空','-') or b=='-':continue
        entries.setdefault(day,[k,a,b])
    return entries,letter.strip().removesuffix('```').strip()

def attach(s,entries):
    import json
    s=s.replace('</style>',"""#thoughtCard{position:absolute;z-index:4;bottom:15.5vh;right:7vw;width:min(43vw,510px);background:#daf0e0;color:#203e44;font:clamp(17px,1.55vw,24px)/1.35 "Bradley Hand",Postcard,"Kaiti SC",serif;box-shadow:0 5px 16px #15354233;padding:13px 19px;transform:rotate(1.5deg);border-radius:3px;text-align:left;overflow-wrap:anywhere}
#thoughtCard small{display:block;font:500 13px system-ui;letter-spacing:.04em;color:#426560;margin-bottom:4px}
#thoughtCard:before{content:'';position:absolute;top:-7px;right:22px;width:58px;height:16px;background:#faf4caca;transform:rotate(5deg)}
@media(max-width:720px){#thoughtCard{right:6vw;width:88vw;bottom:auto;top:53%;font-size:15px;padding:7px 12px;max-height:14vh;overflow:auto}#thoughtCard small{font-size:11px}body.paired #verse:not(:empty){top:38%;max-height:13vh;font-size:15px}body.paired #prints{top:25%}body.paired #prints figure img,body.paired #prints figure:only-child img{max-height:19vh}}
</style>""",1)
    s=s.replace('function update(){',"""const moments="""+json.dumps(entries,ensure_ascii=True).replace('<','\\u003c')+""";
const thoughtCard=document.createElement('article');thoughtCard.id='thoughtCard';thoughtCard.hidden=true;document.body.append(thoughtCard);
let thoughtOn=true;
function memoryLabel(v){return (zh?'AI 回忆 · ':'AI memory · ')+(zh?{D:'当天',W:'那几天',M:'那个月',S:'那一季',Y:'这一年'}:{D:'That day',W:'Around then',M:'That month',S:'That season',Y:'This year'})[v[0]]}
function thought(day,visible){
 const v=moments[day],on=!!(visible&&privateVisible&&thoughtOn&&v);
 document.body.classList.toggle('paired',on);
 thoughtCard.hidden=!on;
 if(!on){thoughtCard.replaceChildren();return}
 const word=v[zh?1:2];if(thoughtCard.lastChild?.textContent===word)return;
 const cap=document.createElement('small');
 cap.textContent=memoryLabel(v);
 thoughtCard.replaceChildren(cap,document.createTextNode(word));
 if(!matchMedia('(prefers-reduced-motion: reduce)').matches)thoughtCard.animate([{opacity:0},{opacity:1}],{duration:440})
}
function update(){""",1)
    s=s.replace('const nextLine=show?',"""thought(new Date(jan+dayNo(date)*86400000).toISOString().slice(0,10),show);
const nextLine=show?""")
    s=s.replace('function shareLabels(){',"""const toggleThought=control(()=>{thoughtOn=!thoughtOn;shareLabels();update()});
function shareLabels(){
 toggleThought.hidden=!privateVisible;toggleThought.style.display=privateVisible?'block':'none';
 toggleThought.textContent=thoughtOn?(zh?'隐藏旁白':'Hide reflection'):(zh?'显示旁白':'Show reflection');""")
    s=s.replace('time+=photos.length?4.4','time+=photos.length?6.2')
    s=s.replace(' drawInsights(add);',""" drawInsights(add);
 if(privateVisible&&thoughtOn){
  const pile=add(card,'details','');add(pile,'summary',zh?'翻看对话旁白':'Browse reflections');
  for(const [date,v] of Object.entries(moments).sort()){
   const button=add(pile,'button',date+' · '+memoryLabel(v)+' · '+v[zh?1:2]+' ↗');
   button.onclick=()=>{
    for(let i=0;i<album.length;i++){
     const j=album[i].findIndex(([d,p])=>p.length&&new Date(jan+dayNo(d)*86400000).toISOString().slice(0,10)===date);
     if(j>=0){seek(i+(timings[i].offsets[j]+.1)/timings[i].duration);return}
    }
   }
  }
 }""")
    return s

def distance_labels(s):
    start="zh?'最长的一段':'Longest hop'"
    if start not in s:return s
    block="""  const week=bestWeek(album,pts,dayNo);
  if(week && week.end>week.begin+1){
   const panel=add(card,'article','');
   add(panel,'b',(zh?'七天内累计最远':'Most distance within seven days')+' · '+prettyDate(album[week.begin].at(-1)[0])+' – '+prettyDate(album[week.end][0][0]));
   add(panel,'span',rows.slice(week.begin,week.end+1).map((_,n)=>placeName(week.begin+n)).join(' → ')+' · ≈ '+number(week.km*(miles?0.621371192:1))+(miles?(zh?' 英里':' mi'):(zh?' 公里':' km')))
  }
"""
    return s.replace(start,"zh?'相邻两站最远':'Farthest consecutive stops'").replace('function update(){',"""function bestWeek(album,pts,dayNo){
 let begin=0,km=0,best=null;
 const segment=i=>6371.0088*pts[i-1].angleTo(pts[i]);
 for(let end=1;end<album.length;end++){
  km+=segment(end);
  while(begin<end && dayNo(album[end][0][0])-dayNo(album[begin].at(-1)[0])>6)km-=segment(++begin);
  if(begin<end && (!best||km>best.km))best={begin,end,km};
 }
 return best;
}
function update(){""",1).replace("  add(hop,'span'",block+"  add(hop,'span'",1)
