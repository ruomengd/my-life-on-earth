from pathlib import Path
import base64
s=Path('earth.html').read_text().replace('// INSIGHT_MODULE',Path('tools/insights.js').read_text()).replace('// LETTER_MODULE',Path('tools/letter.js').read_text()).replace('// JOURNAL_CODE',Path('tools/journal.js').read_text()).replace('THREE_LIB',Path('work/three.js').read_text()).replace('LICENSE_TEXT',Path('work/LICENSE').read_text())
s=s.replace('assets/companions.png','data:image/png;base64,'+base64.b64encode(Path('assets/companions.png').read_bytes()).decode())
for f in ['coast.png']:s=s.replace(f,base64.b64encode(Path('work/'+f).read_bytes()).decode())
s=s.replace("CAVEAT_DATA",base64.b64encode(Path("work/caveat.ttf").read_bytes()).decode()).replace("MUSIC_DATA",base64.b64encode(Path("assets/Cloud-Waltz.mp3").read_bytes()).decode())+"<!-- "+Path("work/caveat-license").read_text()+" -->"
s=s.replace("KAI_DATA",base64.b64encode(Path("work/postcard.ttf").read_bytes()).decode()).replace("</head>","</head>")+"<!-- "+Path("work/kai-license").read_text()+" -->"
Path('work/Bundle.app/Contents/Resources/template.html').write_text(s)
