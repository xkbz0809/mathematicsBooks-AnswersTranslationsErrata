"""在完整解压的 PDF 包上核对跨文件链接。
用法为 python pdf_links.py "正式 PDF 所在目录" 。需要 PyMuPDF 1.26.6。
保留第三包内本脚本和“勘误定位表.csv”的相对位置。
"""
from pathlib import Path
from urllib.parse import unquote
from collections import defaultdict
import re
import csv
import sys
import pymupdf as pdf

if not __debug__:
    raise RuntimeError('请不要使用关闭断言的 -O 选项。')
root=Path(sys.argv[1] if len(sys.argv)>1 else '.')
table=Path(__file__).resolve().parent.parent/'勘误定位表.csv'
book_name='[(A. G. Hamilton)数理逻辑（修订版）] 中文翻译.pdf'
err_name='[(A. G. Hamilton)数理逻辑（修订版）] 勘误.pdf'
book=pdf.open(root/book_name)
err=pdf.open(root/err_name)
def compact(s):
    return re.sub(r'\s+','',s)

groups=defaultdict(list)
with table.open(encoding='utf-8-sig', newline='') as f:
    for data in csv.DictReader(f):
        groups[int(data['勘误册页码'])].append(data)
n=0
for j,p in enumerate(err,1):
    targets=[l for l in p.get_links() if l['kind']==pdf.LINK_GOTOR]
    rows=groups[j]
    assert len(targets)==2*len(rows),(j,len(targets),len(rows))
    for k,row in enumerate(rows):
        id_=row['编号']
        assert id_ in p.get_text()
        for z,field in enumerate(('译文','译注')):
            link=targets[k*2+z]
            assert unquote(link['file'])==book_name,(id_,'文件名')
            page=int(row[field+'PDF顺序页'])-1
            assert page==link['page'],(id_,'目标页')
            page_label=book[page].get_label()
            assert page_label==row[field+'页码'],(id_,'页码标签')
            name=field+'第'+page_label+'页'
            assert compact(p.get_text(clip=link['from']+(-1,-1,1,1)))==name,(id_,'链接文字')
            action=err.xref_get_key(link['xref'],'A/D')[1]
            xyz=re.fullmatch(r'\[\s*(\d+)\s*/XYZ\s+0\s+([\d.]+)\s+null\s*\]',action)
            assert xyz and int(xyz[1])==page,(id_,'跳转类型')
            top=book[page].rect.height-float(xyz[2])
            assert abs(top-float(row[field+'距页顶（点）']))<.02,(id_,'纵坐标')
            visible=compact(book[page].get_text(clip=(50,top,545,min(top+90,783))))
            assert visible and (field=='译文' or id_ in visible),(id_,'译注编号')
            n+=1
assert n==376
print(f'跨文件跳转全部通过，共 {n//2} 条记录、{n} 个目标。')
