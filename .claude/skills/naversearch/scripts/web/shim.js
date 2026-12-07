"use strict";
// 크롬 확장 → 로컬 HTML 전환용 호환 계층.
// - chrome.storage.local  → localStorage (이 브라우저에만 저장: 최근 검색어·북마크·내 분야·기본 개수)
// - chrome.runtime.openOptionsPage → options.html 새 탭
// - 외부 주소 fetch → 로컬 서버 /proxy 로 중계 (CORS 우회 + 서버가 API 키·Referer를 붙임)
//   키는 브라우저에 두지 않는다. 서버가 config/keyword_config.local.json 에서 읽는다.
(function () {
  // VS Code Live Preview 등 다른 서버에서 이 파일을 열면 중계는 검색 서버(8765)로 보낸다
  const API = location.pathname.includes("/naversearch/scripts/web/") ? "http://127.0.0.1:8765" : "";
  window.NBB_API = API;
  const PREFIX = "nbb.";
  const read = (k) => {
    try { const v = localStorage.getItem(PREFIX + k); return v == null ? undefined : JSON.parse(v); }
    catch (e) { return undefined; }
  };
  const write = (k, v) => { try { localStorage.setItem(PREFIX + k, JSON.stringify(v)); } catch (e) {} };

  window.chrome = {
    storage: {
      local: {
        get(keys, cb) {
          const list = Array.isArray(keys) ? keys : [keys];
          const out = {};
          for (const k of list) { const v = read(k); if (v !== undefined) out[k] = v; }
          // 인증은 서버가 처리 → 검색 화면의 '키 미등록' 검사를 통과시키는 표시값
          if (list.includes("clientId")) out.clientId = "server";
          if (list.includes("clientSecret")) out.clientSecret = "server";
          setTimeout(() => cb && cb(out), 0);
        },
        set(obj, cb) {
          for (const [k, v] of Object.entries(obj || {})) {
            if (k === "clientId" || k === "clientSecret") continue;
            write(k, v);
          }
          setTimeout(() => cb && cb(), 0);
        },
      },
    },
    runtime: { openOptionsPage() { location.href = "options.html"; } },   // 같은 탭에서 (VS Code 미리보기 호환)
  };

  const nativeFetch = window.fetch.bind(window);
  window.fetch = function (input, init) {
    const url = typeof input === "string" ? input : input.url;
    if (!/^https?:\/\//i.test(url) || url.startsWith(location.origin) || (API && url.startsWith(API))) return nativeFetch(input, init);
    init = init || {};
    const headers = {};
    if (init.headers) {
      const h = new Headers(init.headers);
      h.forEach((v, k) => {
        if (!/^x-naver-client-/i.test(k)) headers[k] = v;   // 키 헤더는 서버가 붙인다
      });
    }
    return nativeFetch(API + "/proxy", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        url, method: (init.method || "GET").toUpperCase(), headers,
        body: typeof init.body === "string" ? init.body : (init.body ? String(init.body) : null),
      }),
    });
  };
})();
