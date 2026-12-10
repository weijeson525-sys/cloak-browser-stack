#!/usr/bin/env bash
# cloak-browser-stack 一键搭建：建 venv、装钉死版本的依赖。
# 不装 Chrome 本体，不装 venv 本身——Chrome 请另行装 158 稳定版
# （系统版 /usr/bin/google-chrome 或解压版均可，见 README）。
set -euo pipefail
cd "$(dirname "$0")"

PY=python3.12
if ! command -v "$PY" >/dev/null 2>&1; then
  PY=python3
fi
echo "using: $($PY --version)"

if [ ! -d .venv ]; then
  "$PY" -m venv .venv
fi
.venv/bin/pip install --upgrade pip
.venv/bin/pip install -r requirements.txt

echo "--- smoke ---"
.venv/bin/python -c "import botasaurus_driver; print('botasaurus_driver', botasaurus_driver.__version__ if hasattr(botasaurus_driver, '__version__') else 'ok')"
echo "setup done. run: xvfb-run -a .venv/bin/python quickstart.py"
