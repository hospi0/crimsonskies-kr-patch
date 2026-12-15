# -*- coding: utf-8 -*-
"""impact19Normal_KO.bmf 에 없는 한글 음절 더하기(원본 글자는 바이트 그대로). grow(b, chars) → 새 bmf"""
import sys, os, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bmf import *
import numpy as np
from PIL import Image, ImageFont, ImageDraw
TTF = 'C:/Windows/Fonts/HanSantteutDotum-Bold.ttf'; SIZE = 18; SS = 1


def glyph(c, A, N, size=SIZE):
    F = ImageFont.truetype(TTF, size); im = Image.new('L', (40, 40)); ImageDraw.Draw(im).text((8, 26), c, 255, F, anchor='ls')
    a = np.round(np.array(im) / 255 * (1 << A)).astype(int); ys, xs = np.nonzero(a); t, b, l, r = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
    w = r - l; x = max(0, round((17 - w) / 2)) if w < 17 else 0
    return enc(b - t, w, 17, x, 26 - t, a[t:b, l:r].ravel().tolist(), A, N)


def grow(b, chars):
    f = Bmf(b); A, N = f.H[8], f.H[9]; G = dict(f.G)
    for c in chars:
        if ord(c) not in G: G[ord(c)] = glyph(c, A, N)
    K = sorted(G); rows = sorted({k >> 4 for k in K}); R = []
    for q in rows:
        if R and R[-1][0] + R[-1][1] == q: R[-1][1] += 1
        else: R.append([q, 1, 0])
    n = 0
    for r in R: r[2] = n; n += r[1]
    B = b''; i = 0
    for q in rows:
        m = [k for k in K if k >> 4 == q]; B += struct.pack('<2H', i, sum(1 << (k & 15) for k in m)); i += len(m)
    ng = len(K) + 1; o = 16 + 4 * ng + 6 * len(R) + len(B); T = []; P = b''
    for k in K: T.append(o + len(P)); P += G[k]
    T.append(o + len(P))
    H = bytearray(b[:16]); struct.pack_into('<2H', H, 4, ng, len(R))
    out = bytes(H) + struct.pack('<%dI' % ng, *T) + b''.join(struct.pack('<3H', *r) for r in R) + B + P
    assert Bmf(out).G == G; return out
