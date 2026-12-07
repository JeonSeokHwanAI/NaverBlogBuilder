"""조용한 브라우저 확장을 묶어(.vsix) 이 PC의 VS Code 에 설치한다. 외부 도구를 내려받지 않는다.

사용: py -3 install.py            설치하거나 새 판으로 바꿈 (0.2.0 부터는 창을 다시 읽지 않아도 바뀜)
      py -3 install.py --remove   지우기
"""
import json
import pathlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

EXT = pathlib.Path(__file__).resolve().parent / "extension"
pk = json.loads((EXT / "package.json").read_text(encoding="utf8"))
code = shutil.which("code.cmd") or shutil.which("code")
if not code:
    sys.exit("NO_CODE: code 명령이 없음")


def run(*a):
    r = subprocess.run([code, *a], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=120)
    print((r.stdout or r.stderr).strip().splitlines()[-1:] or r.returncode)
    return r.returncode


HOME = pathlib.Path.home() / ".vscode-quiet-browser"
if "--remove" in sys.argv:
    (HOME / "core.js").unlink(missing_ok=True)
    sys.exit(run("--uninstall-extension", f"{pk['publisher']}.{pk['name']}"))

MANIFEST = f"""<?xml version="1.0" encoding="utf-8"?><PackageManifest Version="2.0.0" xmlns="http://schemas.microsoft.com/developer/vsx-schema/2011"><Metadata><Identity Language="en-US" Id="{pk['name']}" Version="{pk['version']}" Publisher="{pk['publisher']}"/><DisplayName>{pk['displayName']}</DisplayName><Description xml:space="preserve">{pk['description']}</Description><Categories>Other</Categories><Properties><Property Id="Microsoft.VisualStudio.Code.Engine" Value="{pk['engines']['vscode']}"/></Properties></Metadata><Installation><InstallationTarget Id="Microsoft.VisualStudio.Code"/></Installation><Dependencies/><Assets><Asset Type="Microsoft.VisualStudio.Code.Manifest" Path="extension/package.json" Addressable="true"/></Assets></PackageManifest>"""
TYPES = '<?xml version="1.0" encoding="utf-8"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="json" ContentType="application/json"/><Default Extension="js" ContentType="application/javascript"/><Default Extension="txt" ContentType="text/plain"/><Default Extension="vsixmanifest" ContentType="text/xml"/></Types>'

HOME.mkdir(exist_ok=True)
shutil.copyfile(EXT / "core.js", HOME / "core.js")
have = subprocess.run([code, "--list-extensions", "--show-versions"], stdin=subprocess.DEVNULL, capture_output=True, text=True, encoding="utf8", errors="replace", timeout=120).stdout
if f"{pk['publisher']}.{pk['name']}@{pk['version']}" in have:
    sys.dont_write_bytecode = True
    import qb
    try:
        print("확장은 그대로, 새 core 로 바꿈:", qb.Browser().do("reload"))
    except qb.QBError as e:
        print("core 만 복사함 (켜져 있지 않음)", e)
    sys.exit(0)

with tempfile.TemporaryDirectory() as t:
    v = pathlib.Path(t) / "quiet-browser.vsix"
    with zipfile.ZipFile(v, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", TYPES)
        z.writestr("extension.vsixmanifest", MANIFEST)
        for f in ("package.json", "extension.js", "core.js", "THIRD_PARTY_LICENSE.txt"):
            z.write(EXT / f, f"extension/{f}")
    sys.exit(run("--install-extension", str(v)))
