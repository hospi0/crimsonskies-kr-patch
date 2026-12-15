# -*- coding: utf-8 -*-
r"""무전 자막 조판: data/radio_kr.tsv + work/asr.json → data/subs.tsv
  python tools/layout.py [--no-cine]   (--no-cine = data/radio_cine.txt 의 컷신 겹침 줄 빼기)
  · 줄 폭 ≤ 476px (impact19Normal_KO 전진폭, 새로 넣는 한글 17px) · 한 쪽 최대 2줄, 두 줄 폭 균형
  · 문장 단위로 쪽에 담고, 2줄에 안 들어가는 문장은 낱말 단위로 고르게(꼬리 낱말 혼자 쪽 금지)
  · « / » = 강제 쪽 나눔 · 쪽 끝 시각 = 받아쓰기 말소리 구간(b)을 글자 수 비례로
  · 이 게임은 문장부호 뒤를 띄운다(하스피 12-15 결정) — 공백 안 지움"""
import sys, os, re, json, zipfile, struct, math
sys.stdout.reconfigure(encoding='utf-8')
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(R, 'tools'))
from bmf import Bmf
MAXW = 476
F = Bmf(zipfile.ZipFile(os.path.join(R, 'work', 'iso', 'fonts.zip')).read('ca/res/art/fonts/impact19Normal_KO.bmf'))
ADV = {c: struct.unpack_from('<3B2b', g, 0)[2] for c, g in F.G.items()}
SUB = {'…': '...', '«': "'", '»': "'", '“': '"', '”': '"', '‘': "'", '’': "'"}
def fix(s):
    for a, b in SUB.items(): s = s.replace(a, b)
    return s
def W(s):
    w = 0
    for c in s.replace('\u00a0', ' '):
        o = ord(c)
        if o in ADV: w += ADV[o]
        elif 0xAC00 <= o <= 0xD7A3: w += 17
        else: raise ValueError(f'글꼴에 없는 글자 {c!r} in {s}')
    return w
NB = '\u00a0'   # 끊지 않는 공백(고유명사 안)
KEEP = ['레드 스컬', '빅 존', '다이 스피네', '도스 무에르토', '엘 무에르트', '포춘 헌터스', '네이슨 재커리', '본 에센', '조나단 칸', '레드 앤드류',
        '헐리우드 나이츠', '헐리우드 네이션', '슈타르커 슈투름', '핸콕 박사', '파젠바인더 박사', '에디 달링', '월리 베거도넛', '데이비드 던바', '칼 워커',
        '태양 원반', '잃어버린 도시', '닉 메시나', '스태그 목장', '스콥 협곡', '하늘의 눈', '아이 인 더 스카이', '왕립 박물관', '왕립 공군', '새뮤얼 칸 앤드 선즈',
        '그레이엄 그릭스비 핸콕', '시어도어 데이비스', '시카고 은행 타워', '컬럼비아 빌딩', '컬럼비아 타워', '존슨 타워', '데드 숄 제도', '밴디트 러시 챌린지',
        '휴즈 항공', '스플릿 에스', '스냅 턴', '배럴 롤', '스냅 롤', '하이스피드 요요', '백 스톨 루프', '파워 클라임', '킵 어웨이', '팀 유물 보유전', '팀 공중전', '와일드 치킨']
def protect(s):
    for k in sorted(KEEP, key=len, reverse=True): s = s.replace(k, k.replace(' ', NB))
    return s
def soft(w): return bool(re.search(r'[,.!?…]$|(고|며|면|서|데|지만|니까|는데|려고|도록)$', w))
def two(words):
    """낱말 목록 → 1~2줄(폭 균형·쉼표 뒤 선호), 안 되면 None"""
    s = ' '.join(words)
    if W(s) <= MAXW: return [s]
    best = None
    for i in range(1, len(words)):
        a, b = ' '.join(words[:i]), ' '.join(words[i:])
        if W(a) > MAXW or W(b) > MAXW: continue
        m = max(W(a), W(b)) - (60 if re.search(r'[,.!?]$', words[i - 1]) else 25 if soft(words[i - 1]) else 0)
        if best is None or m < best[0]: best = (m, [a, b])
    return best and best[1]
def chunks(words):
    """2줄에 안 들어가는 문장 → 쪽 수 최소, 쪽마다 폭 비슷하게"""
    tot = W(' '.join(words)); n = len(words)
    for k in range(2, 50):
        tgt = tot / k; INF = float('inf')
        # D[j][i] = 앞 i 낱말을 j 쪽으로 나눈 최소 비용
        D = [[INF] * (n + 1) for _ in range(k + 1)]; B = [[0] * (n + 1) for _ in range(k + 1)]; D[0][0] = 0
        for j in range(1, k + 1):
            for i in range(1, n + 1):
                for h in range(j - 1, i):
                    if D[j - 1][h] == INF: continue
                    c = words[h:i]
                    if not two(c): continue
                    cost = D[j - 1][h] + (W(' '.join(c)) - tgt) ** 2 / 100 + (0 if i == n or re.search(r'[,.!?]$', words[i - 1]) else 150 if soft(words[i - 1]) else 600)
                    if cost < D[j][i]: D[j][i] = cost; B[j][i] = h
        if D[k][n] < INF:
            out = []; i = n
            for j in range(k, 0, -1): h = B[j][i]; out.append(words[h:i]); i = h
            return out[::-1]
    raise ValueError(' '.join(words))
def pages(text):
    P = []
    for blk in text.split(' / '):
        if blk.strip() == '(빈 쪽)': P.append([' ']); P.append(None); continue
        sents = re.findall(r'.+?(?:[.!?…]+[\'"]?(?=\s)|$)', blk.strip())
        sents = [s.strip() for s in sents if s.strip()]
        cur = []
        for s in sents:
            wd = s.split(' ')
            if cur and two(cur + wd): cur += wd; continue
            if cur: P.append(cur); cur = []
            if two(wd): cur = wd
            else:
                cs = chunks(wd); P += cs[:-1]; cur = cs[-1]
        if cur: P.append(cur)
        P.append(None)       # 강제 나눔 표시
    P = [p for p in P[:-1]]
    return [p for p in P if p is not None], P
def main():
    asr = json.load(open(os.path.join(R, 'work', 'asr.json'), encoding='utf-8'))
    cine = set()
    if '--no-cine' in sys.argv:
        cine = {l.strip() for l in open(os.path.join(R, 'data', 'radio_cine.txt'), encoding='utf-8') if l.strip() and not l.startswith('#')}
    MT = {}
    for l in open(os.path.join(R, 'data', 'radio_times.tsv'), encoding='utf-8'):
        if l.startswith('#') or '\t' not in l: continue
        a, b = l.rstrip('\n').split('\t'); MT[a] = [float(x) for x in b.split(',')]
    out = ['# 이름\t쪽1 첫 줄/둘째 줄|쪽2…\t끝시각1,끝시각2…(초, 마지막 쪽은 안 적음) — tools/layout.py 가 만듦, 손으로 고치지 말 것']
    st = {'lines': 0, 'pages': 0, 'multi': 0, 'skip': 0, 'orphan': []}
    for l in open(os.path.join(R, 'data', 'radio_kr.tsv'), encoding='utf-8'):
        if l.startswith('#') or '\t' not in l: continue
        n, k = l.rstrip('\n').split('\t')
        if k == '-' or n in cine: st['skip'] += 1; continue
        k = protect(fix(k)); pg, _ = pages(k)
        lines = [two(p) for p in pg]
        txt = [' '.join(p) for p in pg]
        # 시각: 말소리 구간
        a = asr.get(n + '.wav') or asr.get(n)
        seg = a['b'] or a['a']; t0, t1 = (seg[0][0], seg[-1][1]) if seg else (0, a['dur'])
        tot = sum(len(t.replace(' ', '')) for t in txt); acc = 0; ts = []
        for t in txt[:-1]:
            acc += len(t.replace(' ', '')); ts.append(round(t0 + (t1 - t0) * acc / tot, 2))
        if n in MT:
            assert len(MT[n]) == len(pg) - 1, (n, len(pg), txt); ts = MT.pop(n)
        for i in range(1, len(pg)):
            if len(pg[i]) == 1 and W(txt[i]) < 120 and len(pg) > 1 and not re.search(r'[.!?]$', txt[i - 1]): st['orphan'].append((n, txt))
        out.append(n + '.wav\t' + '|'.join('/'.join(x) for x in lines).replace(NB, ' ') + '\t' + ','.join(f'{x:g}' for x in ts))
        st['lines'] += 1; st['pages'] += len(pg); st['multi'] += len(pg) > 1
    assert not MT, ('쓰이지 않은 수동 시각', MT)
    open(os.path.join(R, 'data', 'subs.tsv'), 'w', encoding='utf-8', newline='\n').write('\n'.join(out) + '\n')
    print(f"자막 {st['lines']}줄 · 쪽 {st['pages']} · 여러 쪽 {st['multi']} · 뺀 줄 {st['skip']} · 꼬리 낱말 쪽 {len(st['orphan'])}")
    for o in st['orphan'][:20]: print('  꼬리:', o)
if __name__ == '__main__': main()
