# 번역용 덤프: python tools/dump_en.py 시작줄 개수  (en_master.tsv 기준, 이미 번역한 이름은 건너뜀 옵션 없음)
import csv, sys, re
sys.stdout.reconfigure(encoding='utf-8')
rows = list(csv.DictReader(open('work/en_master.tsv', encoding='utf-8'), delimiter='\t'))
s, n = int(sys.argv[1]), int(sys.argv[2])
norm = lambda t: re.sub(r'[^a-z0-9]', '', t.lower())
scene = None
for i, r in enumerate(rows[s:s + n], s):
    if r['scene'] != scene:
        scene = r['scene']; print('#', scene)
    out = f"{i}|{r['name'][:-4]}|{float(r['dur']):.1f}|{r['b']}"
    if r['sus'] == '1' and norm(r['a']) != norm(r['b']): out += f" ‖a: {r['a']}"
    sc = r['script'].replace('BUGBUG:', '').strip()
    if r['sus'] == '1' and sc: out += f" ‖s: {sc[:100]}"
    print(out)
