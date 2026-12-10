# -*- coding: utf-8 -*-
"""quickstart.py — botasaurus + --enable-unsafe-swiftshader 最小启动示例。

用法（Xvfb 跑 headed，实验室同款）：
    xvfb-run -a .venv/bin/python quickstart.py [--url https://example.com]

要点（实验室 R7/R10 实测钉死）：
  1. Browser.create() 在 4.0.101 是坏的——直接 Browser(Config(...))。
  2. Tab.evaluate 必须加 return，如 evaluate("return navigator.webdriver")。
  3. --enable-unsafe-swiftshader 是 WebGL 能过的关键开关。
  4. 代理用 --proxy-server= 传入；无代理可不传。
"""
import argparse
import os
import shutil
import sys
import time

from botasaurus_driver.core.browser import Browser
from botasaurus_driver.core.config import Config


def find_chrome():
    for p in (os.environ.get("CHROME_EXE", ""),
              "/opt/google/chrome/chrome",
              "/usr/bin/google-chrome",
              shutil.which("google-chrome") or "",
              shutil.which("chromium") or ""):
        if p and os.path.exists(p):
            return p
    raise SystemExit("no Chrome 158 found; set CHROME_EXE or install google-chrome-stable")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="about:blank")
    ap.add_argument("--proxy", default=os.environ.get("PROXY_SERVER", ""),
                    help="e.g. http://127.0.0.1:18080")
    args = ap.parse_args()

    argv = ["--no-sandbox", "--disable-dev-shm-usage",
            "--window-size=1366,768",
            "--ignore-certificate-errors",
            "--enable-unsafe-swiftshader"]
    if args.proxy:
        argv.append("--proxy-server=" + args.proxy)

    cfg = Config(headless=False, chrome_executable_path=find_chrome(),
                 arguments=argv)
    browser = Browser(cfg)
    browser.start()
    try:
        tab = browser.get(args.url)
        time.sleep(2)
        print("webdriver:", tab.evaluate("return navigator.webdriver"))
        print("userAgent:", tab.evaluate("return navigator.userAgent"))
        print("webgl:", tab.evaluate(
            "return (() => { const c = document.createElement('canvas');"
            " const g = c.getContext('webgl');"
            " return g ? g.getParameter(g.RENDERER) : 'no-webgl'; })()"))
    finally:
        browser.close()
    print("QUICKSTART OK")


if __name__ == "__main__":
    main()
