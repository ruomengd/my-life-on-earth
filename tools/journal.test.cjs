const assert=require('node:assert/strict'),fs=require('node:fs')
const summarize=new Function(fs.readFileSync('tools/journal.js','utf8')+';return monthlyNotes')()
const msg=(role,text,month=1,parent=null)=>({parent,message:{author:{role},create_time:new Date(2026,month,12,12).getTime()/1000,content:{parts:[text]}}})
const data=[{current_node:'c',mapping:{
 a:msg('user','我终于把它写完了'),b:msg('assistant','我担心',2,'a'),c:msg('user','recipe',3,'b'),
 d:msg('user','我担心',4)
}},{mapping:{x:msg('user','passport 123456789',5),y:msg('user','interview',-1)}}]
const json=JSON.stringify(data)
async function test(){
 const direct=await summarize(new File([json],'conversations.json'),2026)
 assert.deepEqual([...direct.keys()],['2026-02-12','2026-04-12'])
 assert.match([...direct.values()][0][0],/终于/)
 for(const mode of ['ZIP_STORED','ZIP_DEFLATED']){
  const zip=require('node:child_process').execFileSync('python3',['-c',`import zipfile,sys,io
b=io.BytesIO()
with zipfile.ZipFile(b,'w',zipfile.${mode}) as z:
 z.writestr('other.json','invalid')
 z.writestr('folder/conversations-001.json',sys.stdin.read())
 z.writestr('conversations-002.json','[]')
sys.stdout.buffer.write(b.getvalue())`],{input:json})
  assert.deepEqual(await summarize(new File([zip],'test.zip'),2026),direct)
 }
 await assert.rejects(summarize(new File([json],'test.json'),2024))
}
test().catch(e=>{console.error(e);process.exitCode=1})
