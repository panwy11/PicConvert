# PicConvert · 图片格式批量转换工具

一款免安装、双击即用的 Windows 桌面小工具，用于常见图片格式批量互转与 PDF 转图片。

## 功能特性

### ① 常见图片格式互转
- 支持 PNG / JPG / WEBP / BMP / TIFF / GIF 六种格式互转
- 支持文件或整个文件夹批量导入
- 画质可选（高画质 / 标准 / 更小文件），输出目录自定义

### ② PDF 转图片
- PDF 每一页导出为一张图片，合同、扫描件一键转图
- 清晰度可选：标准 / 高清 / 超清 / 原图大小
- 可选择导出每一页，或只导出第 1 页（如封面）

### ③ 省心细节
- 转换完成自动打开输出目录
- 同名文件自动改名，不覆盖原图
- 纯本地处理，文件不出内网

## 使用方法

1. 前往 [Releases](../../releases)（或仓库根目录）下载 `PicConvert.exe`
2. 双击即可运行，**无需安装、无需管理员权限**
3. 左侧选择目标格式 → 添加文件 → 开始转换

## 从源码运行

依赖：Python 3.8+，以及 Pillow、PyMuPDF：

```bash
pip install pillow pymupdf
python picconvert.py
```

## 打包 exe

```bash
pip install pyinstaller
pyinstaller --noconfirm --clean --onefile --noconsole --name PicConvert --hidden-import pymupdf picconvert.py
```

## 技术栈

- Python + Tkinter（纯标准库 GUI，无第三方 UI 依赖）
- Pillow：图片格式转换
- PyMuPDF：PDF 按页渲染导出

## 环境要求

- Windows 7 及以上（exe 已内置全部依赖）
- 无需管理员权限，可放 U 盘便携使用
