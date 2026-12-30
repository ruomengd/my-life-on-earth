// Read only conversation entries. No archive paths are written to disk.
async function* conversationFiles(file){
 const limit=128*1024*1024;
 if(/\.json$/i.test(file.name)){
  if(file.size>limit)throw Error();
  yield JSON.parse(await file.text());return;
 }
 const view=async(start,length)=>new DataView(await file.slice(start,start+length).arrayBuffer());
 const tail=await view(Math.max(0,file.size-65557),65557);
 let pos=tail.byteLength-22;
 while(pos>=0&&tail.getUint32(pos,true)!==0x06054b50)pos--;
 if(pos<0)throw Error();
 const length=tail.getUint32(pos+12,true);
 if(length>16777216)throw Error();
 const dir=await view(tail.getUint32(pos+16,true),length);
 let total=0;
 for(let i=0;i<length;){
  if(dir.getUint32(i,true)!==0x02014b50)throw Error();
  const n=dir.getUint16(i+28,true),start=dir.getUint32(i+42,true);
  const name=new TextDecoder().decode(new Uint8Array(dir.buffer,i+46,n));
  const method=dir.getUint16(i+10,true),size=dir.getUint32(i+20,true),raw=dir.getUint32(i+24,true);
  i+=46+n+dir.getUint16(i+30,true)+dir.getUint16(i+32,true);
  if(!/(^|\/)conversations(?:[-_]\d+)?\.json$/i.test(name))continue;
  if(raw>limit||size>limit||(total+=raw)>4*limit||![0,8].includes(method))throw Error();
  const head=await view(start,30);
  if(head.getUint32(0,true)!==0x04034b50)throw Error();
  const offset=start+30+head.getUint16(26,true)+head.getUint16(28,true);
  let stream=file.slice(offset,offset+size).stream();
  if(method===8)stream=stream.pipeThrough(new DecompressionStream('deflate-raw'));
  const reader=stream.getReader(),chunks=[];
  let count=0;
  while(true){
   const {value,done}=await reader.read();if(done)break;
   if((count+=value.length)>raw){await reader.cancel();throw Error()}
   chunks.push(value);
  }
  if(count!==raw)throw Error();
  yield JSON.parse(await new Blob(chunks).text());
 }
}
async function monthlyNotes(file,year,report){
 const summary={days:{},chats:0,messages:0},seen=new Set();
 const themes=[
  [/我(?:有点|很|真的|特别|好)?(?:担心|紧张|害怕)|i(?:'m| am) (?:worried|nervous|scared)/i,'有些事，得先给自己打打气。','A little pep talk before the next step.'],
  [/我(?:终于|总算)|i finally/i,'这页里，最喜欢的词是「终于」。','My favorite word on this page was “finally.”'],
  [/我(?:很|特别|好|真|太)(?:开心|高兴|期待)|i(?: am|.m) (?:so )?(happy|excited)/i,'有一点开心，连打字都藏不住。','A little joy slipped into the typing.'],
  [/旅行|行程|机票|itinerary|flights?\b|road trip/i,'人还坐在原地，地图已经翻了好几遍。','Still in my chair, already halfway across the map.'],
  [/面试|求职|简历|interview|résumé|job search/i,'这个月，练习把自己介绍给别人。','A month of practicing how to introduce myself.'],
  [/学习|读书|论文|research|studying|homework/i,'一个问题后面，排着一小队新问题。','One question, with a small queue of questions behind it.'],
  [/食谱|晚饭|做饭|recipe|dinner/i,'这个月也认真想过，晚饭吃什么。','Some serious thought went into dinner.']
 ];
 const months=new Map();
 for await(const conversations of conversationFiles(file)){
  if(!Array.isArray(conversations))throw Error();
  for(const chat of conversations){
   const map=chat?.mapping;if(!map)continue;
   let nodes=Object.values(map);
   if(map[chat.current_node]){
    nodes=[];const seen=new Set();
    for(let id=chat.current_node;id&&map[id]&&!seen.has(id);id=map[id].parent){seen.add(id);nodes.push(map[id])}
   }
   let counted=false;
   for(const {message:m} of nodes){
    if(m?.author?.role!=='user'||m.metadata?.is_visually_hidden_from_conversation||typeof m.create_time!=='number'||!Array.isArray(m.content?.parts))continue;
    const d=new Date(m.create_time*1000);
    if(d.getFullYear()!==Number(year))continue;
    const key=[year,String(d.getMonth()+1).padStart(2,'0'),String(d.getDate()).padStart(2,'0')].join('-');
    if(m.id&&seen.has(m.id))continue;
    if(m.id)seen.add(m.id);
    if(!counted){summary.chats++;counted=true}
    summary.messages++;summary.days[key]=(summary.days[key]||0)+1;
    const words=m.content.parts.filter(v=>typeof v==='string').join(' ').trim();
    if(!words||words.length>1200||/https?:|@|身份证|护照|密码|passport|password|\d{7}/i.test(words))continue;
    const month=key.slice(0,7);
    if(!months.has(month))months.set(month,{days:new Set(),hits:themes.map(()=>new Set())});
    const entry=months.get(month);entry.days.add(key);
    themes.forEach(([re],i)=>{if(re.test(words))entry.hits[i].add(key)});
   }
  }
 }
 if(!months.size)throw Error();
 const out=new Map();
 for(const [,entry] of [...months].sort(([a],[b])=>a.localeCompare(b))){
  const best=entry.hits.reduce((a,b)=>b.size>a.size?b:a);
  const n=entry.days.size;
  const date=[...(best.size?best:entry.days)].sort()[0];
  out.set(date,best.size?themes[entry.hits.indexOf(best)].slice(1):['这个月，有 '+n+' 天在这里留下了字。','I wrote here on '+n+(n===1?' day.':' days.')]);
 }
 report?.(summary);return out;
}
