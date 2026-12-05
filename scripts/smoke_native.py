from pathlib import Path
import random,subprocess
R=Path(__file__).resolve().parents[1]
arrays=[[],[1],[2,1,1],list(range(128,0,-1)),[i%7 for i in range(1000)],random.Random(24).sample(range(10000),1000)]
s=''.join(f'{a} {len(x)} -1 0\n'+' '.join(map(str,x))+'\n' for a in range(4) for x in arrays)
for exe in ['counted','release']:
 r=subprocess.run([str(R/'_build'/exe)],input=s,text=True,capture_output=True,check=True);lines=r.stdout.splitlines();assert len(lines)==24 and all(x.split()[0]=='1' for x in lines),(exe,r.stdout);print('PASS',exe,24,'correctness cases')
