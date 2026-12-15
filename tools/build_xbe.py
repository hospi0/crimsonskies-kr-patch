# -*- coding: utf-8 -*-
r"""무전 자막 훅이 든 default.xbe 만들기.

구조 (docs §5)
  · 목표 안내문 위젯(함수표 0x2C270C)의 «그리기»(+0x24 = 0xFF860)·«소멸»(+0x00 = 0xFFC30)을 새 구역의 코드로 돌림
  · 그리기 때마다 PlayerUI+0x9A4(대사 관리자)의 상태(+0x5C==1)·무전 이름(+0x88)을 보고 표에서 한글 글을 찾아
    같은 종류 위젯 하나(W)를 화면 아래에 더 그림. 소멸 때는 우리 글부터 비움(글꼴 그림 참조가 남지 않게)
  · 새 구역: XBE 머리에 빈칸이 없어 .data1 을 이웃 XON_RD 와 합치고(주소 그대로) 남은 항목을 .krsub 로 씀
"""
import sys, os, struct, hashlib, re
from keystone import Ks, KS_ARCH_X86, KS_MODE_32
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
BASE = 0x10000; NEWVA = int(os.environ.get("KR_VA", "0x34A000"), 16)   # 흉내 땐 힙과 안 겹치는 주소로
CTOR, CLEAR, DRAW, SETTEXT, DTOR = 0xFFBC0, 0xFF810, 0xFF860, 0xFFC50, 0xFFC30
VT = 0x2C270C
YOFF = 198          # 화면 가운데(240)에서 아래로 — 아래 검은 띠(y 413~480) 안 (하스피 12-16)
P = lambda b, o: struct.unpack_from('<I', b, o)[0]


FONTOPEN = 0x1CC4CF      # XFONT 메모리에서 열기(자료, …): push 0x24870000


def h32(n):
    h = 5381
    for c in n.lower().encode(): h = (h * 33 ^ c) & 0xffffffff
    return h


def load():
    """data/subs.tsv: 이름<TAB>쪽1|쪽2…<TAB>끝시각1,끝시각2…(초, 마지막 쪽은 안 적음)"""
    L = []
    for l in open(os.path.join(ROOT, 'data', 'subs.tsv'), encoding='utf-8'):
        if l.startswith('#') or not l.strip(): continue
        f = l.rstrip('\n').split('\t'); pg = f[1].split('|'); t = [float(x) for x in f[2].split(',')] if len(f) > 2 and f[2] else []
        assert len(t) == len(pg) - 1, l
        assert all(len(p.split('/')) <= 2 for p in pg), l
        L.append((f[0], pg, t))
    return L


def section():
    ks = Ks(KS_ARCH_X86, KS_MODE_32); L = load()
    # 자료: +0 초기화 +4 주인 +8 지금 쪽 +C 이름 해시 +10 시작 시각 +14 항목 +18 지난 시각 · +20 W(0xB0) · +100 코드 · +400 글꼴 · 표 · 글
    CODE = 0x600; V = NEWVA; INIT, OWNER, CUR, HASH, T0, ENT, EL, W = V, V + 4, V + 8, V + 12, V + 16, V + 20, V + 24, V + 0x20; W2 = V + 0xE0
    import zipfile
    from mkfont import grow
    old = zipfile.ZipFile(os.path.join(ROOT, 'work', 'iso', 'fonts.zip')).read('ca/res/art/fonts/impact19Normal_KO.bmf')
    need = {c for _, pg, _ in L for p in pg for c in p if '\uac00' <= c <= '\ud7a3'}
    font = grow(old, ''.join(sorted(need))); font += b'\0' * (-len(font) % 16)
    TAB = V + CODE + len(font); ids = sorted((h32(n), k) for k, (n, _, _) in enumerate(L)); assert len({i[0] for i in ids}) == len(L), '해시 겹침'
    p0 = TAB + 8 * (len(L) + 1); pool = bytearray(); seen = {}; tab = bytearray()
    for h, k in ids:
        _, pg, t = L[k]; e = b''
        for p, x in zip(pg, t + [9999.0]):
            z = p.split('/'); q1 = z[0].encode('utf-16-le') + b'\0\0'; q2 = (z[1].encode('utf-16-le') + b'\0\0') if len(z) > 1 else b''
            q = q1 + q2; q += b'\0' * (-len(q) % 4); e += struct.pack('<fHH', x, len(q), len(q1) if q2 else 0) + q     # 끝 시각, 글 길이, 둘째 줄 자리(0 없음), 글
        if e not in seen: seen[e] = p0 + len(pool); pool += e
        tab += struct.pack('<II', h, seen[e])
    tab += b'\0' * 8
    asm = f"""
L_draw:
 pushal
 mov esi, ecx
 mov ebp, [esp+0x24]
 mov edi, [esi+0x54]
 test edi, edi
 jz L_end
 cmp [edi+0x9c8], esi
 jne L_end
 mov [{OWNER}], esi
 cmp dword ptr [{INIT}], 0
 jne L_ready
 mov ecx, {W}
 mov eax, {CTOR}
 call eax
 mov ecx, {W2}
 mov eax, {CTOR}
 call eax
 mov dword ptr [{INIT}], 1
L_ready:
 push edi
 mov edi, {W + 0x54}
 call L_copy
 mov edi, {W2 + 0x54}
 call L_copy
 pop edi
 mov eax, [edi+0x9a4]
 test eax, eax
 jz L_clear
 cmp dword ptr [eax+0x5c], 1
 jne L_clear
 lea esi, [eax+0x88]
 mov ebx, 5381
L_hash:
 movzx eax, byte ptr [esi]
 test eax, eax
 jz L_hashed
 inc esi
 lea ecx, [eax-0x41]
 cmp ecx, 26
 jae L_low
 or eax, 0x20
L_low:
 imul ebx, ebx, 33
 xor ebx, eax
 jmp L_hash
L_hashed:
 cmp ebx, [{HASH}]
 je L_same
 mov [{HASH}], ebx
 mov eax, [0x3219c0]
 mov [{T0}], eax
 mov edx, {TAB}
L_find:
 mov eax, [edx+4]
 test eax, eax
 jz L_found
 cmp ebx, [edx]
 je L_found
 add edx, 8
 jmp L_find
L_found:
 mov [{ENT}], eax
L_same:
 mov edx, [{ENT}]
 test edx, edx
 jz L_wipe
 movss xmm0, dword ptr [0x3219c0]
 subss xmm0, dword ptr [{T0}]
L_page:
 comiss xmm0, dword ptr [edx]
 jb L_this
 movzx eax, word ptr [edx+4]
 lea edx, [edx+eax+8]
 jmp L_page
L_this:
 cmp edx, [{CUR}]
 je L_show
 call L_empty
 mov [{CUR}], edx
 movzx ebx, word ptr [edx+6]
 mov dword ptr [{W + 0x5c}], {YOFF}
 test ebx, ebx
 jz L_one
 mov dword ptr [{W + 0x5c}], {YOFF - 10}
 mov dword ptr [{W2 + 0x5c}], {YOFF + 10}
 push edx
 lea eax, [edx+ebx+8]
 push eax
 mov ecx, {W2}
 mov eax, {SETTEXT}
 call eax
 pop edx
L_one:
 add edx, 8
 push edx
 mov ecx, {W}
 mov eax, {SETTEXT}
 call eax
L_show:
 push ebp
 mov ecx, {W}
 mov eax, {DRAW}
 call eax
 push ebp
 mov ecx, {W2}
 mov eax, {DRAW}
 call eax
 jmp L_end
L_copy:
 push esi
 mov eax, [edi+8]
 push eax
 lea esi, [esi+0x54]
 mov ecx, 9
 cld
 .byte 0xf3, 0xa5
 pop eax
 mov [edi-0x1c], eax
 mov dword ptr [edi-0xc], 0xffffffff
 mov dword ptr [edi+0x1c], 0x3e19999a
 mov dword ptr [edi+0x20], 0x49742400
 pop esi
 ret
L_empty:
 push edx
 mov ecx, {W}
 mov eax, {CLEAR}
 call eax
 mov ecx, {W2}
 mov eax, {CLEAR}
 call eax
 pop edx
 ret
L_clear:
 mov dword ptr [{HASH}], 0
L_wipe:
 cmp dword ptr [{CUR}], 0
 je L_end
 mov dword ptr [{CUR}], 0
 call L_empty
L_end:
 popal
 push {DRAW}
 ret
"""
    dt = f"""
 pushal
 cmp ecx, [{OWNER}]
 jne o2
 mov dword ptr [{OWNER}], 0
 mov dword ptr [{HASH}], 0
 cmp dword ptr [{CUR}], 0
 je o2
 mov dword ptr [{CUR}], 0
 mov ecx, {W}
 mov eax, {CLEAR}
 call eax
 mov ecx, {W2}
 mov eax, {CLEAR}
 call eax
o2:
 popal
 push {DTOR}
 ret
"""
    ft = f"""
 mov eax, [esp+4]
 cmp dword ptr [eax], 0x24e54
 jne o3
 cmp dword ptr [eax+4], {struct.unpack_from('<I', old, 4)[0]}
 jne o3
 cmp dword ptr [eax+8], {struct.unpack_from('<I', old, 8)[0]}
 jne o3
 mov dword ptr [esp+4], {V + CODE}
o3:
 push 0x24870000
 push {FONTOPEN + 5}
 ret
"""
    b = bytearray(CODE); a = 0x200; R = []
    for s in (asm, dt, ft):
        c = bytes(ks.asm(s, V + a)[0]); assert c == bytes(ks.asm(s, V + a)[0]) and a + len(c) <= CODE, '코드 자리 넘침'
        b[a:a + len(c)] = c; R.append(V + a); a += len(c) + 15 & ~15
    b += font + tab + pool; b += b'\0' * (-len(b) % 0x1000)
    print('무전', len(L), '새 글자', len(font), '글 묶음', len(pool), '구역', hex(len(b)), '새 한글', len(need))
    return bytes(b), R


def build(src):
    b = bytearray(src); hp = P(b, 0x120) - BASE; n = P(b, 0x11C)
    E = {}
    for k in range(n):
        o = hp + 0x38 * k; nm = P(b, o + 0x14) - BASE; E.setdefault(bytes(b[nm:b.index(0, nm)]).decode(), o)
    def sec(o, fl, va, vs, raw):
        ra = len(b) + (-len(b) % 0x1000); b.extend(b'\0' * (ra - len(b))); b.extend(raw)
        struct.pack_into('<5I', b, o, fl, va, vs, ra, len(raw))
        b[o + 0x24:o + 0x38] = hashlib.sha1(struct.pack('<I', len(raw)) + raw).digest()
    x, y = E['XON_RD'], E['.data1']
    xv, yv = P(b, x + 4), P(b, y + 4)
    img = bytearray(yv + P(b, y + 8) - xv)
    img[:P(b, x + 16)] = b[P(b, x + 12):P(b, x + 12) + P(b, x + 16)]
    img[yv - xv:yv - xv + P(b, y + 16)] = b[P(b, y + 12):P(b, y + 12) + P(b, y + 16)]
    assert xv + P(b, x + 8) <= yv
    sec(x, 7, xv, len(img), bytes(img))
    s, (dr, dt, fo) = section(); sec(y, 7, NEWVA, len(s), s)
    hs = P(b, 0x108); assert hs <= 0xF20 and not any(b[0xF1C:0x1000])
    b[0xF28:0xF2F] = b'.krsub\0'; struct.pack_into('<IIII', b, y + 0x14, BASE + 0xF28, 0, BASE + 0xF20, BASE + 0xF22)
    struct.pack_into('<I', b, 0x108, 0xF30); struct.pack_into('<I', b, 0x10C, NEWVA + len(s) - BASE)
    o = P(b, E['.text'] + 12) + FONTOPEN - P(b, E['.text'] + 4); assert b[o:o + 5] == b'\x68\0\0\x87\x24'
    b[o:o + 5] = b'\xe9' + struct.pack('<i', fo - FONTOPEN - 5)
    r = E['.rdata']; f = P(b, r + 12) - P(b, r + 4)
    for off, old, new in ((0, DTOR, dt), (0x24, DRAW, dr)):
        assert P(b, VT + off + f) == old; struct.pack_into('<I', b, VT + off + f, new)
    raw = bytes(b[P(b, r + 12):P(b, r + 12) + P(b, r + 16)]); b[r + 0x24:r + 0x38] = hashlib.sha1(struct.pack('<I', len(raw)) + raw).digest()
    return bytes(b)


if __name__ == '__main__':
    out = build(open(os.path.join(ROOT, 'work', 'iso', 'default.xbe'), 'rb').read())
    os.makedirs(os.path.join(ROOT, 'work', 'build'), exist_ok=True)
    open(os.path.join(ROOT, 'work', "build", os.environ.get("KR_OUT", "default.xbe")), "wb").write(out); print('실행 파일', hex(len(out)), hashlib.md5(out).hexdigest())
