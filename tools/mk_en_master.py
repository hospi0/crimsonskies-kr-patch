# 영어 기준표: 음성 이름 · 스크립트 순서(파일, 번호) · 스크립트 자막 · 받아쓰기 a/b · 의심 표시
import json, re, zipfile, csv, sys
d = json.load(open('work/asr.json', encoding='utf-8'))
z = zipfile.ZipFile('work/iso/data.zip')
order, sub = {}, {}
pat = re.compile(rb'Play dialogue ([^\x00]+?\.wav) with subtitle ([^\x00]*?)\.\x00')
for nm in sorted(z.namelist()):
    if not nm.endswith('.sdb'): continue
    for i, m in enumerate(pat.finditer(z.read(nm))):
        w = m.group(1).decode('latin1').lower()
        order.setdefault(w, (nm.split('/')[-1][:-4], i))
        sub.setdefault(w, m.group(2).decode('latin1'))
def txt(segs): return ' '.join(s[2].strip() for s in segs).strip()
rows = []
for k, v in d.items():
    a, b = txt(v['a']), txt(v['b'])
    lp = min([s[3] for s in v['b']] or [0])
    norm = lambda s: re.sub(r'[^a-z0-9 ]', '', s.lower())
    sus = norm(a) != norm(b) or lp < -0.6
    o = order.get(k.lower(), ('~' + re.sub(r'_\d.*', '', k), 9999))
    rows.append((o[0], o[1], k, v['dur'], int(sus), b, a, sub.get(k.lower(), '')))
rows.sort(key=lambda r: (r[0], r[1], r[2]))
with open('work/en_master.tsv', 'w', encoding='utf-8', newline='') as f:
    w = csv.writer(f, delimiter='\t', lineterminator='\n')
    w.writerow(['scene', 'seq', 'name', 'dur', 'sus', 'b', 'a', 'script'])
    w.writerows(rows)
print(len(rows), 'rows,', sum(r[4] for r in rows), 'suspect,', sum(1 for r in rows if r[1] != 9999), 'in scripts')
