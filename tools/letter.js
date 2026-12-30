// Only the local edition can contain a letter. No network request here.
let annualLetter=/*LOCAL_LETTER*/"";
const letterBox=document.createElement('dialog');
letterBox.id='letterBox';document.body.append(letterBox);
const letterFile=document.createElement('input');
letterFile.type='file';letterFile.accept='.txt,text/plain';
letterFile.onchange=async()=>{
 const f=letterFile.files[0];if(!f)return;
 try{
  if(f.size>250000)throw Error();
  const value=(await f.text()).trim();
  if(!value||value.includes('\0'))throw Error();
  annualLetter=value;showYear();openLetter()
 }catch{alert(zh?'请选择纯文本信件。':'Choose a plain text letter.')}
 finally{letterFile.value=''}
};
function letterEntry(add){
 if(!privateVisible||location.protocol!=='file:')return;
 const b=add(card,'button',annualLetter?(zh?'✉ 给我的年末信':'✉ My year-end letter'):(zh?'导入年末信 · TXT':'Import letter · TXT'));
 b.onclick=()=>annualLetter?openLetter():letterFile.click()
}
function splitLetter(text,measure,width,limit){
 const lines=[];
 for(const paragraph of text.trim().split(/\n+/)){
  let row='';
  for(const ch of Array.from(paragraph)){
   if(row&&measure(row+ch)>width){lines.push(row);row=''}
   row+=ch
  }
  if(row)lines.push(row);
  lines.push('')
 }
 const pages=[];
 while(lines.length){
  const page=lines.splice(0,limit);if(page.some(Boolean))pages.push(page);
  while(lines[0]==='')lines.shift()
 }
 return pages
}
function openLetter(){
 if(!privateVisible||!annualLetter)return;
 const box=letterBox;box.replaceChildren();
 const add=(tag,label)=>{const node=document.createElement(tag);node.textContent=label;box.append(node);return node};
 const quit=add('button',zh?'关闭':'Close');quit.style.float='right';quit.onclick=()=>box.close();
 add('h3',zh?'私人信件 · __YEAR__':'Private · __YEAR__');
 const save=add('button',zh?'保存信件 TXT':'Save letter TXT');
 const film=add('button',zh?'单独导出信件视频':'Export letter video');
 const status=add('p','');
 const link=add('a','');link.hidden=true;
 const body=add('article',annualLetter);
 let url,recording=false,abort=false;
 const clear=()=>{if(url)URL.revokeObjectURL(url);link.hidden=true;link.removeAttribute('href')};
 box.onclose=()=>{abort=true;clear();body.textContent=''};
 function offer(blob,ext){
  clear();url=URL.createObjectURL(blob);link.href=url;link.download='Letter-__YEAR__-private.'+ext;
  link.textContent=zh?'保存私人信件 · '+ext:'Save private letter · '+ext;link.hidden=false
 }
 save.onclick=()=>{offer(new Blob([annualLetter],{type:'text/plain;charset=utf-8'}),'txt');link.click()};
 film.onclick=async()=>{
  if(recording){abort=true;return}
  if(!confirm(zh?'视频会包含完整私人信件，不含照片和路线。继续吗？':'This separate video contains your full private letter, without photos or route. Continue?'))return;
  clear();save.disabled=true;recording=true;film.textContent=zh?'取消':'Cancel';
  let stream,rec,failed=false;
  const stopIfHidden=()=>{if(document.hidden)abort=true};
  document.addEventListener('visibilitychange',stopIfHidden);
  try{
   const canvas=document.createElement('canvas');canvas.width=720;canvas.height=1280;
   const c=canvas.getContext('2d');const font='32px Georgia,"Kaiti SC","Songti SC",serif';
   c.font=font;
   const pages=splitLetter(annualLetter,t=>c.measureText(t).width,554,17);
   stream=canvas.captureStream(10);
   const mimeType=['video/mp4','video/webm'].find(m=>MediaRecorder.isTypeSupported(m));
   rec=new MediaRecorder(stream,{mimeType,videoBitsPerSecond:1400000});
   const parts=[];rec.ondataavailable=e=>{if(e.data.size)parts.push(e.data)};
   rec.onerror=()=>{failed=true};
   const finished=new Promise(resolve=>rec.onstop=resolve);
   rec.start();
   for(const [i,lines] of pages.entries()){
    const ms=Math.max(4800,lines.join('').length*(zh?166:75));
    const start=performance.now();
    status.textContent=(zh?'保持前台 · 第 ':'Keep visible · ')+(i+1)+' / '+pages.length;
    c.save();c.scale(2/3,2/3);nightPaper(c,1920);c.restore();
    c.fillStyle='#fff5df';c.beginPath();c.roundRect(40,78,640,1124,18);c.fill();
    c.textAlign='center';c.fillStyle='#99583a';c.font='30px Georgia';c.fillText('✧   __YEAR__   ✧',360,161);
    c.textAlign='left';c.font=font;c.fillStyle='#254860';
    lines.forEach((line,j)=>c.fillText(line,83,238+j*51,555));
    c.textAlign='center';c.fillStyle='#91573b';c.font='25px Georgia';c.fillText((i+1)+'  /  '+pages.length,360,1145);
    while(performance.now()-start<ms){
     if(abort||failed||!box.open)throw Error();
     c.fillStyle='#b07647';c.fillRect(84,1090,552*(performance.now()-start)/ms,3);
     await new Promise(resolve=>setTimeout(resolve,110))
    }
   }
   rec.stop();await finished;
   if(abort||!parts.length||failed)throw Error();
   offer(new Blob(parts,{type:rec.mimeType}),rec.mimeType.includes('mp4')?'mp4':'webm');status.textContent=''
  }catch{status.textContent=abort?'':(zh?'视频生成失败，请使用新版 Chrome。':'Try a recent Chrome browser.')}
  finally{
   document.removeEventListener('visibilitychange',stopIfHidden);
   if(rec?.state==='recording')rec.stop();stream?.getTracks().forEach(t=>t.stop());
   save.disabled=false;recording=abort=false;film.textContent=zh?'单独导出信件视频':'Export letter video'
  }
 };
 box.showModal();box.scrollTop=0
}
