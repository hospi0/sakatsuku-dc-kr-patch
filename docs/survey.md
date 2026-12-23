# 사카츠쿠 특대호 J리그 프로 사커 클럽을 만들자! (드림캐스트 JP Rev A) — 초기 조사 (2026-12-23)

- 원본 = D:\hospi\My Documents\한글패치\DC\dc\… (F: 설치본과 md5 같음). 트랙 3 md5 67a996b49ce2320642341c35db5643bc(LBA 45000), 트랙 5 md5 26f88fa1a9d895136132132c227a62a3(LBA 58790, 앞 75섹터 pregap). 파일 1,211개, 거의 전부 트랙 5.
- 받은 스테이트·스샷 35개 = work/st/ 사본. flycast RZIP(머리 20B + 덩어리), 풀면 37,748,760B.

## 도구
- `tools/gd.py` 디스크 읽기 · `survey.py` 글 양 · `font.py` 글꼴 풀기 · `zar.py` 묶음 풀기 · `tbd.py` 메뉴 그림 풀기 · `bz.py·pack.py` = 새턴판(jclub2) 것 그대로 통함.

## 글꼴
- `FONT.BIN`(=ATFIRST/FONT.BIN 같음): 3,648칸 24×24 4bpp(위 4비트가 왼쪽 점), 칸마다 bz 압축. 머리 <개수, 위치표 0x10, 자료 0x3910, 크기>. JIS 순. 한글 넣기 = 칸 다시 압축 + 위치표.
- 네트워크 부분(2_DP.BIN, DPFONT) = 드림패스포트 브라우저, 게임 본문과 별개.

## 글
- FLOW_PRG/*.BIN·ATFIRST/*.BIN·1ST_READ 안에 압축 없는 SJIS, NUL 끝. 고유 18,408문장 645,832자(찌꺼기 섞임, 가나만 1,304). 큰 것 = MEETING·NEWS·TRAINING·HELP·DRAFT·SCDRF.
- 토큰: `\n`, `@R/…@`(색), `#sname#` 등 매크로, %s %d %m, 앞머리 `=K/`·`(C` 같은 2~3바이트 찌꺼기는 포인터로 자를 것.
- `BCAST/BCAST.BIN`(627MB) = 클립 26,404개: 2,048B 머리(`PCM FILE START`, 이름 0x10, size: 크기, 글 0x80 최대 76자) + 음성(2,048 정렬). 이름 뺀 고유 글 13,607개 271,386자.
- 새턴판 번역과 똑같은 문장은 127개뿐 → 새로 번역. 용어·표기는 새턴판에 맞춤.

## 그림
- 묶음(ZAR 등) = <머리 u16, `-nc-`/`-bz-`, 압축 크기(+7), 원래 크기(+11), 이름> + 자료. 12,514개 전부 풀림.
- TBD/DAT = <개수> + 16B×n <형식, 폭, 높이, 위치, 번호>. 형식 위 비트 0x8=bz 압축, 0x4=다른 압축(미확인, 새턴 lz 빅엔디언으로는 안 됨), 0=그대로. 고유 2,362장 풀림. 글자가 든 것은 ETC_DATA·EVENT·FLOW_PRG·NEWS·TRAINING.
- 못 읽은 것: 형식 0x07(8bpp 팔레트)·0x10(작은 VQ)·0x40000000, MCH*.TBD 21개.
- PVR(GBIX) 4,553장 = 거의 얼굴·유니폼.

## 글 넣기 (2026-12-23, 글만 들어간 판)
- 하스피 지시 «글만 넣고 세션정리» → 글 + 한글 글꼴만 넣고 멈춤. 그림·중계 글·이름 입력 글자판은 안 함.
- 결과 = `build/track5.bin`(md5 4cd15706b2500a51161fbcc5c7c11be5, 원본 26f88fa1…, 바뀐 섹터 3,566, 범위 밖 0, 되읽기 다름 0). 트랙 3 은 안 바뀜. **F: 설치·릴리즈·git 안 함. 실기 확인 전.**
- 빌드 순서: `export PYTHONIOENCODING=utf-8 PYTHONUTF8=1` 뒤 `python tools/build_text.py` → `build_font.py` → `build_disc.py`.
- 원문→번역 = `tools/ko.py`(통째 덮어쓰기 `trans/ko/ov.json` → sdb → tdb 조립 → 넘치면 `tight.py`). 손으로 줄인 문장 = `trans/ko/tight1.txt`(번호는 work/ov1.pkl) → `tools/mk_tight.py` → `trans/ko/tight.json`. 창 검사 = `tools/check_layout.py`(넘침 0).
- 대사 창 = 반각 40칸×3줄, 40번째 칸이 반각이면 39까지, 3줄째는 되도록 38.
- 한글 배정 = `trans/charmap.txt` 2,360자(KS 2,350 + 10). 뒤에만 추가할 것. 글자 칸 번호식은 build_font.py `no()`(亜=565).
- 자리: 한글 이름이 길어져 파일 안에서 글을 재배치하고 주소를 고침. 그래도 모자란 4파일은 개발용 영문 기록 문구를 비워 씀.
- 주소 없는 글(TRAINING 1,200여 개)은 모듈마다 딸려 온 안 쓰이는 사본. 원래 길이에 들어갈 때만 제자리로 바꿈.
- 안 옮긴 글 212개는 거의 개발용 문구·금칙어·이름 입력 글자표.

## v0.9 전체 한글화 (2026-12-23)
- 결과 = `build/track5.bin` md5 8be18daffb617c8b6bdd5d104187f226(바뀐 섹터 38,368, 범위 밖 0, 되읽기 다름 0). F: 원래 폴더 트랙 5 덮어씀(md5 같음). 배포 zip md5 76A9B116CB5BB7FE200B3203F46EB098, GitHub 비공개 v0.9. **실기 확인 전.**
- 빌드 = `bash build_all.sh`(차례 고정, 이름표가 글자를 더할 수 있어 글꼴은 이름 뒤). 배포 = `python tools/make_dist.py`.
- 글꼴이 한자 자리를 덮으므로 한자 글이 하나라도 안 바뀌면 엉뚱한 한글로 보인다(円·億·월·일 포함).
- 중계 글: `trans/bc/*.txt`(번호는 bc_units.json) + 이름·숫자·팀은 `bc_auto.py` → `build_bcast.py`(build/sectors.pkl).
- 이름표: `build_names.py` — BPINFO 5,029명(92B), 모듈 15개(30B), CSAVE3 4,466명(29B), 감독·코치 표 326+453명(56B, 모듈 13곳), PL_EDIT 만화 주인공 177명(92B, 입력한 이름과 비교하는 표), HOMETOWN 지명 1,268개(126B, 이름 +0·읽기 +35, 읽기는 첫 글자 찾기용이라 그대로). 13바이트 한도로 812명 줄임. 손 읽기 = `trans/ko/person2.txt`.
- 표 안 이름은 앞에 숫자 바이트가 붙어 추출기에 안 잡힌다 → `tools/chk_tables.py`(일정 간격 표)·`chk_left.py`·`chk_suffix.py` 로 검사할 것.
- 글자판: `build_nentry.py` — 0xdfcc 히라가나 판(56312·56417)을 자음×모음 한글 판으로, 0xc784 한자 목록 50개를 한글 목록으로. 탭 «히라가나»→«기본 글자». 카타카나·영숫자 탭은 원래대로.
- 응원가 이름 = `build_songs.py`(GAME2/SS_SMP.BIN).
- 그림: `python tools/runatl.py gfx3,gfx4 …` 처럼 **gfx3·gfx4 는 반드시 함께**(84번 그림을 나눠 그림), gfx1·2 는 단독 실행. 넣기 = `build_gfx.py`, 검사 = `check_gfx.py`.
- 안 바꾼 것: 드림패스포트(2_DP), 배경 사진 속 간판·전광판(510·549), 2208·2200 의 작은 «ドレミ» 장식, 제작진 이름, 개발용 기록 문구.

## 실기에서 볼 것
제목·새로 시작 → 이름 입력(«기본 글자»·«한글» 탭, 하·스·피) → 홈타운 고르기 → 선수 목록·감독 이름 → 경기 중계 글 → 연습·뉴스·방송국·VM 관리 화면.
