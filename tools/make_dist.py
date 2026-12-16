# -*- coding: utf-8 -*-
r"""배포 묶음 — dist/CrimsonSkies_Xbox_KR_<버전>/ : xdelta + xdelta.exe + readme.txt(CP949) + 한글패치_적용.bat(CP949)
  python tools/make_dist.py  → work/build/<xiso> 를 원본에서 만드는 xdelta, 되짚어 적용해 md5 대조, F: 설치본과도 대조.
(심슨 PS2 tools/make_dist.py 옮김 — readme 머리 = 하스피 양식, 패치md5 = 결과 ISO md5)"""
import hashlib, os, shutil, subprocess, sys, zipfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
VER = 'v0.9'
NAME = 'Crimson Skies - High Road to Revenge (Asia) (En,Fr,De,Zh,Ko).xiso'
SRC = os.path.join(r'C:\claude\roms\xbox', NAME)   # 첫 원본 D5FB7093…(12-16 C: 에서 지워짐 → 없으면 공개한 xdelta 재사용)
SRC_MD5 = 'D5FB7093B730D2A010E6D41712AB230F'
OLD_PATCH_MD5 = 'AC933EBAF7B39E84BCA309EE383D2DB8'      # 12-16 v0.9 첫 공개 xdelta(D5FB7093 용, 그때 되짚기 검산 통과)
NAME2 = NAME + '.iso'                                    # ★둘째 원본: 같은 게임 다른 덤프 12A28B35…(이름 끝 .xiso.iso) — 12-16 하스피 «이 md5로도»
SRC2 = os.path.join(r'D:\hospi\My Documents\한글패치\xbox\xbox', NAME2)
OUT = os.path.join(ROOT, 'work', 'build', NAME)
INST = os.path.join(r'F:\hospi\roms\xbox roms', NAME)
PKG = 'CrimsonSkies_Xbox_KR_' + VER
XDELTA = r'C:\claude\utils\xdelta.exe'


def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 24), b''): h.update(b)
    return h.hexdigest().upper()


README = """1개의 트랙으로 이루어진 {name} 의 트랙 1번에 패치하시면 됩니다.

원본md5 : {src}
패치md5 : {dst}

원본md5 : {src2}
패치md5 : {dst}

입니다


크림슨 스카이: 하이 로드 투 리벤지 (Xbox 아시아판, 공식 한국어 포함) 무전 자막 패치 {ver}
============================================================

아시아판은 메뉴·안내문이 공식 한글로 되어 있지만, 비행 중 무전과 일부 컷신 음성(영어)에는 자막이 없습니다.
이 패치는 그 음성 대사에 한글 자막을 붙입니다.


[ 적용 방법 ]

  1) 원본 xiso 와 같은 폴더에 이 묶음을 통째로 풉니다.
  2) 한글패치_적용.bat 을 실행합니다. 원본 md5 를 먼저 확인하고, 끝난 뒤 결과 md5 까지 검사합니다.
     원본은 .bak 으로 남겨 둡니다.

  원본md5 가 위 둘 중 하나면 됩니다(둘째는 같은 게임의 다른 덤프로, 파일 이름이 {name2} 인 경우가 많습니다).
  한글패치_적용.bat 은 두 이름을 모두 찾고, 원본md5 에 맞는 xdelta 를 골라 적용합니다.
  결과 파일 이름은 원본 파일 이름 그대로입니다.

  직접 적용(원본md5 에 맞는 xdelta 를 고르세요):
    xdelta.exe -d -B 2147483648 -s "원본 xiso" "{p1}" "결과 xiso"   ← 원본md5 {o8}
    xdelta.exe -d -B 2147483648 -s "원본 xiso" "{p2}" "결과 xiso"   ← 원본md5 {o28}
  (Delta Patcher 같은 xdelta3 GUI 도구로 적용해도 됩니다. 원본이 다르면 xdelta 가 적용을 거부합니다.)


[ 바뀌는 것 ]

  - 음성 대사 한글 자막 약 2,200줄: 미션 무전, 동료·적 전투 무전, 오프닝·브리핑·지도 이동 내레이션, 멀티플레이 안내 음성
  - 자막은 화면 아래 검은 띠 자리에 흰 글자로 1~2줄씩, 음성 길이에 맞춰 쪽을 넘깁니다.
  - 자막용 한글 글자 225자를 게임 글꼴에 더했습니다(실행 파일 안에만 넣음, 디스크의 글꼴 파일은 그대로).
  - 고유명사는 공식 한글판 표기(디까를로·엘 무에르트·티보독·다이 스피네 등)를 따랐습니다.


[ 알려진 점 ]

  - 시험 단계 패치입니다. 전체 플레이 검증을 마치지 않았습니다. 잘못된 곳을 알려 주시면 고치겠습니다.
  - 바뀌는 파일은 실행 파일(default.xbe) 하나뿐입니다. 음성은 원본 영어 그대로입니다.
  - 비명·외마디 같은 짧은 소리에는 자막을 달지 않았습니다.
  - 원래 공식 자막이 있는 컷신에서 자막이 겹쳐 보이면 알려 주세요.
  - 예전 세이브스테이트(xemu 스냅샷)는 옛 실행 파일이 그대로 돌아가므로 자막이 안 나옵니다. 게임을 새로 켜서 확인하세요.
"""

BAT = r"""@echo off
chcp 949 >nul
setlocal
set DSTMD5={dst}
set DONE=0
call :TRY "{name}"
call :TRY "{name2}"
if "%DONE%"=="0" echo  [!] 원본 xiso 파일이 이 폴더에 없습니다. readme 를 참고하세요.
pause
endlocal
goto :EOF

:TRY
if "%DONE%"=="1" goto :EOF
if not exist "%~dp0%~1" goto :EOF
set DONE=1
set "F=%~dp0%~1"
echo  [1/3] 원본 검사 중... %~1
set HASH=
for /f "skip=1 tokens=* delims=" %%H in ('certutil -hashfile "%F%" MD5') do ( if not defined HASH set HASH=%%H )
set HASH=%HASH: =%
set PATCH=
if /I "%HASH%"=="{src}" set PATCH={p1}
if /I "%HASH%"=="{src2}" set PATCH={p2}
if /I "%HASH%"=="%DSTMD5%" ( echo  [!] 이미 이 버전의 한글 패치가 적용된 파일입니다. & goto :EOF )
if not defined PATCH ( echo  [!] 원본 MD5 가 다릅니다. 현재 %HASH% - readme 의 원본md5 확인 & goto :EOF )
echo  [2/3] 패치 적용 중... %PATCH%
"%~dp0xdelta.exe" -d -f -B 2147483648 -s "%F%" "%~dp0%PATCH%" "%F%.kr"
if errorlevel 1 ( echo  [!] 패치에 실패했습니다. & if exist "%F%.kr" del "%F%.kr" & goto :EOF )
echo  [3/3] 결과 검사 중...
set HASH2=
for /f "skip=1 tokens=* delims=" %%H in ('certutil -hashfile "%F%.kr" MD5') do ( if not defined HASH2 set HASH2=%%H )
set HASH2=%HASH2: =%
if /I not "%HASH2%"=="%DSTMD5%" ( echo  [!] 결과 MD5 가 다릅니다. & del "%F%.kr" & goto :EOF )
move /y "%F%" "%F%.bak" >nul
move /y "%F%.kr" "%F%" >nul
echo  [OK] 한글 패치 완료. 원본은 "%~1.bak" 으로 남겨 두었습니다.
goto :EOF
"""


def cp949(path, text):
    open(path, 'wb').write(text.replace('\r\n', '\n').replace('\n', '\r\n').encode('cp949'))


def main():
    sys.stdout.reconfigure(encoding='utf-8')
    dst = md5(OUT)
    assert md5(INST) == dst, 'F: 설치본과 빌드본이 다름'
    d = os.path.join(ROOT, 'dist', PKG); keep = os.path.join(ROOT, 'dist', '_keep')
    if os.path.isdir(d):
        shutil.rmtree(keep, ignore_errors=True); shutil.copytree(d, keep); shutil.rmtree(d)
    os.makedirs(d)
    pats = []
    for S_, want_src in ((SRC, SRC_MD5), (SRC2, None)):
        if os.path.exists(S_):
            o = md5(S_); assert want_src in (None, o), ('원본 md5 다름', S_, o)
        else:
            o = want_src; assert o, ('원본 없음', S_)
        patch = '%s_%s.xdelta' % (PKG, o[:8]); pp = os.path.join(d, patch)
        if os.path.exists(S_):
            subprocess.run([XDELTA, '-e', '-9', '-B', '2147483648', '-f', '-s', S_, OUT, pp], check=True)
            chk = os.path.join(ROOT, 'work', 'dist_check.iso')
            subprocess.run([XDELTA, '-d', '-f', '-B', '2147483648', '-s', S_, pp, chk], check=True)
            got = md5(chk); os.remove(chk)
            assert got == dst, ('xdelta 되짚기 결과가 빌드본과 다름', S_, got)
            how = '되짚기 일치'
        else:                                                    # 원본이 지워짐 → 첫 공개 xdelta 를 그대로(md5 대조)
            old = [os.path.join(keep, f) for f in (PKG + '.xdelta', patch) if os.path.exists(os.path.join(keep, f))]
            assert old and md5(old[0]) == OLD_PATCH_MD5, '첫 공개 xdelta 를 dist/_keep 에서 못 찾음'
            shutil.copy2(old[0], pp); how = '원본 없음 → 공개판 xdelta 재사용(%s)' % OLD_PATCH_MD5[:8]
        print('원본md5 %s → 패치md5 %s · %s %d B · %s' % (o, dst, patch, os.path.getsize(pp), how), flush=True)
        pats.append((o, patch, pp))
    (src, p1, pp1), (src2, p2, pp2) = pats
    shutil.copy2(XDELTA, os.path.join(d, 'xdelta.exe'))
    v = dict(ver=VER, name=NAME, name2=NAME2, src=src, src2=src2, dst=dst, p1=p1, p2=p2, o8=src[:8], o28=src2[:8])
    readme = README.format(**v)
    assert ('패치md5 : ' + dst) in readme and md5(pp1) not in readme and md5(pp2) not in readme
    cp949(os.path.join(d, 'readme.txt'), readme)
    cp949(os.path.join(d, '한글패치_적용.bat'), BAT.format(**v))
    z = os.path.join(ROOT, 'dist', PKG + '.zip')
    with zipfile.ZipFile(z, 'w', zipfile.ZIP_DEFLATED) as zf:
        for fn in sorted(os.listdir(d)): zf.write(os.path.join(d, fn), PKG + '/' + fn)
    for fn in sorted(os.listdir(d)): print('  %-60s %12d' % (fn, os.path.getsize(os.path.join(d, fn))))
    print('  zip %s %d B · md5 %s' % (os.path.basename(z), os.path.getsize(z), md5(z)))


if __name__ == '__main__':
    main()
