"""运行随附的有限算例。输出只在标准输出中显示。"""
import sys,subprocess,os
from pathlib import Path
SCRIPTS=('tmchecks ramcheck boolchecks ntcheck blocks7 strict7 fixpoint8 circuit8 outer8 bits8 rotations8 tables8 compact8 composed8 reduction9 radicals9 polygon9 budget9 precision9 pruning10 random11 approx13 batch13 recheck13 scores13 tour13 cover13 selector13 steiner13 plane_steiner13 parallel15 flow15 width16 walk16 examples verify17 subcubes17 layers17 defaults17 counts18 schedule19 theory20 padding20 leaves20 localchecks').split()
if __name__=='__main__':
    base=Path(__file__).resolve().parent
    env=os.environ.copy()
    env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
    env.pop('PYTHONOPTIMIZE',None)
    for tool in SCRIPTS:
        print('\n==',tool+'.py','==',flush=True)
        subprocess.run([sys.executable,'-B',str(base/(tool+'.py'))],cwd=base,env=env,check=True)
    print('\n核算全部通过。')
