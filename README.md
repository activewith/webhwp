# 웹 한글 편집기 (webhwp)

브라우저에서 HWP·HWPX 문서를 열고 편집·저장하는 웹앱(PWA)입니다.
주소: https://hwp.activewith.net

- 편집 엔진·UI: [rhwp](https://github.com/edwardkim/rhwp) v0.9.3 (MIT, Edward Kim) 정적 빌드
- 문서는 브라우저 안에서만 처리되며 서버로 전송되지 않습니다.
- 휴대폰: 주소 접속 후 브라우저 메뉴의 "홈 화면에 추가"(iOS Safari는 공유 → 홈 화면에 추가)로 앱처럼 설치. 설치 후 오프라인에서도 동작합니다.

## 알려진 제한
- 한컴 전용 글꼴이 없어 화면 모양이 한컴오피스와 다를 수 있습니다.
- HWP(바이너리)로 다시 저장하면 손상될 수 있습니다. 중요한 문서는 HWPX 저장을 권장합니다.
- 휴대폰 브라우저에서는 같은 파일에 덮어쓰기가 되지 않고 다운로드 폴더에 새 파일로 저장됩니다.
- 입찰·적격심사 제출 서류는 한컴오피스에서 최종 확인 후 제출하십시오.

## 배포 구성
- GitHub Pages: main 브랜치 / 루트 폴더
- `CNAME`: hwp.activewith.net (DNS: `hwp` CNAME → `activewith.github.io`)
- `.nojekyll`: Jekyll 처리 생략

## 업데이트 방법 (rhwp 새 버전 반영)
도구 메뉴의 "업데이트 확인"이 하루 한 번 npm(@rhwp/core) 최신 버전을 확인해 알려 줍니다. 앱이 스스로 업데이트되지는 않습니다.

```bash
V=<버전>   # 예: 0.9.3
git clone --depth 1 --branch v$V https://github.com/edwardkim/rhwp.git && cd rhwp
npm pack @rhwp/core@$V && tar xzf rhwp-core-$V.tgz
mkdir -p pkg && cp package/rhwp* pkg/ && cp pkg/rhwp.js pkg/rhwp_bg.wasm rhwp-studio/public/
cd rhwp-studio && npm ci
RHWP_WITHOUT_HWPCTRL=1 npx vite build --base ./ --outDir dist-rel
python3 <이 저장소>/custom/apply.py dist-rel $V      # 사용자 수정 일괄 적용
```
그다음 이 저장소의 파일을 `dist-rel` 내용으로 바꾸되 아래 파일은 유지합니다.
- `CNAME`, `.nojekyll`, `README.md`, `custom/`, `icons/file-*.png`, `tools/hwp-icon-set.zip`
- `aw/` (conv.activewith.net의 HWP→PDF 글자 층용 나눔고딕 TTF와 OFL 라이선스)
- `LICENSE-rhwp.txt`(rhwp `LICENSE`), `notices/`(npm 패키지의 `notices/` 폴더로 교체)

업데이트 후 확인: HWP·HWPX 열기·저장, 오프라인 실행, 도구 메뉴 항목, conv.activewith.net(AWconv)의 HWP 변환 탭.
AWconv는 이 사이트의 `rhwp.js`·`rhwp_bg.wasm`·`fonts/NotoSerifKR-*`·`fonts/NotoSansKR-*`를 직접 불러오므로 파일 위치와 엔진 함수(`renderPageToCanvas`, `exportHwpxWithReport`, `contentLoss`, `takeBytes`)가 유지돼야 합니다.

## 라이선스
- rhwp: MIT — `LICENSE-rhwp.txt`
- 글꼴: `fonts/FONTS.md`
- 엔진 서드파티 고지: `notices/THIRD_PARTY_LICENSES.md`

## 추가 메뉴 (도구 메뉴, 원본 rhwp-studio에 없는 기능)
- `PC 앱으로 설치 (오프라인 사용)…`: Chrome·Edge의 설치 창 호출. 이미 설치·미지원 시 안내 표시
- `HWP 파일 아이콘 설정 도구 받기 (Windows)…`: `tools/hwp-icon-set.zip`(PowerShell 스크립트) 내려받기 + 실행 안내
- `업데이트 확인…`: 하루 한 번 npm 레지스트리에서 rhwp 최신 버전 확인, 새 버전이면 도구 메뉴에 빨간 점과 NEW 표시
- 원본 조각: `custom/head.html`, `custom/menu.html`, `custom/body.html`, `custom/update.html` — `custom/apply.py`가 삽입
