"""《伽罗瓦理论》三册电子版验收。

命令为 python 检查三册.py "三个 PDF 解压到的文件夹"。请使用普通 Python 模式。
依赖 PyMuPDF 与 pypdfium2。验收所用版本为 1.26.6、5.13.0。
全程离线。只打开所给目录的三册书，不启动网页，也不向 PDF 写入内容。
题干的比较用排印数据副本，以便忽略页眉、页脚及脚注号。
"""

from pathlib import Path
from urllib.parse import unquote
from ctypes import c_float, c_int, create_string_buffer, byref
from collections import Counter
import sys, re, collections, difflib
import fitz
import pypdfium2 as pdfium
import pypdfium2.raw as api

if not __debug__:
    raise RuntimeError("请去掉 -O 后运行，以免关闭核查断言。")

# 减少后备字体差异对文本提取的影响。用于本书所附的三册。
def squeeze(s):
    return re.sub(r'\s+', '', s)

def read_target(ref, doc):
    """PDFium 读取跳转动作所指定的页及坐标，返回左下角为原点的点数。"""
    assert ref
    n = api.FPDFDest_GetDestPageIndex(doc, ref)
    args = [c_int() for _ in range(3)] + [c_float() for _ in range(3)]
    ok = api.FPDFDest_GetLocationInPage(ref, *[byref(z) for z in args])
    if not ok:
        return n, None, None
    return n, args[3].value if args[0].value else None, args[4].value if args[1].value else None

def pdfium_file(action):
    n = api.FPDFAction_GetFilePath(action, None, 0)
    assert 0 < n < 1000
    buf = create_string_buffer(n)
    api.FPDFAction_GetFilePath(action, buf, n)
    return buf.value.decode("utf-8")

def verify_files(paths, verbose=True):
    files = [Path(p).resolve(strict=True) for p in paths]
    pdf_a = [fitz.open(p) for p in files]
    pdf_b = [pdfium.PdfDocument(str(p)) for p in files]
    data = [p.resolve_names() for p in pdf_a]
    logs, wrong, targets = [], [], []
    result = []
    num = [30, 8, 15, 19, 18, 13, 14, 19]
    questions = {"gtm.q%d-%d" % (i, j) for i, m in enumerate(num, 1) for j in range(1, m + 1)}
    paper = pdf_a[0]
    appendix = {k for k in data[0] if re.fullmatch(r"gtm.errE\d{3}", k)}
    rows = sorted(k for k in data[2] if re.fullmatch(r"gtm.E\d{3}", k))
    assert {"gtm.err" + k[4:] for k in rows} == appendix and len(rows) > 0
    assert {k for k in data[0] if re.fullmatch(r"gtm.q\d+-\d+", k)} == questions
    assert {k for k in data[1] if re.fullmatch(r"gtm.q\d+-\d+", k)} == questions
    assert len({k for k in data[0] if re.fullmatch(r'gtm.a\d+-\d+', k)}) == 125
    assert len({k for k in data[0] if k.startswith("gtm.eq:")}) == 39
    assert all(f'gtm.s{i}' in data[0] for i in range(1, 72))
    for i, path in enumerate(files):
        d, e = pdf_a[i], pdf_b[i]
        counter, crossed = Counter(), Counter()
        assert len(d) == len(e)
        toc = d.get_toc(simple=False)
        names = set()
        for level,title,page,state in toc:
            assert 1 <= page <= len(d)
            key = state.get('nameddest')
            if key:
                names.add(key)
                assert data[i][key]['page'] + 1 == page
        if i == 1:
            assert questions <= names
        if i == 2:
            assert set(rows) <= names
        for idx, p in enumerate(d):
            f = e[idx]
            h = p.rect.height
            text = p.get_text()
            assert len(text) > 20 and "??" not in text and "\ufffd" not in text
            for lk in p.get_links():
                box = lk['from']
                x, y = (box.x0+box.x1)/2, h - (box.y0+box.y1)/2
                assert p.rect.contains(fitz.Point(x,h-y))
                active = api.FPDFLink_GetLinkAtPoint(f, x, y)
                if not active:
                    wrong.append((i,idx+1,x,y,'empty center'))
                    continue
                action = api.FPDFLink_GetAction(active)
                kind = api.FPDFAction_GetType(action)
                if lk.get('uri'):
                    assert lk['uri'].startswith('https://')
                    counter['web'] += 1
                    continue
                if lk.get("file"):
                    j = 0
                    name, uri = unquote(lk['file']).split('#',1)
                    assert uri.startswith('nameddest=')
                    key = uri[len('nameddest='):]
                    assert i in (1,2)
                    assert name == files[0].name and (path.parent/name).samefile(files[0])
                    assert kind == 2 and pdfium_file(action) == name, (i,idx+1,name,kind)
                    code = d.xref_object(lk['xref'])
                    assert '/S /GoToR' in code
                    for label,encoding in [("F","utf-8"),("UF","utf-16")]:
                        hx = re.search(r"/"+label+r"\s*<([0-9A-Fa-f]+)>",code)
                        assert hx and bytes.fromhex(hx[1]).decode(encoding)==name
                    assert re.search(r"/D\s*\(([^()]*)\)",code)[1]==key
                    counter['cross'] += 1
                    crossed[key] += 1
                    ref = api.FPDFAction_GetDest(pdf_b[0],action)
                else:
                    j = i
                    key = lk['nameddest']
                    uri = 'nameddest=' + key
                    counter['local'] += 1
                    ref = api.FPDFLink_GetDest(e,active) or api.FPDFAction_GetDest(e, action)
                # MuPDF 构造实际视窗。PDFium 从链接矩形中心读取动作并在目标文档执行定位。
                target = data[j][key]
                pa, xa, ya = pdf_a[j].resolve_link('#'+uri)
                pb, xb, yb = read_target(ref, pdf_b[j])
                ok = target['page']==pa==pb
                if xb is not None:
                    ok &= abs(xa-xb)<0.03
                if yb is not None:
                    ok &= abs(ya+yb-pdf_a[j][pa].rect.height)<0.03
                if not ok:
                    wrong.append((i,idx+1,key,pa,xa,ya,pb,xb,yb))
                if j!=i:
                    targets.append((i,idx+1,key,pa+1,round(xa,2),round(ya,2)))
            f.close()
        if i==1:
            assert questions <= set(crossed)
        if i==2:
            assert appendix <= set(crossed)
        logs.append(f"{path.name}  共 {len(d)} 页，书签 {len(toc)}，册内链接 {counter['local']}，跨册链接 {counter['cross']}，网页区域 {counter['web']}。")
        result.append(dict(counter))
    if verbose:
        print('\n'.join(logs),flush=True)
    if wrong:
        for row in wrong[:25]:print(row)
        raise AssertionError(f"有 {len(wrong)} 处点击中心或落点需检查。")
    for k in rows:
        x = data[0]['gtm.err' + k[4:]]
        assert k[4:] in squeeze(paper[x['page']].get_text()), k
    for g,n in enumerate(num,1):
        for a in range(1,n+1):
            for t in [0,1]:
                item=data[t][f'gtm.q{g}-{a}']
                p=pdf_a[t][item['page']]
                y = p.rect.height - item['to'][1]
                txt=squeeze(p.get_textbox(fitz.Rect(54,y,525,y+29)))
                if t==1:
                    assert f'第{a}题' in txt and '译本题干' in txt,(g,a,t,txt[:70])
                else:
                    assert str(a)+'.' in txt,(g,a,t,txt[:70])
    if verbose:
        print(f"核对 71 节、39 个编号公式、136 道题、125 条原答及 {len(rows)} 条校记。")
        print(f"两种 PDF 引擎核对了 {sum(x.get('local',0) for x in result)} 个册内、{len(targets)} 个跨册链接的实际目标。")
    for e in pdf_b:e.close()
    for d in pdf_a:d.close()
    return logs,targets


def getstems(filename):
 d=fitz.open(filename); marks=collections.defaultdict(list)
 for i,p in enumerate(d):
  body=p.read_contents()
  for m in re.finditer(rb'/Stem(Start|End)\.(\d+)\.(\d+) MP',body):marks[tuple(map(int,m.groups()[1:]))].append((i,m.start(),m.end(),m[1]))
 text={}; spans={}; ranges={}
 for key,loc in marks.items():
  assert len(loc)==2 and loc[0][3]==b'Start' and loc[1][3]==b'End',(key,loc)
  beg,end=loc[0][0],loc[1][0]
  glyphs=[]
  for pi in range(beg,end+1):
   p=d[pi];contents=p.get_contents();assert len(contents)==1;cid=contents[0]
   buf=d.xref_stream(cid)
   l=loc[0][2] if pi==beg else 0
   r=loc[1][1] if pi==end else len(buf)
   cut=min([695]+[v['rect'].y0 for v in p.get_drawings() if abs(v['rect'].x0-59.528)<0.2 and 128<v['rect'].width<141 and .58<v['width']<.62])
   footboxes=[a['from'] for a in p.get_links() if a.get('nameddest','').startswith('Hfootnote.')]
   # 只在内存副本中略去题干外的文字，保留坐标变换、字形与题干内容。
   def purge(chunk):return re.sub(rb'\bBT\b.*?\bET\b',b' ',chunk,flags=re.S)
   q=purge(buf[:l])+buf[l:r]+purge(buf[r:])
   d.update_stream(cid,q)
   for span in p.get_texttrace():
    for u,gi,pt,bbox in span['chars']:
     x,y=pt
     if y<57 or y>cut:continue
     if chr(u).isspace():continue
     if any(fitz.Point(x+0.2,y-1) in box for box in footboxes):continue
     glyphs.append((chr(u),span['font'],round(span['size'],1),round(y,2),pi+1))
   d.update_stream(cid,buf)
  text[key]=''.join(g[0] for g in glyphs)
  spans[key]=glyphs
  ranges[key]=(beg+1,end+1)
 d.close()
 return text,spans,ranges
def compare(book,sol,show=True):
 A,ga,ra=getstems(book);B,gb,rb=getstems(sol)
 pairs={}; assert A.keys()==B.keys() and len(A)==136
 for key in A:
  a,b=A[key],B[key]
  if a!=b and show:
   print(key,ra[key],rb[key],len(a),len(b))
   for op,i,j,h,k in difflib.SequenceMatcher(None,a,b,autojunk=False).get_opcodes():
    if op!='equal': print(op, repr(a[i:j][:60]),repr(b[h:k][:60]), repr(a[max(0,i-12):j+12][:90]))
  pairs[key]={'equal':a==b,'na':len(a),'nb':len(b),'book':ra[key],'solution':rb[key],'A':a,'B':b}
 print(f'按排印字形对比 {len(pairs)} 对题干，{sum(e["equal"] for e in pairs.values())} 对相同。共 {sum(e["na"] for e in pairs.values())} 个字形。')
 return pairs

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit('用法为 python 检查三册.py "三个 PDF 解压到的文件夹"')
    directory = Path(sys.argv[1]).expanduser()
    paths = [directory / ("(Harold M. Edwards)伽罗瓦理论 " + name + ".pdf")
             for name in ["中文翻译", "习题解答", "勘误"]]
    verify_files(paths)
    pairs = compare(paths[0], paths[1])
    assert all(z["equal"] for z in pairs.values())
    print("检查完成。")
