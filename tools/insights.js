// Compute from selected local dates, never from the number of source assets.
function insights(album,rows,year,links){
 const byDate=new Map(),places=new Map(),themes=new Map(),paths=new Map();
 const months=Array.from({length:12},()=>({days:new Set(),cities:new Map(),count:0,chat:0,both:0}));
 let previousCity,first,last,total=0,frames=0;
 for(const [i,pages] of album.entries()){
  const city=JSON.stringify([rows[i][4],rows[i][6]]);
  for(const [j,[label,photos,,,scene]] of pages.entries()){
   if(!photos.length)continue;
   const date=new Date(label+' '+year+' 00:00 UTC'),iso=date.toISOString().slice(0,10);
   const month=months[date.getUTCMonth()],k=photos.length;
   const frame={i,j,label,iso,city};
   first??=frame;last=frame;total+=k;frames++;
   if(!byDate.has(iso))byDate.set(iso,{...frame,count:0,places:new Map(),themes:new Set(),weekday:date.getUTCDay()});
   const day=byDate.get(iso);day.count+=k;day.places.set(city,i);day.themes.add(scene);
   month.days.add(iso);month.count+=k;month.first??=frame;
   month.cities.set(city,(month.cities.get(city)||0)+k);
   if(!places.has(city))places.set(city,{...frame,count:0,dates:new Set(),visits:0,months:new Set()});
   const p=places.get(city);p.count+=k;p.dates.add(iso);p.months.add(date.getUTCMonth());
   if(previousCity!==city){
    p.visits++;
    if(previousCity){
     const id=JSON.stringify([city,previousCity].sort());
     if(!paths.has(id))paths.set(id,{a:places.get(previousCity).i,b:i,count:0,frame});
     paths.get(id).count++
    }
    previousCity=city
   }
   if(!themes.has(scene))themes.set(scene,{...frame,count:0,days:new Set(),cities:new Set()});
   const topic=themes.get(scene);topic.count++;topic.days.add(iso);topic.cities.add(city)
  }
 }
 const days=[...byDate.values()].sort((a,b)=>a.iso.localeCompare(b.iso));
 const weekday=Array(7).fill(0);let streak=0,run=0,begin,finish,prior;
 for(const day of days){
  weekday[day.weekday]++;
  run=Date.parse(day.iso)-Date.parse(prior)===86400000?run+1:1;
  if(run===1)begin=day;
  if(run>streak){streak=run;finish={begin,end:day}}
  prior=day.iso
 }
 const chats=links?.days||{};
 for(const key of Object.keys(chats)){
  const m=months[Number(key.slice(5,7))-1];if(!m)continue;
  m.chat++;if(byDate.has(key))m.both++
 }
 const rank=list=>[...list].sort((a,b)=>b.count-a.count);
 return {days,months,weekday,streak,finish,first,last,total,frames,peak:rank(days)[0],top:rank(places.values()),routes:rank(paths.values()),scenes:rank(themes.values()),shared:days.filter(d=>chats[d.iso]),multi:days.filter(d=>d.places.size>1)}
}
let insightCache,chapter=0,chosenMonth=-1;
function drawInsights(add){
 const audit=privateVisible?yearLinks:null;
 const data=insightCache??=insights(album,rows,__YEAR__,yearLinks);
 if(!data.first)return;
 const {days,months,top,scenes,streak,finish,peak,weekday,routes,multi,shared}=data;
 const tr=(cn,en)=>zh?cn:en;
 const labels=zh?['日历','足迹','镜头','对话']:['Days','Places','Scenes','Chats'];
 if(!privateVisible||!audit){labels.pop();if(chapter===3)chapter=0}
 const menu=add(card,'nav','');menu.className='bookTabs';
 const paint=()=>{showYear();card.scrollTop=0};
 labels.forEach((label,k)=>{const b=add(menu,'button',['▦ ','◎ ','◉ ','✎ '][k]+label);b.setAttribute('aria-pressed',String(k===chapter));b.onclick=()=>{chapter=k;paint()}});
 const sheet=add(card,'main','');sheet.className='insight';
 function jumpTo(target){
  const {i,j}=target;seek(i+(timings[i].offsets[j]+.14)/timings[i].duration)
 }
 function entry(head,body,target){
  const row=add(sheet,'article','');add(row,'b',head);
  add(row,'span',body);
  if(target){const b=add(row,'button','↗');b.ariaLabel=tr('查看照片 ','See photos ')+head;b.onclick=()=>jumpTo(target)}
 }
 const name=d=>[...d.places.values()].map(placeName).join(' → ');
 const monthName=m=>zh?(m+1)+'月':new Date(2024,m,1).toLocaleString('en',{month:'long'});
 const dayName=i=>(zh?['周日','周一','周二','周三','周四','周五','周六']:['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'])[i];
 if(chapter===0){
  const best=Math.max(...months.map(m=>m.count));
  if(chosenMonth<0)chosenMonth=months.findIndex(m=>m.count===best);
  const m=months[chosenMonth];
  const chart=add(sheet,'ol','');chart.className='byMonth';
  months.forEach((v,i)=>{
   const bar=add(chart,'li','');const b=add(bar,'button','');
   b.setAttribute('aria-pressed',String(chosenMonth===i));b.title=monthName(i)+' · '+v.count;
   add(b,'i','').style.height=(3+46*v.count/best)+'px';
   add(b,'small',String(i+1));b.onclick=()=>{chosenMonth=i;paint()}
  });
  const cities=[...m.cities].sort((a,b)=>b[1]-a[1]).map(([id,n])=>placeName(top.find(p=>p.city===id).i)+' × '+n);
  entry(monthName(chosenMonth)+tr(' · '+m.days.size+' 天，入选 '+m.count+' 张',' · '+m.days.size+' days, '+m.count+' photos'),cities.join('  /  ')||tr('这个月没有入选照片。','No selected photos this month.'),m.first);
  entry(tr('快门最忙的一天','Most photos in the book'),prettyDate(peak.label)+' · '+name(peak)+tr('，留下了 '+peak.count+' 张。',' · '+peak.count+' selected.'),peak);
  entry(tr('连续入选 '+streak+' 天',streak+' days in a row'),prettyDate(finish.begin.label)+' — '+prettyDate(finish.end.label)+' · '+[...new Set(days.filter(d=>d.iso>=finish.begin.iso&&d.iso<=finish.end.iso).flatMap(d=>[...d.places.values()].map(placeName)))].join(' / '),finish.begin);
  const names=weekday.flatMap((n,i)=>n===Math.max(...weekday)?[dayName(i)]:[]);
  const weekends=weekday[0]+weekday[6];
  entry(tr('相册最偏爱'+names.join('、'),'Favorite day · '+names.join(', ')),tr('各有 '+Math.max(...weekday)+' 天入选。周末占 '+weekends+' 天，共 '+days.length+' 天。',Math.max(...weekday)+' dates each. Weekends took '+weekends+' of '+days.length+' days.'));
 }
 if(chapter===1){
  if(multi.length){
   const d=multi.reduce((a,b)=>a.places.size>b.places.size?a:b);
   entry(tr('一天不止一座城 · '+multi.length+' 天','Multiple cities · '+multi.length+' days'),prettyDate(d.label)+' · '+name(d),d)
  }
  if(routes[0]?.count>1){
   const r=routes[0];entry(tr('最熟的来回','Most repeated pair'),placeName(r.a)+' ↔ '+placeName(r.b)+tr('，两地相邻出现 '+r.count+' 次。',' · '+r.count+' transitions.'),r.frame)
  }
  const returner=[...top].sort((a,b)=>b.visits-a.visits)[0];
  if(returner.visits>1)entry(tr('又回来啦','Back again'),placeName(returner.i)+tr('，分 '+returner.visits+' 段出现在 '+returner.months.size+' 个月里。',' · '+returner.visits+' visits across '+returner.months.size+' months.'),returner);
  top.slice(0,5).forEach((p,n)=>entry((n+1)+'  ·  '+placeName(p.i),tr(p.count+' 张入选，分布在 '+p.dates.size+' 天。',p.count+' photos over '+p.dates.size+' days.'),p))
 }
 if(chapter===2){
  const counts=months.map(m=>m.count);
  const single=days.filter(d=>d.count===1);
  const busy=days.filter(d=>d.count>=5);
  const weekend=days.reduce((n,d)=>n+([0,6].includes(new Date(d.iso).getUTCDay())?d.count:0),0);
  entry(tr('入选 '+data.total+' 张照片，拍于 '+days.length+' 天',data.total+' selected photos across '+days.length+' days'),
    tr('平均每个拍照日入选 '+(data.total/days.length).toFixed(1)+' 张。',(data.total/days.length).toFixed(1)+' selected photos per active day.'));
  const monthly=add(sheet,'ol','');monthly.className='photoCounts';
  counts.forEach((n,i)=>{
   const b=add(monthly,'button','');b.disabled=!n;
   add(b,'small',zh?(i+1)+'月':monthName(i).slice(0,3));
   add(b,'b',String(n));b.title=monthName(i)+' · '+n;
   b.onclick=()=>{chosenMonth=i;chapter=0;paint()}
  });
  if(single.length)entry(tr('只留一张的日子','One photo to remember'),tr('有 '+single.length+' 天只入选了一张照片。','Just one photo made the cut on '+single.length+' days.'),single[0]);
  if(busy.length)entry(tr('一张放不下','Five or more'),tr('有 '+busy.length+' 天入选了至少 5 张照片，共 '+busy.reduce((n,d)=>n+d.count,0)+' 张。',busy.length+' days contributed at least five photos each, '+busy.reduce((n,d)=>n+d.count,0)+' in total.'),busy[0]);
  entry(tr('周末的相册','Weekend photos'),tr('周六和周日共入选 '+weekend+' 张，占 '+Math.round(100*weekend/data.total)+'%。',weekend+' photos on Saturdays and Sundays, '+Math.round(100*weekend/data.total)+'% of the selection.'));
  for(const [title,day] of [[tr('年初的第一张','First photo'),days[0]],[tr('年末的最后一张','Last photo'),days.at(-1)]]){
   const target=day===days[0]?data.first:data.last;
   entry(title,prettyDate(day.label)+' · '+placeName(target.i),target)
  }
 }
 if(chapter===3&&audit){
  const count=Object.keys(audit.days).length;
  entry(tr('照片与聊天的交集','When photos met chats'),tr('已核对 '+count+' 个聊天日期，其中 '+shared.length+' 天也有入选照片。','Of '+count+' known chat dates, '+shared.length+' also had selected photos.'));
  if(audit.messages)entry(tr('导出包中你的发言','Your messages in the export'),tr(audit.messages+' 条，来自 '+audit.chats+' 段对话。',audit.messages+' messages in '+audit.chats+' conversations.'));
  if(audit.messages&&shared.length){
   const busiest=[...shared].sort((a,b)=>audit.days[b.iso]-audit.days[a.iso])[0];
   entry(tr('照片和对话都没闲着','A busy day for both'),prettyDate(busiest.label)+' · '+name(busiest)+tr('，入选 '+busiest.count+' 张，发言 '+audit.days[busiest.iso]+' 条。',' · '+busiest.count+' photos and '+audit.days[busiest.iso]+' messages.'),busiest);
  }
  const spotCounts=new Map();
  for(const day of shared)for(const [id,i] of day.places){
   if(!spotCounts.has(id))spotCounts.set(id,{i,count:0,target:day});
   spotCounts.get(id).count++
  }
  if(spotCounts.size){
   const common=[...spotCounts.values()].sort((a,b)=>b.count-a.count)[0];
   entry(tr('哪座城最常和聊天同框？','Where the two met most'),placeName(common.i)+tr(' · '+common.count+' 个重合日期。同日不代表聊的是旅行。',' · '+common.count+' shared dates. Topics can differ.'),common.target)
  }
  const cross=months.map((m,i)=>[m,i]).filter(([m])=>m.chat).sort(([a],[b])=>b.both-a.both);
  for(const [m,i] of cross.slice(0,3)){
   const target=shared.find(d=>Number(d.iso.slice(5,7))===i+1);
   entry(monthName(i),tr(m.chat+' 天有聊天，'+m.days.size+' 天有照片，'+m.both+' 天重合。',m.chat+' chat days, '+m.days.size+' photo days, '+m.both+' with both.'),target)
  }
  for(const story of audit.stories||[]){
   const target=days.find(d=>d.iso===story.photo);
   const span=Math.round((Date.parse(story.photo)-Date.parse(story.chat))/86400000);
   if(target&&span>=0)entry(story[zh?'zh':'en'],story.chat+' → '+story.photo+' · '+(span?tr('相隔 '+span+' 天',span+' days apart'):tr('同一天','Same day')),target)
  }
  add(sheet,'small',audit.messages?tr('仅统计导出中有时间的用户发言。','Dated user messages in the export only.'):tr('来自检索到的对话样本，未覆盖全部聊天。','Based on the conversations located, not the full account.'))
 }
}
