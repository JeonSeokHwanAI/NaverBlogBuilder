// vscode-tab 확장 — 외부(open_tab.py)에서 URI 로 불러 주소를 VS Code 안 탭으로 연다.
// 호출: vscode://local.vscode-tab/open?url=<인코딩된 주소>&name=<탭이름>
const vscode = require('vscode');

const panels = new Map(); // 탭이름 → WebviewPanel (같은 이름이면 새로 만들지 않고 재사용)

function html(url) {
  const esc = (s) => s.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;');
  const u = esc(url);
  return `<!doctype html><html><head><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; frame-src *; style-src 'unsafe-inline'; script-src 'unsafe-inline';">
<style>
  html,body{margin:0;padding:0;height:100%;overflow:hidden;background:#fff}
  .bar{display:flex;gap:6px;align-items:center;height:28px;padding:0 8px;font:12px sans-serif;
       background:var(--vscode-editor-background);color:var(--vscode-foreground);border-bottom:1px solid var(--vscode-panel-border)}
  .bar button{font:12px sans-serif;cursor:pointer}
  .bar span{opacity:.7;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
  iframe{border:0;width:100%;height:calc(100% - 29px)}
</style></head><body>
<div class="bar"><button id="r" title="새로고침">⟳</button><button id="c" title="크롬으로 열기">크롬</button><span>${u}</span></div>
<iframe id="f" src="${u}" allow="clipboard-read; clipboard-write; fullscreen"></iframe>
<script>
  const vscode = acquireVsCodeApi();
  document.getElementById('r').onclick = () => { const f = document.getElementById('f'); f.src = f.src; };
  document.getElementById('c').onclick = () => vscode.postMessage({ type: 'external' });
</script></body></html>`;
}

function openTab(url, name) {
  name = name || url;
  let panel = panels.get(name);
  if (panel) {
    panel.webview.html = html(url);
    panel.reveal(vscode.ViewColumn.Active);
  } else {
    panel = vscode.window.createWebviewPanel('vscodeTab', name, vscode.ViewColumn.Active, {
      enableScripts: true,
      retainContextWhenHidden: true,
    });
    panel.webview.html = html(url);
    panel.webview.onDidReceiveMessage((m) => {
      if (m && m.type === 'external') vscode.env.openExternal(vscode.Uri.parse(panel._url));
    });
    panel.onDidDispose(() => panels.delete(name));
    panels.set(name, panel);
  }
  panel._url = url;
}

// VS Code 내장 브라우저 탭으로 연다. 같은 주소(호스트+경로) 탭이 있으면 재사용.
async function openBrowser(url) {
  let filter;
  try {
    const u = new URL(url);
    filter = `${u.protocol}//${u.host}${u.pathname}`;
  } catch (_) {}
  await vscode.commands.executeCommand('workbench.action.browser.open', { url, reuseUrlFilter: filter });
}

function activate(context) {
  context.subscriptions.push(
    vscode.window.registerUriHandler({
      handleUri(uri) {
        // vscode://local.vscode-tab/focus-terminal — 포커스를 터미널(Claude)로 (Mac 시작 탭 끝, 키 입력 없이)
        if (uri.path === '/focus-terminal') {
          vscode.commands.executeCommand('workbench.action.terminal.focus');
          return;
        }
        // vscode://local.vscode-tab/pin — 지금 앞 탭을 고정(Pin). 이미 고정이면 그대로 (Mac 시작 탭, 2026-12-07 「탭 고정 방식」)
        if (uri.path === '/pin') {
          const t = vscode.window.tabGroups.activeTabGroup.activeTab;
          if (t && !t.isPinned) vscode.commands.executeCommand('workbench.action.pinEditor');
          return;
        }
        // vscode://local.vscode-tab/reset — 이 창의 편집기 탭을 모두 닫는다(고정 탭 포함). 저장 안 된 탭은 남긴다 (Mac 시작 탭 처음)
        if (uri.path === '/reset') {
          const tabs = vscode.window.tabGroups.all.flatMap((g) => g.tabs).filter((t) => !t.isDirty);
          if (tabs.length) vscode.window.tabGroups.close(tabs, true);
          return;
        }
        const q = new URLSearchParams(uri.query);
        const url = q.get('url');
        if (!url) {
          vscode.window.showWarningMessage('vscode-tab: url 값이 없습니다');
          return;
        }
        // 기본: VS Code 내장 브라우저(Integrated Browser)로 연다 (로그인 기억, 네이버 등 iframe 차단 사이트도 열림).
        // mode=webview 일 때만 예전 iframe 웹뷰 탭.
        if (q.get('mode') === 'webview') {
          openTab(url, q.get('name'));
        } else {
          openBrowser(url).catch((e) => {
            vscode.window.showWarningMessage('vscode-tab: 내장 브라우저 실패, 웹뷰로 엽니다 — ' + e);
            openTab(url, q.get('name'));
          });
        }
      },
    }),
    vscode.commands.registerCommand('vscodeTab.open', async () => {
      const url = await vscode.window.showInputBox({ prompt: '열 주소 (http/https)' });
      if (url) openTab(url, undefined);
    })
  );
}

function deactivate() {}

module.exports = { activate, deactivate };
