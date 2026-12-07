"""page_naver.js 를 조용한 브라우저가 읽는 곳(~/.vscode-quiet-browser/plugins/naver.js)에 복사. 고친 뒤 한 번 실행."""
import pathlib
import shutil
d = pathlib.Path.home() / ".vscode-quiet-browser" / "plugins"
d.mkdir(parents=True, exist_ok=True)
print(shutil.copyfile(pathlib.Path(__file__).parent / "page_naver.js", d / "naver.js"))
