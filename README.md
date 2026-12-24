# 来顶帽子吧 🎅

给头像 P 一顶圣诞帽。把图片拖进窗口，挑一顶帽子，拖到头上，按 **Enter** 保存。合照里有几个人，就复制几顶，分别调整。

[下载 Windows x64 便携版](https://github.com/CHIP-PHILO-GH/SantaHatStudio/releases/latest/download/SantaHatStudio-Windows-x64.zip) · [查看发布记录](https://github.com/CHIP-PHILO-GH/SantaHatStudio/releases)

![圣诞帽编辑器，左边选款式，中间调整雪人头像，右边管理帽子](preview.png)

## 三步做好圣诞头像

1. **打开头像**　将 ZIP 完整解压到可写文件夹，双击 `来顶帽子吧.exe`。拖入图片，或将鼠标移到窗口内按 Ctrl + V。也可以选一个文件夹，逐张处理 JPG、PNG、WebP 或 BMP。
2. **戴好帽子**　从左侧 7 款圣诞帽中选一款。拖动帽身移动，拖动选框四角同时调整角度和大小。点击「圆形预览」查看社交头像的裁切效果。切换款式时会尽量保留帽檐位置。
3. **保存 PNG**　按 Enter 将成品保存到程序旁的 `来顶帽子吧/成品/`，有下一张时自动切换。输出保留原图尺寸，圆形遮罩和选框不会写进图片。同名文件自动加序号，原图保留。

## 多人合照与自定义帽子

- 点击「复制帽子」后，新帽子会略微错开。点击画布上的帽子或右侧列表可选中它，再独立换款、翻转或缩放。列表一次显示三顶，更多帽子用滚轮查看。
- 点击「添加自己的帽子」导入带透明通道的 PNG 或 WebP。建议先裁掉过大的透明留白。自定义款式保存在 `来顶帽子吧/帽子/`，下次启动仍可使用。
- 文件夹模式适合连续修图，每个头像的位置需要手动调整。切换图片会暂存本次调整，退出前请逐张保存。

| 操作 | 快捷键 |
| --- | --- |
| 打开图片 / 粘贴图片 | Ctrl + O / Ctrl + V |
| 缩放 / 旋转 | 滚轮 / Shift + 滚轮 |
| 复制 / 删除多余帽子 | Ctrl + D / Delete |
| 撤销 / 重做 | Ctrl + Z / Ctrl + Y |
| 保存并前进 | Enter |

## 本地数据

应用离线运行，无需账户。鼠标悬停在未激活窗口上时也会尝试临时接管 Ctrl + V，按键后才读取剪贴板。要粘贴到其他程序，请先把鼠标移出本窗口。若快捷键冲突，请先点击编辑器。

剪贴板图片保留在本次会话内。程序会在 `来顶帽子吧/folder.txt` 记住上次选择的目录，导入的帽子和成品文件名可能带有原文件名。分享时请使用 Releases 的干净压缩包。移动软件请连同 `_internal` 和素材目录一起移动。

## 从源码运行

在 Windows x64 安装 Python 3.13，在项目根目录打开 PowerShell。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.pyw
```

运行 `./build.ps1` 生成便携版。构建脚本只复制内置资源、说明与许可，不收集个人配置、导入的帽子和成品。

## 许可

程序源码、原创经典红帽和图标采用 [MIT](LICENSE)。其他帽子的作者、改动和授权见[素材说明](来顶帽子吧/内置/CREDITS.txt)。第三方运行库见 [依赖说明](licenses/NOTICE.md)。
