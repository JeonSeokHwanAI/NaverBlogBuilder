// NaverBlogBuilder: vscode://nbb.simple-opener/open?url=... 를 받아 Simple Browser로 연다.
// 보안: 내 PC 주소(127.0.0.1/localhost)만 연다.
const vscode = require("vscode");

exports.activate = (ctx) => {
  ctx.subscriptions.push(vscode.window.registerUriHandler({
    handleUri(uri) {
      const url = new URLSearchParams(uri.query).get("url") || "";
      if (!/^http:\/\/(127\.0\.0\.1|localhost)(:\d+)?\//.test(url)) {
        vscode.window.showWarningMessage("로컬 주소만 열 수 있습니다: " + url);
        return;
      }
      vscode.commands.executeCommand("simpleBrowser.show", url);
    },
  }));
};
exports.deactivate = () => {};
