/* ==========================================================================
   스파이더K 사이트 설정
   --------------------------------------------------------------------------
   ★ 프로그램 다운로드 링크를 열 때 여기만 고치면 됩니다.

   GitHub Releases에 파일을 올린 뒤 아래 형식의 주소를 url 에 넣으면
   [프로그램 다운로드] 카드가 자동으로 "다운로드" 버튼으로 바뀝니다.

   url 예시)
     https://github.com/platform2416/platform2416.github.io/releases/latest/download/spiderk-rider.apk
     https://github.com/platform2416/platform2416.github.io/releases/download/v1.0.0/spiderk-rider.apk

   version / updated / size 는 비워 두어도 됩니다. (있으면 카드에 같이 표시)
   url 이 비어 있으면 "상담 후 링크 발급" 상태로 두고 문의 폼으로 안내합니다.
   ========================================================================== */
window.SPIDERK_CONFIG = {
  site: {
    name: "스파이더K",
    url: "https://platform2416.github.io"
  },
  contact: {
    phonePrimary: "1688-1825",
    phoneSecond: "1688-5663",
    email: "best_2416@naver.com"
  },
  downloads: {
    rider: {
      url: "",            // 예: https://github.com/.../releases/latest/download/spiderk-rider.apk
      label: "스파이더K 기사앱",
      version: "",        // 예: "v1.0.0"
      updated: "",        // 예: "2026.12.10"
      size: ""            // 예: "18.4MB"
    },
    branch: {
      url: "",            // 예: https://github.com/.../releases/latest/download/spiderk-branch-setup.exe
      label: "지점·가맹점 프로그램",
      version: "",
      updated: "",
      size: ""
    }
  }
};
