"""Build the printable review addendum, preserve original report pages, and emit a local audit ledger."""
from pathlib import Path as P
import sys,json,html,fitz,shutil,os
from playwright.sync_api import sync_playwright
esc=lambda s:html.escape(str(s))
root=P(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
info=json.loads((root/'内容.json').read_text())
title=info['title']
old=[root/t for t in info.get('old',[])]
offset=sum(fitz.open(f).page_count for f in old)
pages=[]
def block(x):
 typ=x[0]
 if typ=='p':return '<p>'+esc(x[1])+'</p>'
 if typ=='h':return '<h3>'+esc(x[1])+'</h3>'
 if typ=='li':return '<ul>'+''.join('<li>'+esc(s)+'</li>'for s in x[1:])+'</ul>'
 if typ=='fact':return '<div class="fact"><b>'+esc(x[1])+'</b><p>'+esc(x[2])+'</p></div>'
 if typ=='table':
  return '<table><thead><tr>'+''.join('<th>'+esc(s)+'</th>' for s in x[1])+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+esc(t)+'</td>'for t in row)+'</tr>'for row in x[2])+'</tbody></table>'
 if typ=='metrics':return '<div class="metrics">'+''.join('<div><strong>'+esc(k)+'</strong>'+esc(v)+'</div>'for k,v in x[1])+'</div>'
 if typ=='evidence':
  return '<div style="display:flex;align-items:center;justify-content:center;gap:4mm;margin:3mm 0 4mm">'+''.join('<figure style="margin:0;width:'+str(int(w))+'mm"><img style="width:100%;height:auto;display:block" alt="'+esc(label)+'" src="data:image/png;base64,'+esc(b64)+'"><figcaption style="margin-top:1.4mm;text-align:center;font:9pt/1.4 Noto Sans CJK SC,sans-serif;color:#43595d">'+esc(label)+'</figcaption></figure>' for label,w,b64 in x[1:])+'</div>'
 raise ValueError(x)
css="""@page{size:A4;margin:0}*{box-sizing:border-box}body{margin:0;color:#202831;font:11pt/1.68 'Noto Serif CJK SC','DejaVu Sans',serif}section{break-after:page;width:210mm;height:297mm;position:relative;padding:16mm 20mm 21mm}section:last-child{break-after:auto}header,footer,.metrics,h1,h3,b,thead{font-family:'Noto Sans CJK SC','DejaVu Sans',sans-serif}header,footer{font-size:9pt;color:#36565e;display:flex;justify-content:space-between;padding-bottom:3mm;border-bottom:1px solid #3f7275}
footer{width:170mm;position:absolute;bottom:12mm;left:20mm;border:0;border-top:1px solid #b7c7c8;padding:2mm 0 0}h1{color:#173d44;font-size:22pt;margin:8mm 0 6mm;line-height:1.33}h3{font-size:13pt;margin:5mm 0 1.5mm;color:#155761}p{margin:2mm 0 3mm;text-align:justify;overflow-wrap:anywhere}ul{padding-left:1.4em;margin:2mm 0}li{margin-bottom:2mm}table{width:100%;border-collapse:collapse;line-height:1.45;margin:4mm 0;font-size:10.1pt}td,th{padding:1.4mm 1.7mm;text-align:left;border-bottom:1px solid #d8dfe0}th{background:#194a50;color:#fff;font-weight:500;white-space:nowrap}td:nth-child(2),td:nth-child(3){min-width:3.25em}td:first-child{color:#154f57;white-space:nowrap}tr:nth-child(even) td{background:#f4f8f7}
.fact{margin:5mm 0;padding:1mm 4mm;background:#f3f7f7;border-left:3px solid #3d817b}.fact b{display:block;color:#184d4b;padding-top:1mm}.metrics{display:flex;justify-content:space-between;margin:6mm 0;padding:4mm 0;border-block:1px solid #b8cdca;color:#436569;font-size:10pt}.metrics div{flex:1}.metrics strong{display:block;font-size:22pt;line-height:1.3;color:#183d48}.tight table{font-size:9.4pt}.tight td{padding-block:.9mm}.tight p{font-size:10.6pt}.tight h3{margin-top:3.5mm}.tight h1{margin:6mm 0 4mm}"""
if any(v.get('large')for v in info['pages']):
 css+=""".clearprint p{font-size:12.25pt;line-height:1.78;margin:2.7mm 0 3.8mm}.clearprint h3{font-size:13.7pt;margin:5.4mm 0 2.4mm}.clearprint h1{font-size:22.5pt;margin:8mm 0 6mm}.clearprint table{font-size:10.6pt;line-height:1.55}.clearprint td{padding-block:1.6mm}.clearprint .fact b{font-size:12pt}.clearprint figcaption{font-size:9.7pt!important}"""
for i,pg in enumerate(info['pages'],offset+1):
 pages.append('<section class="'+('tight' if pg.get('tight') else '')+(' clearprint' if pg.get('large') else '')+'"><header><span>'+esc(title)+'</span><span>'+esc(pg['name'])+'</span></header><main><h1>'+esc(pg['head'])+'</h1>'+''.join(map(block,pg['blocks']))+'</main><footer><span>数译　·　增补复核　/　OpenAI Codex</span><span>'+str(i)+'　/　'+str(offset+len(info['pages']))+'</span></footer></section>')
out='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>'+esc(title)+' 复核续报</title><style>'+css+'</style><body>'+''.join(pages)+'</body></html>'
(root/'复核续报.html').write_text(out)
with sync_playwright() as pw:
 app=pw.chromium.launch(executable_path=shutil.which('chromium') or None,headless=True,timeout=180000,args=['--no-sandbox'])
 page=app.new_page();page.set_default_timeout(180000)
 page.set_content(out,wait_until='load')
 page.evaluate("document.fonts.ready")
 gaps=page.eval_on_selector_all('section',"(ss)=>ss.map(s=>Math.floor(s.querySelector('footer').getBoundingClientRect().top-s.querySelector('main').getBoundingClientRect().bottom))")
 print('footer gaps',gaps)
 assert min(gaps)>5,'A page needs to be shortened'
 page.pdf(path=str(root/'复核续报.pdf'),prefer_css_page_size=True,print_background=True,outline=True)
 app.close()
pdf=fitz.open(); toc=[]
for path in old:
 with fitz.open(path) as d:
  j=len(pdf)
  toc.append([1,'原报告 · '+path.stem,j+1])
  for level,txt,pg in d.get_toc():
   if 1<=pg<=len(d):toc.append([level+1,txt,j+pg])
  pdf.insert_pdf(d)
with fitz.open(root/'复核续报.pdf') as d:
 assert len(d)==len(info['pages'])
 pdf.insert_pdf(d)
toc.append([1,'新增两轮复核',offset+1])
if any(v.get('large')for v in info['pages']):
 css+=""".clearprint p{font-size:12.25pt;line-height:1.78;margin:2.7mm 0 3.8mm}.clearprint h3{font-size:13.7pt;margin:5.4mm 0 2.4mm}.clearprint h1{font-size:22.5pt;margin:8mm 0 6mm}.clearprint table{font-size:10.6pt;line-height:1.55}.clearprint td{padding-block:1.6mm}.clearprint .fact b{font-size:12pt}.clearprint figcaption{font-size:9.7pt!important}"""
for i,pg in enumerate(info['pages'],offset+1):toc.append([2,pg['head'],i])
pdf.set_toc(toc,collapse=2)
pdf.set_metadata(dict(title=title+' · 历轮复核变化',author='数译',subject='原复核记录及新增两轮复核'))
pdf.save(root/'历轮复核变化.pdf',garbage=3,deflate=True)
pdf.close()
