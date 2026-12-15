"""
Wrapper Python untuk menjalankan perekaman layar otomatis Full HD 1080p (1920x1080)
dan pengambilan fig4_ui_showcase.png menggunakan Playwright.

Penggunaan:
    python scripts/record_demo_1080p.py
"""
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
JS_SCRIPT = BASE_DIR / "scripts" / "record_demo_1080p.mjs"
FRONTEND_DIR = BASE_DIR / "frontend"


def main():
    cmd = ["node", str(JS_SCRIPT)]
    print(f"[DEMO-1080P] Running: {' '.join(cmd)} (cwd={FRONTEND_DIR})", flush=True)
    res = subprocess.run(cmd, cwd=str(FRONTEND_DIR))
    sys.exit(res.returncode)


if __name__ == "__main__":
    main()
