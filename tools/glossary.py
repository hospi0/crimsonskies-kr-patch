# 공식 영어·한글 글 짝 찾기: python tools/glossary.py 낱말 [낱말…]
import zipfile, re, sys
z = zipfile.ZipFile('work/iso/data.zip')
def load(n):
    out = {}
    for line in z.read(n).decode('utf-16').splitlines():
        m = re.match(r'\s*(\S.*?)\s*=\s*"(.*)"\s*$', line)
        if m: out[m.group(1)] = m.group(2)
    return out
EN, KO = load('ca/res/config/unicode.dat'), load('ca/res/config/unicode_KO.dat')
if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    for w in sys.argv[1:]:
        hits = sorted(((len(e), k) for k, e in EN.items() if re.search(r'\b' + w + r'\b', e, re.I) and k in KO))[:6]
        print('##', w, len([1 for k, e in EN.items() if re.search(r'\b' + w + r'\b', e, re.I)]))
        for _, k in hits: print('  ', EN[k][:90], '=>', KO[k][:90])
