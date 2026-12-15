# -*- coding: utf-8 -*-
"""XFONT 비트맵 글꼴(.bmf) 읽기: 머리 16B(NT,2,글자수,구간수,기본글자,0, 높이…) + 위치표 + 구간(6B) + 비트표(4B) + 글자"""
import struct
class Bmf:
    def __init__(s, b):
        s.b = b; s.H = struct.unpack_from('<4H8B', b, 0); s.ng, s.nr = s.H[2:4]
        s.T = struct.unpack_from('<%dI' % s.ng, b, 16); o = 16 + 4 * s.ng
        s.R = [struct.unpack_from('<3H', b, o + 6 * k) for k in range(s.nr)]; o += 6 * s.nr; s.o = o
        s.G = {}
        for f, n, i in s.R:
            for k in range(n):
                g0, m = struct.unpack_from('<2H', b, o + 4 * (i + k)); j = 0
                for c in range(16):
                    if m >> c & 1: s.G[(f + k) * 16 + c] = b[s.T[g0 + j]:s.T[g0 + j + 1]]; j += 1


def dec(g, A, N):
    """글자 → (높이,폭,전진,x,y, 화소 0~2^A (2^A = 꽉 참))"""
    h, w, adv, x, y = struct.unpack_from('<3B2b', g, 0); v = int.from_bytes(g[5:], 'little'); p = 0; out = []; on = False; F = 1 << A
    def rd(n):
        nonlocal p; r = v >> p & (1 << n) - 1; p += n; return r
    while len(out) < h * w:
        run = 0
        while 1:
            r = rd(N); run += r
            if r != (1 << N) - 1: break
        if run == 0:
            a = rd(A)
            if a: out.append(a); continue
        out += [F if on else 0] * run; on = not on
    return h, w, adv, x, y, out


def enc(h, w, adv, x, y, px, A, N):
    v = p = 0; on = False; F = 1 << A; i = 0; M = (1 << N) - 1
    def wr(q, n):
        nonlocal v, p; v |= q << p; p += n
    while i < len(px):
        if 0 < px[i] < F: wr(0, N); wr(px[i], A); i += 1; continue
        c = px[i] == F; j = i
        if c != on: wr(0, N); wr(0, A); on = not on; continue
        while j < len(px) and px[j] == px[i]: j += 1
        n = j - i
        while n >= M: wr(M, N); n -= M
        wr(n, N); on = not on; i = j
    return struct.pack('<3B2b', h, w, adv, x, y) + v.to_bytes((p + 7) // 8, 'little')
