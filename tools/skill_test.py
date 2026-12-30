"""Offline test of the exact packaged replay, isolated from the owner's home."""
import os, tempfile, datetime, pathlib, subprocess, json, sys, zipfile
P=pathlib.Path
script=P('.agents/skills/my-life-on-earth/scripts/yearbook.py')
with tempfile.TemporaryDirectory() as tmp:
    env=dict(os.environ, HOME=tmp, TZ='UTC')
    def run(*args):
        return subprocess.check_output([sys.executable,str(script),*args],env=env,text=True)
    log=run('start','2024','--demo')
    tag=log.splitlines()[0].split('=')[1]
    d=P(tmp)/'Library/Application Support/My Life on Earth/Runs'/tag
    assert len(json.loads((d/'pages.json').read_text()))==2
    data=[{'id':'one','current_node':'a','mapping':{
        'a':{'message':{'author':{'role':'user'},'create_time':1704110400,'content':{'parts':['never copy this input']}}},
        'b':{'message':{'author':{'role':'user'},'create_time':1704196800}}}}]
    archive=d/'export.zip'
    with zipfile.ZipFile(archive,'w') as z:z.writestr('conversations-1.json',json.dumps(data))
    (d/'notes.json').write_text(json.dumps({'0:0':['示例','Only a test']}))
    (d/'letter.txt').write_text('Dear Sample </script> example')
    (d/'stories.json').write_text(json.dumps([dict(chat='2024-01-01',photo='2024-01-02',zh='示例',en='Sample')]))
    file=P(run('finish',tag,'--name','Sample','--chats',str(archive)).splitlines()[0])
    s=file.read_text()
    assert 'never copy this input' not in s and 'Dear Sample </script>' not in s
    assert 'Only a test' in s and 'Dear Sample' in s and '"messages":1' in s
    assert 'Dear Sample' not in (d/'My Life on Earth 2024.html').read_text()
    assert not file.stat().st_mode&0o077
    subprocess.run(['node','-e',"""const fs=require('fs'),assert=require('node:assert/strict'),s=fs.readFileSync(process.argv[1],'utf8');
    new Function(s.slice(s.lastIndexOf('<script>')+8,s.lastIndexOf('</script>')));
    const stats=new Function(s.slice(s.indexOf('function insights('),s.indexOf('let insightCache'))+'return insights')();
    const [a,b]=s.split('const album=')[1].split(';const rows=');
    const data=stats(JSON.parse(a),JSON.parse(b.split(',T=THREE')[0]),2024,{days:{'2024-01-01':1}});
    assert.deepEqual([data.streak,data.frames,data.shared.length,data.months[0].cities.size],[2,2,1,2])
    """,str(file)],check=True)
    print('Packaged demo, isolated chat count, letter, notes, permissions and timeline passed')
    sys.path.insert(0,str(script.parent))
    from moments import prompt,parse
    dates={'2024-01-01','2024-01-02'}
    assert prompt(2024,dates,None).count('01-01')==1
    raw='01-01|W|示例|Example </script>\n01-01|D|重复|Duplicate\n01-03|D|错误|Wrong'
    assert list(parse(raw,dates,2024)[0])==['2024-01-01']
    (d/'letter.txt').unlink()
    (d/'response.txt').write_text(raw+'\n01-02|M|例子|Sample\n===LETTER===\nTest letter')
    log=run('finish',tag)
    assert 'reflections 2 of 2' in log
    replay=P(log.splitlines()[1]).read_text()
    assert 'Test letter' in replay and 'Example </script>' not in replay
    assert 'function bestWeek' in replay and 'const moments=' in replay
