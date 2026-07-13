# Builds handout.html — a printable classroom sheet with the game's QR code
# and install steps. Usage: python3 scripts/gen_handout.py <pages-url>
import base64
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    if len(sys.argv) < 2:
        print("usage: python3 scripts/gen_handout.py <pages-url>")
        sys.exit(1)
    url = sys.argv[1]

    qr_path = os.path.join(ROOT, "icons", "qr.png")
    result = subprocess.run(
        ["osascript", "-l", "JavaScript", os.path.join(ROOT, "scripts", "gen_qr.js"), url, qr_path],
        capture_output=True, text=True,
    )
    out = (result.stdout or "").strip()
    if not out.startswith("OK"):
        print("QR generation failed:", out, result.stderr)
        sys.exit(1)
    print(out)

    with open(qr_path, "rb") as f:
        qr_b64 = base64.b64encode(f.read()).decode()

    html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>단어펫 설치 안내</title>
<style>
  body {{ font-family: "Apple SD Gothic Neo", "Noto Sans KR", sans-serif; color: #3b3648;
         display: flex; justify-content: center; background: #f2f7ee; margin: 0; padding: 24px; }}
  .sheet {{ background: #fff; border: 3px solid #3b3648; border-radius: 24px; padding: 36px 42px;
            max-width: 560px; text-align: center; }}
  h1 {{ margin: 0; font-size: 34px; }}
  .sub {{ color: #7a748a; font-weight: 700; margin: 8px 0 20px; }}
  img.qr {{ width: 260px; height: 260px; image-rendering: pixelated; border: 3px solid #3b3648; border-radius: 16px; }}
  .url {{ font-family: monospace; font-size: 15px; margin: 14px 0 26px; word-break: break-all; }}
  ol {{ text-align: left; font-size: 16px; line-height: 1.9; font-weight: 600; margin: 0 auto; max-width: 420px; }}
  .note {{ margin-top: 22px; font-size: 13px; color: #7a748a; font-weight: 600; line-height: 1.7; }}
  @media print {{ body {{ background: #fff; padding: 0; }} .sheet {{ border-width: 2px; }} }}
</style>
</head>
<body>
  <div class="sheet">
    <h1>🥚 단어펫</h1>
    <div class="sub">영어 단어를 공부하면 자라는 나만의 펫!</div>
    <img class="qr" src="data:image/png;base64,{qr_b64}" alt="QR code" />
    <div class="url">{url}</div>
    <ol>
      <li>카메라로 QR 코드를 찍고 링크를 열어요.</li>
      <li><b>아이폰:</b> Safari 공유 버튼 → <b>홈 화면에 추가</b><br />
          <b>안드로이드:</b> Chrome 메뉴(⋮) → <b>홈 화면에 추가</b></li>
      <li>알에게 이름을 지어 주고, 매일 조금씩 공부해요!</li>
    </ol>
    <div class="note">
      하루 5분이면 충분해요. 펫은 절대 죽지 않으니 부담 갖지 마세요.<br />
      과금·광고 없음 · 회원가입 없음 · 데이터는 내 폰에만 저장돼요.
    </div>
  </div>
</body>
</html>
"""
    out_path = os.path.join(ROOT, "handout.html")
    with open(out_path, "w") as f:
        f.write(html)
    print("wrote", out_path)


if __name__ == "__main__":
    main()
