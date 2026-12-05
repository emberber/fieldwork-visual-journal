# Fieldwork Visual Journal

**田野微纪录影集 · 无需 AI、无需安装的离线照片工具**

## 点哪里开始？

1. 下载仓库 ZIP，并完整解压。
2. 双击 **index.html**，用桌面版 Chrome 或 Edge 打开。
3. 点击“选择照片”，或把照片拖入页面。
4. 编辑、排序、预览后，点击“制作并导出 GIF”，再点击“下载 GIF”。

无需账号、Python、命令行或网络。保持 index.html、app.js、style.css 在同一文件夹。不要直接在压缩包内打开；GitHub 的源码预览页不是操作界面。

## 照片怎么调整？

- **单张编辑：**点击“编辑”，在照片上拖出保留范围，保存裁切。可旋转、调节亮度和对比度、恢复原图。旋转会清除当前裁切，请重新选择。
- **多张排序：**勾选一张或多张，拖到目标照片前。所选照片保持相对顺序一起移动。也可使用“前移 / 后移”，方便键盘和触屏操作。
- **配对：**勾选两张，点击“配对所选两张”，它们会排列在一起。手动配对仅在相邻时生效。默认也自动配对相邻竖图；可选择每张单独展示。
- **撤销：**最近 20 次排序、移除、配对、照片编辑可撤销。影集设置不在撤销范围。
- **移除：**只影响当前影集，可撤销；磁盘原文件不变。
- **预览：**播放、暂停、前后翻页；可切换三种背景风格和三种比例。
- **导出：**下载循环 GIF 和全部画面的 JPEG 构图预览。

照片和编辑只在当前页面内存中。**关闭或刷新会丢失未导出的工作**；当前没有工程保存功能。已下载文件不受影响。

## 质量、体积和速度

支持最多 100 张 JPEG / PNG / WebP。单张最多 50 MB、5000 万像素。HEIC 不支持，动图不是本工具的用途，浏览器仅读取其静态帧。读取失败会明确列出本次导入序号。

默认 640px、128 色、短溶解转场；超过目标大小时尝试 560px/96 色、480px/64 色，并减少转场帧数。保留全部未移除照片。体积目标不保证达到，GIF 色彩可能与高清构图预览略有不同。

导出使用独立工作线程，逐帧传递，避免堆积全部原始帧；仍占用缩略图、历史和压缩数据内存。文件小不等于播放内存小。不建议在低内存手机上处理 100 张大图。推荐现代桌面 Chrome / Edge，其他浏览器未完整验证。

导出预算 280 秒，超时停止并说明失败，也可主动取消。后台标签页、浏览器挂起、输入解码和人工操作可延长等待，不能保证任意设备和图片都在五分钟内成功。无网络上传环节。实测见 BENCHMARK.md。

## 隐私与真实场景

网页完全本地处理，无追踪、远程字体、API 或 CDN；运行策略禁止联网请求。图片不上传。仅处理原图，不 AI 重绘、不识别身份。默认前景保留完整照片；裁切由用户决定。

导出不复制 EXIF/GPS。**去元数据不是匿名化**：人脸、姓名牌、屏幕、笔记仍可能泄露信息。公开展示前确认受访者授权。浏览器扩展和设备安全不在工具保护范围内。

## English quick start

Extract the repository ZIP and open **index.html** in desktop Chrome or Edge. No installation, account, AI assistant or server required. The interface is currently in Chinese. Select up to 100 photos, use checkboxes for group drag-and-drop, edit crops/rotation/brightness/contrast, preview and export GIF plus a JPEG overview. Processing stays in your browser. Unsaved edits are lost on closing the page.

## Optional AI skill and Python CLI

Install the complete folder into your agent skill directory, or ask an agent to use SKILL.md. Only the command-line version requires Python and requirements.txt:

```sh
python -m pip install -r requirements.txt
python scripts/journal.py photos inspection --inspect
python scripts/journal.py photos new-output --plan inspection/plan.json
```

Browser and CLI are separate implementations. Browser edits do not synchronize with plan.json. CLI IDs follow filename order and must appear exactly once; crops use normalized [left, top, right, bottom]. Existing CLI output directories are protected.

## Tests and public release

Python: `python scripts/test_journal.py`. Browser: install Playwright and Chromium, then `node tests/browser.cjs /path/to/100-synthetic-jpegs /path/to/test-output`. Optionally set BROWSER_PATH to an installed Chromium executable.

Browser tests cover multi-selection dragging, crop, rotation, undo, pairing, preview, GIF export, cancellation, narrow screens and no HTTP requests. Generated GIFs should also be decoded independently.

Upload this clean repository only. Do not add personal photos, journals, screenshots containing private images, or test outputs. MIT licensed. Third-party attribution: THIRD-PARTY-NOTICES.md and vendor/LICENSE.md.
