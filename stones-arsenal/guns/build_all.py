"""Rebuilds the resources of every gun, or of the ones named: python3 build_all.py [mossberg-590 ...]"""
import os, subprocess, sys
import arsenal
names = sys.argv[1:] or sorted(d for d in os.listdir(arsenal.HERE) if os.path.exists(os.path.join(arsenal.HERE, d, 'build.py')))
names.sort(key=lambda n: n == 'harness')     # last, because its icons show the finished launchers
for n in names:
    print(n, flush=True); subprocess.run([sys.executable, 'build.py'], cwd=os.path.join(arsenal.HERE, n), check=True)
subprocess.run([sys.executable, 'check.py'], cwd=arsenal.HERE, check=True)
