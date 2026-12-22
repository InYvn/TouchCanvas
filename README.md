# TouchCanvas · 手写画布

## 独立安装

[**下载 TouchCanvas 0.1.2 · DMG**](https://github.com/InYvn/TouchCanvas/releases/download/v0.1.2/TouchCanvas-0.1.2.dmg)　·　[发布说明与 SHA-256](https://github.com/InYvn/TouchCanvas/releases/tag/v0.1.2)

适用于 Apple 芯片 Mac，macOS 13 或更高版本。打开 DMG，把 **TouchCanvas** 拖进「应用程序」，推出镜像后再从「应用程序」打开。无需安装 Mipad DP Touch、平板模块或 Python。

默认可用鼠标或触控板书写。在左上角切换数位笔，系统需先能识别笔输入。独立笔记与宿主插件笔记分别保存。

**权限与数据**　默认使用鼠标或触控板，可切换到数位笔。笔记保存在本机独立目录 ~/Library/Application Support/TouchCanvas，不读取或覆盖宿主插件的笔记。

此构建采用本地临时签名，未经 Apple 公证。请先核对下载来源和发布页的 SHA-256。若仅因开发者未经验证被拦截，确认文件可信后可参考 [Apple 的打开说明](https://support.apple.com/zh-cn/102445)。若提示损坏、包含恶意软件或校验不一致，请停止安装。

## 功能

- **四种笔刷**：钢笔（压感最明显）、圆珠笔（窄幅压感）、荧光笔（半透明、一笔内不叠深）、铅笔（压感 + 倾斜变宽变淡），外加整笔橡皮擦。
- **两种输入模式**：笔（只有笔尖落墨，支持压感，纸面显示随笔刷粗细与缩放变化的圆环光标）、鼠标（触控板或鼠标拖动书写）。
- **纸张**：空白、横线、方格、点阵，可配 A4、Letter 或自由尺寸。自由页按窗口扩展；缩小窗口不会缩小纸面或重排已有笔迹，超出视口的部分可平移或缩小查看。
- **笔记管理**：新建、重命名、复制、删除（可恢复）、搜索；一条笔记多页，可加页、复制页、删页；每次编辑自动保存，关窗再开回到上次的位置。
- **撤销 / 重做**：按一笔或一次擦除，最多 50 步；每一页有独立的撤销历史（不跨启动保留）。
- **导出**：整页 PNG 或整本 PDF，矢量绘制，导出内容与当前缩放无关。

## 通过 Mipad DP Touch 使用插件

1. 在 Mipad DP Touch 的「扩展」中安装并打开 TouchCanvas。无需手动导入 ZIP。
2. 左上角打开笔记抽屉（首面缩略图与修改时间）或切换输入模式。设备异常详情通过提示图标展开，正常时不显示说明。右上角是导出和更多菜单。
3. 底部浮动栏选笔刷、颜色或撤销／重做。再点一次当前笔刷，打开粗细、不透明度和实时试笔面板；橡皮只调粗细。左右下角是页码和缩放。
4. 纸张、尺寸、页面操作都在右上角「⋯」菜单里。
5. 插件版使用小米笔时打开宿主的「触控笔专业模式」。没有笔时可切换到鼠标模式。
6. 暂不开放手指书写。已接入宿主触点的情况下仍可双指平移、缩放；触控板手势也可用于导航。

## 插件更新

支持 TouchCanvas 更新的宿主中，打开「插件与工具 → 手写画布 · TouchCanvas → 更新」。宿主只从本仓库的正式 Release 检查版本；有新版时先询问，再下载和校验 SHA-256。如果 TouchCanvas 已打开过，更新后需重新打开宿主。现有本地安装无需卸载，笔记保留。

维护者发布时，先同步 `plugin.json` 和入口模块的版本号。为 `X.Y.Z` 构建 `touchcanvas-plugin-X.Y.Z.zip`，附到本仓库的 `vX.Y.Z` 正式 Release，并在正文同一行写入 `touchcanvas-plugin-X.Y.Z.zip  sha256: <64位十六进制校验值>`。只推源码不会触发插件更新。

## 快捷键

| 快捷键 | 动作 |
| --- | --- |
| ⌘Z / ⇧⌘Z | 撤销 / 重做 |
| 空格 + 拖动 | 平移画布（不落墨） |
| Esc | 放弃当前笔画 |
| 双指捏合 / 触控板缩放 | 以手势中心缩放 |

## 数据

- 独立 App 保存在 `~/Library/Application Support/TouchCanvas/library.json`。
- 宿主插件位置：`~/Library/Application Support/MipadDPTouch/plugins/touchcanvas/data/library.json`
- 只保存结构化笔画（坐标、压力、倾斜、笔刷），不保存位图；写入是原子的，损坏的文件不会被静默覆盖。
- 新版宿主升级或重装插件会保留这个目录。使用旧版宿主重装，或卸载插件之前，请先备份此目录。
- 旧版笔记可直接打开；未记录修改时间的笔记不会显示推测日期，下一次实际编辑后才记录。使用自由页后请保留新版插件，旧版不能读取该页面尺寸；准备降级前先备份笔记并导出。

## 设计与自检

- `touchcanvas_plugin/design.py` 统一深浅主题、字号、间距、材质、选中和交互状态。笔刷是项目内绘制的矢量形状，无外部视觉资产。
- 在 macOS 的 Python 虚拟环境中安装 `pyobjc-framework-Cocoa` 和 `pyobjc-framework-Quartz`，然后在仓库根目录运行：

  ```sh
  python -m unittest discover -s tests
  python selftest.py
  python selftest_design.py dist/screenshots
  python tools/selftest_touchcanvas_host.py /path/to/mipad-dp-touch
  ```

  测试只使用临时笔记库；最后一项需要宿主源码。设计自检可生成深浅主题离屏截图。以 0.1.2 为例，运行 `python tools/selftest_touchcanvas_host.py --package dist/touchcanvas-plugin-0.1.2.zip` 构建插件包。

## 已知边界

- 倾斜只对铅笔生效，需要系统能识别笔的倾斜数据。
- 荧光笔按一笔一个轮廓填充，交叉处不会二次加深；跨笔叠加仍会加深，这是荧光笔的预期效果。
- 撤销历史上限 50 步，且不跨重启保存。

## 从源码构建独立 App

使用 Apple 芯片 Mac、Python 3.12 和 Xcode 命令行工具。所需的构建脚本和运行模块随本仓库提供。

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r standalone/requirements.txt
.venv/bin/python standalone/build.py
```

脚本在临时目录中构建并签名，完成离屏启动、镜像验证和文件比对后，生成 `dist/TouchCanvas-0.1.2.dmg`。不会自动安装或修改系统授权。共享构建代码的校验记录见 [kit.json](standalone/kit.json)。
