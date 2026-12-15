# 아직 번역 안 된 줄의 고유 영어 문장 목록: python tools/remaining_en.py [시작]
import csv, sys, re, collections
sys.stdout.reconfigure(encoding='utf-8')
done = {l.split('\t')[0] for l in open('data/radio_kr.tsv', encoding='utf-8') if l.strip() and not l.startswith('#')}
rows = [r for r in csv.DictReader(open('work/en_master.tsv', encoding='utf-8'), delimiter='\t') if r['name'][:-4] not in done]
norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
groups = collections.OrderedDict()
for r in rows:
    groups.setdefault(norm(r['b']), []).append(r)
print(len(rows), 'rows,', len(groups), 'unique')
st = int(sys.argv[1]) if len(sys.argv) > 1 else 0
for i, (k, g) in enumerate(list(groups.items())[st:st + int(sys.argv[2]) if len(sys.argv) > 2 else None], st):
    r = g[0]
    who = sorted({re.sub(r'_!.*|_\d+.*', '', x['name']).replace('Gen_', '') for x in g})
    alt = f" ‖a: {r['a']}" if r['sus'] == '1' and norm(r['a']) != k else ''
    print(f"{i}|{','.join(who)[:40]}|{r['b']}{alt}")
