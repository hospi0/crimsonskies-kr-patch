# 크림슨 스카이: 하이 로드 투 리벤지 (Xbox 아시아판) 무전 자막 한글 패치

아시아판(En,Fr,De,Zh,Ko)은 메뉴·안내문이 공식 한글이지만 비행 중 무전·일부 컷신 음성에는 자막이 없다.
실행 파일(default.xbe)에 훅을 넣어, 재생 중인 음성 이름으로 한글 자막을 찾아 화면 아래에 그린다.

- 훅: 목표 안내문 위젯의 그리기·소멸 함수표 두 칸을 새 구역(.krsub)으로 돌림 → 대사 관리자(+0x88 음성 이름) 해시로 표 조회 → 위젯 두 개로 1~2줄 표시, 쪽 넘김은 음성 시작부터 흐른 시간 기준
- 글꼴: impact19Normal_KO 에 없는 한글 음절을 새 구역 안 글꼴로 더해 바꿔 끼움(디스크 fonts.zip 은 그대로 — HDD 캐시 때문)
- 번역: `data/radio_kr.tsv` (음성 2,264개) → 조판 `tools/layout.py` → `data/subs.tsv`
- 빌드: `python tools/layout.py && python tools/build_xbe.py && python tools/build_iso.py <원본 xiso> <출력>`
- 배포: `python tools/make_dist.py`
- 조사·인계 기록: `docs/00_초기조사.md`

원본 롬·음성·빌드 결과물은 저장소에 없다.
