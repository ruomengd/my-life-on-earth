const assert=require('node:assert/strict')
const s=require('node:fs').readFileSync('earth.html','utf8')
new Function(s.slice(s.lastIndexOf('<script>')+8,s.lastIndexOf('</script>')))
const extract=(a,b)=>new Function(s.slice(s.indexOf('function '+a),s.indexOf(b))+';return '+a)()
const parse=extract('parseNotes','const initialLinks=')
const note={date:'2024-02-29',zh:'春天',en:'Spring'}
assert.equal(parse(JSON.stringify([note]),2024).size,1)
for(const list of [[note,note],[{...note,date:'2024-02-30'}],[{...note,en:''}],[]])assert.throws(()=>parse(JSON.stringify(list),2024))
assert.throws(()=>parse(JSON.stringify([note]),2025))
const facts=extract('yearFacts','const card=')
const data=facts(['A','B','A'].map(name=>[0,0,0,0,name,name,'JP']),[[['Jan 01']],[['Jan 01']],[['Feb 29']]],Array(3).fill({angleTo:()=>Math.PI/2}))
assert.deepEqual([Math.round(data.km),data.cities,data.countries,data.days,data.frequent.count],[20015,2,1,2,2])
const lookup=new Function('monthlyMode','zh','reflections',`
 const pageNotes={},builtInDiary=false, jan=Date.UTC(2024,0,1),dayNo=d=>d
 const album=[[[0],[1],[31]]]
 ${s.slice(s.indexOf('function privateLine'),s.indexOf('function playbackLine'))}
 return [0,1,2].map(j=>privateLine(0,j))
`)
const entries=new Map([['2024-01-02',['一月','January']]])
assert.deepEqual(lookup(true,true,entries),['那几天还在想 · 一月','一月',''])
assert.deepEqual(lookup(false,false,entries),['Around then · January','January',''])
assert.deepEqual(lookup(true,false,new Map()),['','',''])
const habits=facts([[0,0,0,0,'A','A','JP'],[0,0,0,0,'B','B','JP']],[[['Jan 01',['x'],'','','picnic'],['Jan 01',['x'],'','','picnic']],[['Jan 01',['x'],'','','night'],['Feb 02',[],'','','look']]],Array(2).fill({angleTo:()=>0}))
assert.deepEqual([habits.meals,habits.nights,habits.combo,habits.spread[0],habits.spread[1]],[1,1,1,2,0])
const letterSource=require('node:fs').readFileSync('tools/letter.js','utf8')
new Function(letterSource)
const render=new Function('privateVisible','zh','card',letterSource.replace('/*LOCAL_LETTER*/""','"Test"').replace('/*ASSISTANT_SOURCE*/""','"Other assistant"')+';return letterEntry')
for(const visible of [true,false]){
 const nodes=[]
 render(visible,true,{} )((p,tag,text)=>{nodes.push([tag,text]);return {}})
 assert.deepEqual(nodes,visible?[['details',''],['summary','✉  给你的年末信'],['small','来自 Other assistant'],['article','Test']]:[])
}
assert(!s.includes('导入手记')&&!s.includes('换成英里'))
assert(!s.slice(s.indexOf('async function recordBook')).includes('annualLetter'))
assert(s.includes('translate="no" aria-label="My Life on Earth"'))
assert(!s.includes("querySelector('h1').innerHTML"))
assert(!s.includes('html:lang(zh) header h1'))
assert(s.includes('canvas.width=1280;canvas.height=720'))
assert(s.includes('c.drawImage(preview.domElement,312,-143,935,935)'))
assert(!s.includes('Portrait video'))
