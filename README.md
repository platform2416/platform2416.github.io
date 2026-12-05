# 스파이더K 홈페이지

배달대행 통합 플랫폼 **스파이더K**의 공식 홈페이지입니다.
정적 사이트(HTML/CSS/JS)라 GitHub Pages에 그대로 올리면 됩니다.

- 주소(예정): `https://platform2416.github.io`
- 대표전화: 1688-1825 / 1688-5663
- 이메일: best_2416@naver.com

## 폴더 구성

```
index.html                     메인 (히어로·회사소개·K대리점 창업·프로그램·소식·문의)
404.html                       없는 주소로 들어왔을 때
posts/                         소식 게시글
  2026-12-05-delivery-fee-cap.html
assets/css/style.css           전체 디자인
assets/js/site-config.js       ★ 연락처·다운로드 링크 설정 (여기만 고치면 됨)
assets/js/main.js              메뉴·FAQ·문의폼·다운로드 카드 동작
assets/img/                    이미지 (og-cover.jpg = 카톡·SNS 미리보기)
tools/add_post.py              새 소식 글 추가 도구
tools/_post_template.html      게시글 기본 틀 (직접 수정하지 않아도 됨)
tools/verify_site.py           자동 검사 (모바일·PC 화면, 링크, 폼)
tools/prep_images.py           블로그 이미지를 웹용 webp로 변환
.nojekyll                      GitHub Pages에서 폴더 그대로 올리기 위한 표시
```

## 자주 하는 수정

### 1) 프로그램 다운로드 링크 연결 (가장 많이 쓸 부분)

GitHub Releases에 APK·설치파일을 올린 뒤 `assets/js/site-config.js`의 `url`만 채우면
카드가 바로 "다운로드" 버튼으로 바뀝니다.

```js
downloads: {
  rider: {
    url: "https://github.com/platform2416/platform2416.github.io/releases/latest/download/spiderk-rider.apk",
    version: "v1.0.0",
    updated: "2026.12.10",
    size: "18.4MB"
  },
  ...
}
```

`url`이 비어 있으면 지금처럼 "상담 후 링크 발급" 상태로 두고 문의 폼으로 안내합니다.

### 2) 연락처 바꾸기

전화번호·이메일은 `assets/js/site-config.js`(문의 폼이 쓰는 값)와
`index.html`·`posts/*.html`의 `tel:` 링크 두 곳에 있습니다. 함께 바꿔 주세요.

### 3) 새 소식 글 추가 (매일)

블로그 원고를 그대로 옮겨 쓰는 방식입니다.

```bash
# 1. 본문을 텍스트로 저장 (## 소제목 / 빈 줄로 문단 / - 목록 / ![](이미지) | 캡션)
# 2. 아래 명령 실행
python3 tools/add_post.py \
  --date 2026-12-06 \
  --title "글 제목" \
  --tag "수수료 · 정책" \
  --summary "목록 카드에 보일 두 줄 요약" \
  --body body.txt \
  --image assets/img/news-2026-12-06-1.webp
```

- `posts/2026-12-06-....html` 게시글이 만들어지고
- 메인 "스파이더K 소식" 맨 위에 카드가 자동으로 들어갑니다.

이미지는 `tools/prep_images.py`처럼 webp로 줄여 `assets/img/`에 넣으면 됩니다.
(블로그용 PNG를 그대로 올리면 1MB가 넘어가서 느립니다.)

## 로컬에서 보기

```bash
cd spider-k-site
python3 -m http.server 8765
# 브라우저에서 http://127.0.0.1:8765
```

## 검사

```bash
# 서버를 띄운 상태에서
python3 tools/verify_site.py
```

모바일 390×844 / PC 1280×800 화면, 메뉴·FAQ·폼·게시글 이동, 가로 넘침,
콘솔 에러를 자동으로 확인하고 스크린샷을 남깁니다.

## GitHub Pages 올리기

```bash
# 저장소가 아직 없으면 GitHub에서 platform2416.github.io 이름으로 public 저장소를 만든 뒤
cd spider-k-site
git init
git add .
git commit -m "스파이더K 홈페이지"
git branch -M main
git remote add origin https://github.com/platform2416/platform2416.github.io.git
git push -u origin main
```

푸시 후 GitHub 저장소 → Settings → Pages 에서 Branch를 `main` / `(root)`로 지정하면
1~2분 뒤 `https://platform2416.github.io` 에서 열립니다.

## 안내 문구 원칙

- 확인되지 않은 지점 수·기사 수·매출·연혁은 넣지 않았습니다.
- 프로그램 설치 파일은 아직 배포 전이라 "상담 후 링크 발급"으로 표시했습니다.
- 문의 폼은 서버로 보내지 않습니다. 메일 앱(`mailto:`)으로 넘기거나 내용을 복사해 보내는 방식입니다.
