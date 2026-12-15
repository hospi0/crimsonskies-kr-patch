# -*- coding: utf-8 -*-
"""원본 XISO 사본에 새 default.xbe 를 끝에 붙이고 폴더 항목(시작 섹터·크기)만 고침.  build_iso.py <원본> <출력>"""
import sys, os, struct, shutil, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from xiso import Xiso
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src, dst = sys.argv[1:3]; assert os.path.abspath(src) != os.path.abspath(dst)
new = open(os.path.join(ROOT, 'work', 'build', 'default.xbe'), 'rb').read()
old = open(os.path.join(ROOT, 'work', 'iso', 'default.xbe'), 'rb').read()
x = Xiso(src); x.f.seek(x.root_sector * 2048); d = x.f.read(x.root_size)
i = d.lower().index(b'default.xbe') - 14; assert d[i + 13] == 11
s, n = struct.unpack_from('<II', d, i + 4); x.f.seek(s * 2048); assert n == len(old) and x.f.read(n) == old, '원본 실행 파일이 다름'
size = os.path.getsize(src); assert size % 2048 == 0
shutil.copyfile(src, dst)
with open(dst, 'r+b') as f:
    f.seek(size); f.write(new + b'\0' * (-len(new) % 2048))
    f.seek(x.root_sector * 2048 + i + 4); f.write(struct.pack('<II', size // 2048, len(new)))
a, b = Xiso(src).files(), Xiso(dst).files()
assert a.keys() == b.keys(); print('위치·크기 바뀐 파일', [k for k in a if a[k] != b[k]], '전체', len(a))
o, n = b[[k for k in b if k.lower() == 'default.xbe'][0]]
with open(dst, 'rb') as f: f.seek(o); assert f.read(n) == new
print('검산 통과', os.path.getsize(dst))
