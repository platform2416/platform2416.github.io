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

   항목별 추가 설정 (선택)
     btnLabel : 버튼 글자 (기본 "다운로드")
     badge    : 상태 배지 글자 (기본 "정식 배포")

   그리고 페이지 하단 카카오톡 1:1 상담은 contact.kakao.url 에 채널 주소를 넣으면
   바로 연결됩니다. 비워 두면 문의 폼으로 안내합니다.
   ========================================================================== */
window.SPIDERK_CONFIG = {
  site: {
    name: "스파이더K",
    url: "https://platform2416.github.io"
  },
  contact: {
    phonePrimary: "1688-1825",
    phoneSecond: "1688-5663",
    email: "best_2416@naver.com",
    kakao: {
      url: "",            // 예: https://pf.kakao.com/_xxxxxxxx
      label: "카카오톡 1:1 상담"
    }
  },
  downloads: {
    /* ----- 데스크탑(PC) ----- */
    admin_pc: {
      url: "",            // 예: https://github.com/.../releases/latest/download/spiderk-admin-setup.exe
      label: "스파이더K 관리자 PC",
      version: "",
      updated: "",
      size: ""
    },
    merchant_pc: {
      url: "",            // 예: https://github.com/.../releases/latest/download/spiderk-merchant-setup.exe
      label: "스파이더K 가맹점 PC",
      version: "",
      updated: "",
      size: ""
    },

    /* ----- 모바일(휴대폰) ----- */
    rider_app: {
      url: "",            // 예: .../spiderk-rider.apk
      label: "라이더 앱 (Android / iOS)",
      version: "",
      updated: "",
      size: ""
    },
    admin_app: {
      url: "",            // 예: .../spiderk-admin.apk
      label: "관리자 앱 (Android)",
      version: "",
      updated: "",
      size: ""
    },
    merchant_app: {
      url: "",            // 예: .../spiderk-merchant.apk
      label: "가맹점 앱 (Android / APK 직접 다운)",
      version: "",
      updated: "",
      size: ""
    },

    /* ----- 기타 필수 설치 ----- */
    dotnet: {
      url: "https://www.microsoft.com/en-us/download/details.aspx?id=30653",
      label: "Microsoft .NET Framework 4.5 (Windows 7 이상)",
      btnLabel: "공식 페이지 열기",
      badge: "공식 안내",
      version: "4.5",
      updated: "",
      size: ""
    },
    guide: {
      url: "",            // 예: .../spiderk-guide.pdf  (가맹점·지점 사용 가이드)
      label: "가맹점·지점 사용 가이드 (PDF)",
      version: "",
      updated: "",
      size: ""
    }
  }
};
