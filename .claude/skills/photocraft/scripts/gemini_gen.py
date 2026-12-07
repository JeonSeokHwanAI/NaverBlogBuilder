"""제미나이(웹)로 소재 이미지 생성 → 다운로드. autopost의 디버그 Chrome 방식 재사용.

usage: py -3.12 -X utf8 gemini_gen.py <프롬프트.md> --out <폴더> [--only 1,3,5] [--timeout 180]
  프롬프트.md 형식:  "## 3. 제목 …"  다음 줄들 중 "> 영문 프롬프트" (인용 블록)
  저장: <폴더>/소재_NN.jpg (원본 PNG를 화질 95 JPG로 변환, 같은 번호가 있으면 소재_NN_v2.jpg …)

전제: 디버그 Chrome(포트 9222, 전용 프로필 DebugProfile9222)에 gemini.google.com 로그인 탭
  → .claude/skills/autopost/scripts/launch_debug_chrome.ps1  (ALREADY_OPEN / LAUNCHED_OK)
주의: Python 3.12(py -3.12) — 3.7엔 pyperclip/selenium 없음. 클립보드를 잠깐 씀.
"""
import argparse, os, re, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / ".claude/skills/autopost/scripts"))
import image_gen as g   # noqa: E402  (_attach_gemini, _submit, _scan_big_srcs, _wait_new_imgs, _save_blob_as_png)

ap = argparse.ArgumentParser()
ap.add_argument("md")
ap.add_argument("--out", required=True)
ap.add_argument("--only")
ap.add_argument("--timeout", type=int, default=180)
a = ap.parse_args()

text = Path(a.md).read_text(encoding="utf-8")
items = []
for m in re.finditer(r"^## (\d+)\.\s*(.+?)\n(.*?)(?=^## |\Z)", text, re.S | re.M):
    q = " ".join(l[1:].strip() for l in m.group(3).splitlines() if l.startswith(">"))
    if q:
        items.append((int(m.group(1)), m.group(2).strip(), q))
if a.only:
    want = {int(x) for x in a.only.split(",")}
    items = [it for it in items if it[0] in want]
if not items:
    sys.exit("프롬프트를 못 찾음 (## N. 제목 + > 인용 블록)")

out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
if not g._debug_port_open():
    sys.exit("디버그 Chrome(9222)이 없음 → launch_debug_chrome.ps1 먼저")
d = g._attach_gemini()

for no, title, prompt in items:
    print(f"[{no}] {title}")
    d.get("https://gemini.google.com/app")        # 새 대화 (앞 이미지 영향 없이)
    time.sleep(4)
    base = g._scan_big_srcs(d)
    try:   # 클립보드 붙여넣기(g._submit)는 창 포커스가 없으면 비어 있음 → 직접 타이핑
        # 안내 팝업(cdk-overlay)이 클릭을 가로막음 → ESC + 배경 클릭으로 닫고, 입력창은 JS로 포커스
        from selenium.webdriver.common.action_chains import ActionChains
        ActionChains(d).send_keys(g.Keys.ESCAPE).perform(); time.sleep(0.4)
        for bd in d.find_elements(g.By.CSS_SELECTOR, ".cdk-overlay-backdrop"):
            try: d.execute_script("arguments[0].click()", bd)
            except Exception: pass
        time.sleep(0.4)
        box = g._find_prompt_box(d)
        # 키 입력(send_keys)은 몇 장 뒤부터 안 먹힘 → 브라우저 안에서 insertText로 넣고 전송 버튼 클릭
        d.execute_script("arguments[0].focus(); document.execCommand('insertText', false, arguments[1]);",
                         box, "Generate an image: " + prompt)
        time.sleep(1.0)
        if not g._find_prompt_box(d).text.strip():
            raise RuntimeError("입력창이 비어 있음")
        send = [b for b in d.find_elements(g.By.CSS_SELECTOR, "button")
                if (b.get_attribute("aria-label") or "") == "메시지 보내기"]
        if send:
            d.execute_script("arguments[0].click()", send[-1])
        else:
            g._find_prompt_box(d).send_keys(g.Keys.ENTER)
    except Exception as e:
        print("  전송 실패:", e); continue
    imgs = g._wait_new_imgs(d, base, timeout=a.timeout)
    if not imgs:
        body = d.find_element("tag name", "body").text[-300:].replace("\n", " ")
        print("  실패: 이미지 없음 —", body); continue
    img, src, w, h = max(imgs, key=lambda t: t[2] * t[3])
    dest = out / f"소재_{no:02d}.png"
    k = 2
    while dest.exists() or dest.with_suffix(".jpg").exists():   # 최종 파일은 .jpg
        dest = out / f"소재_{no:02d}_v{k}.png"; k += 1
    # 1순위: '원본 크기 이미지 다운로드' 버튼 → 다운로드 폴더를 out으로 지정(CDP)
    got = None
    try:
        from selenium.webdriver.common.action_chains import ActionChains
        d.execute_cdp_cmd("Browser.setDownloadBehavior", {"behavior": "allow", "downloadPath": str(out.resolve())})
        before = set(out.iterdir())
        d.execute_script("arguments[0].scrollIntoView({block:'center'})", img)
        ActionChains(d).move_to_element(img).perform(); time.sleep(1)
        btn = [b for b in d.find_elements(g.By.CSS_SELECTOR, "button")
               if (b.get_attribute("aria-label") or "") == "원본 크기 이미지 다운로드" and b.is_displayed()]
        if btn:
            d.execute_script("arguments[0].click()", btn[-1])
            for _ in range(90):
                time.sleep(1)
                new = [p for p in set(out.iterdir()) - before
                       if p.suffix.lower() in (".png", ".jpg", ".jpeg", ".webp") and p.stat().st_size > 0]
                if new:
                    time.sleep(1)
                    new[0].rename(dest.with_suffix(new[0].suffix.lower())); got = dest.with_suffix(new[0].suffix.lower())
                    break
    except Exception as e:
        print("  원본 다운로드 실패 → 화면 이미지로:", str(e).splitlines()[0])
    how = "원본"
    if not got and g._save_blob_as_png(d, img, dest):
        got, how = dest, "화면"
    if got:   # 용량: PNG(≈8MB) → JPG 화질 95(≈1.5MB), 눈으로 차이 없음
        from PIL import Image
        jpg = got.with_suffix(".jpg")
        im = Image.open(got).convert("RGB"); im.save(jpg, quality=95, subsampling=0)
        if jpg != got:
            got.unlink()
        print(f"  저장({how}) {jpg.name}  {im.size[0]}x{im.size[1]}  {jpg.stat().st_size // 1024}KB")
    else:
        print("  저장 실패")
    time.sleep(2)
