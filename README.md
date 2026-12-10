# cloak-browser-stack（改装浏览器栈）

大白话：这是一套“改装过的浏览器”启动方法。普通浏览器一上网，网站一眼就能看出“这是程序在跑，不是真人”，直接拦。这一套把浏览器改装了一下，让普通网站查不出来它是程序。

改了什么：一是换了“皮肤”（botasaurus 自带的 rebrowser 补丁，打在 Chromium 源码层）；二是启动时加一个开关 `--enable-unsafe-swiftshader`，让画图那部分（WebGL）看起来像真显卡在画。改完之后，本地、Sannysoft、BrowserScan、Turnstile 这些检测站都能过（好窗口时）。

来源：CloakBrowser 破壁实验室，2026-12-08 起 39 轮实测，R10 正式定为并行主方案。实验室完整报告不在这个仓库，这里只放能直接用的搭建方法。

## 快速开始

```bash
bash setup.sh        # 建 venv、装依赖
python3 quickstart.py  # 打开 about:blank，自测 navigator.webdriver
```

需要：Python 3.12、Chrome 158（稳定版 .deb，或系统 Chrome）、一台 Linux 机器（实测 4 核 / 7.8G 内存可跑，编译 Chromium 不在此列）。

## 关键版本（钉死，别乱升）

- botasaurus-driver **4.0.101**（`requirements.txt` 已全量钉死 13 个包）
- Chrome **158.0.8127.107**（真 Chrome 稳定版；解压版或系统版都行）
- Python **3.12**

## 启动方法（最小例子，见 quickstart.py）

```python
from botasaurus_driver.core.browser import Browser
from botasaurus_driver.core.config import Config

args = ["--no-sandbox", "--disable-dev-shm-usage",
        "--window-size=1366,768",
        "--ignore-certificate-errors",
        "--enable-unsafe-swiftshader"]  # 关键开关：WebGL 走 SwiftShader
# 有代理时再加："--proxy-server=http://127.0.0.1:端口"
cfg = Config(headless=False,
             chrome_executable_path="/opt/google/chrome/chrome",
             arguments=args)
browser = Browser(cfg)
browser.start()
tab = browser.get("https://example.com")
print(tab.evaluate("return navigator.webdriver"))  # 必须是 False
browser.close()
```

headless=False 是有意为之：实验室一直用 Xvfb 跑 headed（`xvfb-run -a python ...`），无头模式指纹特征不同。

## 有什么坑（先读再动手）

1. **`Browser.create()` 是坏的**（4.0.101 上游 bug）：它传 `profile_directory=` / `browser_args=` 给 Config，但 Config 只认 `profile=` / `arguments=`，会报 TypeError。不要用它，直接 `Browser(Config(...))`。
2. **`Tab.evaluate` 必须加 `return`**：写 `tab.evaluate("1+1")` 拿不到值，要写 `tab.evaluate("return 1+1")`。不加 `return` 的表达式一律按这个规矩处理。
3. **每次启动都是临时 profile**：上游没有持久 profile 的 helper，身份（cookie、localStorage）不跨启动保留。需要持久身份自己接 profile 目录。
4. **没有 pierce / listener helper**：要穿 iframe（比如 Turnstile）或监听网络请求，得自己用 CDP 或在上层包一层，驱动本身不提供。
5. **出口决定成败**：同一套栈，窗口好时 6 站全过，窗口冷时大面积未加载。跑不通先查出口，别先怀疑栈。

## 天花板（诚实写明）

- CreepJS 本机天花板 44%：canvas / WebGL / 音频 / 字体全是原装 Chrome + SwiftShader，没有真 GPU、没有真人桌面画像。高防站点过不了。
- 深指纹（真 GPU、真桌面、Windows/macOS 画像）不在本仓库范围内，需要另一台真机。

## 许可证

MIT，见 LICENSE。
