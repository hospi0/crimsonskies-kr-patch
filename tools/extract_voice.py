# -*- coding: utf-8 -*-
"""원본 XISO 의 영어 대사 묶음 → work/voice/<이름>.wav (같은 이름이 둘이면 알림)"""
import sys, os, io, zipfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from xiso import Xiso
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N = r'C:\claude\roms\xbox\Crimson Skies - High Road to Revenge (Asia) (En,Fr,De,Zh,Ko).xiso'
x = Xiso(N); F = x.files(); O = os.path.join(ROOT, 'work', 'voice'); os.makedirs(O, exist_ok=True); seen = {}
for z in ('AX', 'CH', 'LC', 'MP', 'SH', 'cinematics', 'generic'):
    o, n = F[z + '_dialog_sound.zip']; x.f.seek(o); Z = zipfile.ZipFile(io.BytesIO(x.f.read(n))); c = 0
    for i in Z.namelist():
        if not i.lower().endswith('.wav'): print('기타', i) if not i.endswith('/') else None; continue
        k = i.split('/')[-1]; b = Z.read(i)
        if k.lower() in seen and seen[k.lower()][1] != b: print('이름 겹침', i, seen[k.lower()][0])
        seen[k.lower()] = (i, b); open(os.path.join(O, k), 'wb').write(b); c += 1
    print(z, c)
print('전체', len(seen))
o, n = F['cinematics_sound.zip']; x.f.seek(o); L = zipfile.ZipFile(io.BytesIO(x.f.read(n))).namelist(); print('컷신 소리', len(L), L[:60])
