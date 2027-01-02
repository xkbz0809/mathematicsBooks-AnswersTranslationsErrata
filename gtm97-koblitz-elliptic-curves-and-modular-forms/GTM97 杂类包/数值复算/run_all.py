"""在本目录以 python run_all.py 启动全部有限项复算。"""
from pathlib import Path
import subprocess
import sys


if __name__ == '__main__':
    if not __debug__:
        sys.exit('核算需要启用 assert。请去掉 -O 或 PYTHONOPTIMIZE。')
    base = Path(__file__).resolve().parent
    for job in ('i1.py', 'i9.py', 'ii2.py', 'ii6.py', 'iii4.py',
                'iii_series.py 512', 'iii_hecke.py 512',
                'iv_coeff.py 512', 'iv4.py 512'):
        print('\n──', job, '──', flush=True)
        subprocess.run([sys.executable, '-X', 'utf8', *job.split()],
                       cwd=base, check=True)
    print('\n9 项复算全部通过。')
