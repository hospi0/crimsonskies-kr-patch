# -*- coding: utf-8 -*-
r"""무전 자막 번역 전수 검사(보고만). kiwi-venv 로: C:/claude/utils/kiwi-venv/Scripts/python tools/qa_ko.py [--test]
 남은 영문 · 금지 표기 · 화자별 말투 · 조사 받침(senken rv_josa.py 규칙) · 부호 뒤 띄어쓰기 누락(이 게임은 띄움)."""
import re, sys
sys.stdout.reconfigure(encoding='utf-8')
rows = []
for l in open('data/radio_kr.tsv', encoding='utf-8'):
    if l.startswith('#') or '\t' not in l: continue
    n, k = l.rstrip('\n').split('\t'); rows.append((n, k))
if '--test' in sys.argv:
    rows += [('T_BETTY', '보스, 저기 있어.'), ('T_BIGJOHN', '네이슨, 조심해요!'), ('T_SOLOHO', '잘했어요.'),
             ('T_X', '판도라를 돈를 줘'), ('T_Y', '티타늄 광산'), ('T_Z', 'Hello 네이슨'), ('T_W', '잡았다!좋아'), ('T_V', '칼으로 간다'), ('T_U', '네이슨를 찾아')]
spk = lambda n: re.sub(r'^Gen_|_!.*$', '', n).split('_')[-1].upper()
YO = {'BETTY', 'MARIA', 'DRHANCOCK', 'MATILDA', 'DEPUTY', 'CABBIE', 'RANCH'}          # 해요체
HAGE = {'BIGJOHN', 'SOLOHO', 'DOC', 'SHERIFF', 'REGINALD', 'KAHN'}                       # 하게체
BAN = ['티타늄', '보물', '킵 어웨이', '디카를로', '엘 무에르테', '팬도라', '자커리', '플래그', '레드 팀', '블루 팀', '썬', '해이븐', '무에르테스']
ALLOW_EN = {'TNT', 'AA', 'J', 'C'}
out = []
def add(n, why, k): out.append(f'{why}\t{n}\t{k}')
for n, k in rows:
    if k == '-': continue
    for w in re.findall(r'[A-Za-z]+', k):
        if w not in ALLOW_EN: add(n, '영문', k)
    for b in BAN:
        if b in k: add(n, '금지:' + b, k)
    if re.search(r'[.,!?…][가-힣A-Za-z0-9]', k): add(n, '부호뒤붙음', k)
    s = spk(n)
    sents = [x for x in re.split(r'(?<=[.!?…])\s+', k) if re.search(r'[가-힣]', x)]
    if s in YO:
        for x in sents:
            t = re.sub(r'[.!?…\s]+$', '', x)
            if re.search(r'(해|어|아|지|야|자|냐|니|군|네|다|라|까)$', t) and not re.search(r'(요|죠|세요)$', t) and len(t) > 6:
                add(n, '말투(해요체 아님?)', k); break
    if s in HAGE:
        if re.search(r'(요|죠)[.!?]', k + '.'): add(n, '말투(하게체인데 요)', k)
def jong(ch): return (ord(ch) - 0xAC00) % 28 if '가' <= ch <= '힣' else None
Z = {'은': 1, '는': 0, '을': 1, '를': 0, '과': 1, '와': 0, '이랑': 1, '랑': 0, '이나': 1, '이란': 1, '이라고': 1, '이라는': 1}
RO = {'으로': 1, '로': 0}
from kiwipiepy import Kiwi
kw = Kiwi()
NOUN = {'NNG', 'NNP', 'NNB', 'NP', 'NR'}
NAMES = set('네이슨 베티 마리아 빅존 존 판도라 솔로호 칸 디까를로 핸콕 박사 로이 칼 에디 티보독 월리 프랭크 마틸다 레지널드 재커리 레드 무에르트 스컬 나바호 케이준 본에센 에센 재키 보스 자이로 미니자이로 디베스테이터 비행선 시카고 아릭소 씨헤이븐'.split())
for n, k in rows:
    if k == '-': continue
    for x in kw.tokenize(k):
        if x.tag not in ('JKS', 'JKO', 'JX', 'JKB', 'JC'): continue
        pass
    for m in re.finditer(r'[가-힣]+', k):
        w = m.group(0)
        for j in sorted(list(Z) + list(RO), key=len, reverse=True):
            st = w[:-len(j)]
            if not st or not w.endswith(j): continue
            b = jong(st[-1])
            if j in RO: bad = (b in (0, 8)) if RO[j] else (b not in (0, 8))
            else: bad = bool(b) != bool(Z[j])
            if not bad: break
            T = kw.tokenize(st)
            if st in NAMES or any(st.endswith(x) for x in NAMES if len(x)>1) or T and T[-1].tag in NOUN and all(t.tag in NOUN for t in T): add(n, f'조사({j})', k)
            break
print('\n'.join(out)); print(len(out), '건', file=sys.stderr)
