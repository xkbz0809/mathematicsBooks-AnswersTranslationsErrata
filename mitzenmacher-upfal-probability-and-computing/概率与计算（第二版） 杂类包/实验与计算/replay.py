"""按章复算《概率与计算》各项实验。在新目录执行，随附数据不受影响。"""
from pathlib import Path
from time import monotonic
import argparse
import itertools
import os
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
CHAPTERS = (1,5,6,7,8,9,10,11,12,13,14,15,16,17)

def replay(out, chapters, threads, use_openmp):
    # 不在随附数据目录里直接写入。每个实验在同一次复算内共用中间结果。
    out = out.resolve()
    out.mkdir(parents=True,exist_ok=False)
    print("复算目录", out, flush=True)
    for ext in ("*.py","*.cpp"):
        for p in HERE.glob(ext):
            if p.name!="replay.py":
                shutil.copyfile(p, out/p.name)
    env = dict(os.environ, OMP_NUM_THREADS=str(threads), OPENBLAS_NUM_THREADS="1",
               MKL_NUM_THREADS="1", PYTHONUTF8="1", MPLBACKEND="Agg")
    compiler = os.environ.get("CXX","g++")
    def command(args, save=None, read=None, append=False):
        print("  ", " ".join(str(a) for a in args),
              ("< "+read) if read else "",
              ((">> " if append else "> ")+save) if save else "", flush=True)
        src = (out/read).open("rb") if read else None
        dst = (out/save).open("ab" if append else "wb") if save else None
        try:
            subprocess.run(args, check=True, cwd=out, env=env, stdin=src, stdout=dst)
        finally:
            if dst: dst.close()
            if src: src.close()
    def py(stem,args=(),save=None,append=False):
        command([sys.executable,stem+".py",*map(str,args)],save or stem+".txt",append=append)
    def cpp(stem,ext=".csv",args=(),omp=False,read=None):
        obj = out/(stem+(".exe" if os.name=="nt" else ".bin"))
        flags = ["-fopenmp"] if use_openmp and omp else []
        command([compiler,"-std=c++17","-O3",*flags,stem+".cpp","-o",obj])
        command([obj,*map(str,args)],stem+ext if ext else None,read)
    def compare(stage):
        # 忽略换行符风格。小数末位差异也报告，供使用其他数学库时复查。
        for p in sorted(out.iterdir()):
            if p.suffix not in (".csv",".txt") or p.name in checked: continue
            expected=HERE/p.name
            if not expected.exists(): continue
            checked.add(p.name)
            with expected.open(encoding="utf-8") as old, p.open(encoding="utf-8") as new:
                for i,(a,b) in enumerate(itertools.zip_longest(old,new),1):
                    if a!=b:
                        print("  差异",p.name,"首个不同的行号",i,flush=True)
                        mismatches.append(p.name)
                        break
                else: print("  一致",p.name,flush=True)
        print("完成第",stage,"章",flush=True)
    checked=set()
    mismatches=[]
    t0=monotonic()
    for ch in chapters:
        print("\n第",ch,"章",flush=True)
        if ch==1:
            py("ex01_26")
        elif ch==5:
            cpp("tree_05_08")
            py("tree_summary",save="tree-table.tex")
            py("connect_05_21",save="connect-rows.tex")
        elif ch==6:
            py("verify_06_15")
            cpp("lll_06_22")
            py("lll_summary")
        elif ch==7:
            py("markov_07")
        elif ch==8:
            py("queues_08")
        elif ch==9:
            py("cdf_09_06")
            py("normal_09")
            py("em_09_11")
        elif ch==10:
            py("extract_10_12")
        elif ch==11:
            cpp("mst_11_06")
            py("mst_summary",save="mst-table.tex")
        elif ch==12:
            py("tv_12_01")
            py("grid_12_17",["sample",0.01,"--seed",1217001])
            py("grid_12_17",["count",0.1,0.001,"--seed",1217001,
                            "--output","grid_12_17.csv"],append=True)
            py("grid_12_17",["check"],append=True)
            py("grid_exact_12_17")
        elif ch==13:
            cpp("lcs_13_16",args=[13,256],omp=True)
            cpp("lcs_upper_13_16",args=[10,455,485,5])
        elif ch==14:
            py("square_14_04")
        elif ch==15:
            py("min_15_10")
            cpp("min_exact_15_10",ext=".txt")
        elif ch==16:
            py("heavytail_16")
            py("conditional_16_14")
        elif ch==17:
            py("offset_17")
            cpp("balance_17",ext=None)
            py("balance_summary")
            cpp("stash_17_17",omp=True)
            cpp("stash_more_17_17",omp=True,read="stash_17_17.csv")
            cpp("walk_17_20",omp=True)
            py("cuckoo_summary")
        compare(ch)
    if set(chapters)==set(CHAPTERS):
        for p in sorted(HERE.iterdir()):
            if p.suffix in {".csv",".txt"} and p.name not in checked:
                print("未生成",p.name)
                mismatches.append(p.name)
    print("比较了",len(checked),"个数据或文本文件，历时 %.2f 秒"%(monotonic()-t0))
    if mismatches:
        print("请复查",*mismatches)
        return 1
    return 0

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    choice=ap.add_mutually_exclusive_group(required=True)
    choice.add_argument("--all",action="store_true",help="复算全部实验，含大型计算")
    choice.add_argument("--chapters",nargs="+",choices=CHAPTERS,type=int,help="指定一个或多个章号")
    ap.add_argument("--out",type=Path,help="使用尚不存在的目录，默认在新的临时文件夹中保存")
    ap.add_argument("--threads",type=int,default=4,help="OpenMP 线程数，默认 4")
    ap.add_argument("--no-openmp",action="store_true",help="省去 -fopenmp，串行执行")
    opt=ap.parse_args()
    if opt.threads<1:ap.error("线程数必须为正")
    out=opt.out or Path(tempfile.mkdtemp(prefix="probability-"))/"replay"
    if out.exists():ap.error("输出目录已经存在，请另选新目录")
    sys.exit(replay(out,CHAPTERS if opt.all else list(dict.fromkeys(opt.chapters)),opt.threads,not opt.no_openmp))
