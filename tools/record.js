const brief=ISSHORT, fps=24, lengthSec=MOVIE_SECONDS, intro=brief?2:3,outro=brief?3:5;
const span=lengthSec-intro-outro, offsets=[0];
for(const slot of timings)offsets.push(offsets.at(-1)+slot.duration);
const speedMovie=offsets.at(-1)/span;
let movieIndex=Math.max(0,START_FRAME-72),prevTime=-1,seen='',changed=0,ended=false;
let actions=new WeakMap();
zh=CHINESE;audible=false;localize();update();
const movies=new Set();
async function nextMovieFrame(){
 if(movieIndex>=END_FRAME){say('pages '+movies.size);say(-1);return}
 const seconds=movieIndex/fps, clock=seconds*1000;
 let step=1;
 if(seconds<intro){
   frame(clock);step=brief?2:4
 }else if(seconds<lengthSec-outro){
   const t=(seconds-intro)*speedMovie;
   let i=offsets.findLastIndex(v=>v<=t),elapsed=t-offsets[i],slot=timings[i];
   if(i>=album.length)throw Error('time');
   overview=false;playing=true;follow=true;bookend=0;
   pos=i+elapsed/slot.duration;
   rate=speedMovie;update();
   playing=false;
   previous=clock-Math.min(75,prevTime<0?0:clock-prevTime);
   frame(clock);
   const key=prints.classList.contains('show')?i+':'+activeDay:'';
   if(key!==seen){changed=seconds;seen=key}
   if(key)movies.add(key);
   if(prints.querySelector('img')&&key){
    const list=[...prints.querySelectorAll('img')];
    if(list.some(img=>!img.complete))await Promise.all(list.map(img=>img.decode()));
    for(const img of list)img.parentNode.className=img.naturalWidth>img.naturalHeight?'landscape':'portrait';
   }
   const age=seconds-changed;
   if(key){
    [...prints.children].forEach((fig,n)=>{
     const f=Math.max(0,Math.min(1,(age-(brief?.09:.19)*n)/(brief?.37:.49)));
     const q=1-(1-f)**3;
     const angle=prints.children.length===1?-4:[-8,3,10][n];
     const lift=prints.children.length===1?0:[4,-9,6][n];
     fig.style.opacity=Math.min(1,f*1.55);
     fig.style.transform='translateY('+((1-q)*70)+'px) scale('+(0.7+q*.3)+') rotate('+angle*q+'deg) translateY('+lift*q+'%)';
    })
   }else for(const fig of prints.children){fig.style.opacity='0'}
   if(!brief){
    const remaining=(slot.offsets[activeDay+1]??slot.leave)-elapsed;
    if(key&&age>.96&&remaining>.8)step=Math.min(10,Math.max(1,Math.floor((remaining-.35)*fps/speedMovie)));
    else step=2;
   }
 }else{
   if(!ended){ended=true;overview=true;playing=false;pos=last;bookend=brief?0:2;update()}
   frame(clock);step=seconds<lengthSec-outro+1?2:5;
 }
 for(const a of document.getAnimations()){
   if(!actions.has(a))actions.set(a,clock);
   a.pause();a.currentTime=a.animationName?clock:clock-actions.get(a)
 }
 prevTime=clock;
 step=Math.min(step,END_FRAME-movieIndex);
 if(movieIndex<START_FRAME){
   movieIndex=Math.min(movieIndex+2,START_FRAME);queueMicrotask(nextMovieFrame);return
 }
 movieIndex+=step;
 say(step)
}
window.onload=async()=>{await document.fonts.ready;say('ready '+speedMovie);nextMovieFrame()}
