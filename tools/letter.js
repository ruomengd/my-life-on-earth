let annualLetter=/*LOCAL_LETTER*/"";
const assistantSource=/*ASSISTANT_SOURCE*/"";
function letterEntry(add){
 if(!privateVisible||!annualLetter)return;
 const paper=add(card,'details','');paper.className='letter';
 const title=add(paper,'summary',zh?'✉  给你的年末信':'✉  A year-end letter for you');
 if(assistantSource)add(title,'small',(zh?'来自 ':'From ')+assistantSource);
 add(paper,'article',annualLetter);
}
