# data/gen_text_kr.tsv 의 «영어 문장 → 한글» 을 아직 번역 안 된 음성에 적용해 radio_kr.tsv 끝에 붙인다.
# 한 이름 단위 덮기: data/gen_name_override.tsv (이름<TAB>한글)
import csv, re, sys
sys.stdout.reconfigure(encoding='utf-8')
norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
tx = {}
for l in open('data/gen_text_kr.tsv', encoding='utf-8'):
    if l.startswith('#') or '\t' not in l: continue
    e, k = l.rstrip('\n').split('\t'); tx[norm(e)] = k
ov = {}
for l in open('data/gen_name_override.tsv', encoding='utf-8'):
    if l.startswith('#') or '\t' not in l: continue
    n, k = l.rstrip('\n').split('\t'); ov[n] = k
done = {l.split('\t')[0] for l in open('data/radio_kr.tsv', encoding='utf-8') if l.strip() and not l.startswith('#')}
add = []
for r in csv.DictReader(open('work/en_master.tsv', encoding='utf-8'), delimiter='\t'):
    n = r['name'][:-4]
    if n in done: continue
    if n in ov: add.append((n, ov[n]))
    elif n.startswith(('Gen', 'GenericMP', 'KeepAway')) and norm(r['b']) in tx: add.append((n, tx[norm(r['b'])]))
with open('data/radio_kr.tsv', 'a', encoding='utf-8') as f:
    for n, k in add: f.write(f'{n}\t{k}\n')
print('added', len(add))
