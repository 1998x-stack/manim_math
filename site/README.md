# 静态知识库页面壳

`page.html`、`library.css`、`library.js` 只负责页面结构、样式和筛选交互；知识点正文、关联与生产状态来自 `data/` 和已校验 publication，不手工维护 HTML 内容。

`python tools/build_site.py` 生成 `_site/`：根目录保留历史画廊，`library/index.html` 是新知识库，`topics/<ID>/index.html` 为稳定知识点入口。新增资源无 CDN 依赖，默认系统中文字体；所有内部路径适配 GitHub Pages 项目子路径。

`python tests/browser_library_smoke.py --site _site` 启动临时本地 HTTP 服务，在 `/manim_math/` 前缀验证搜索、学段/领域筛选、空结果、稳定链接、键盘焦点及 390px 布局。浏览器依赖见 `tests/requirements-browser.txt`，安装后执行 `python -m playwright install chromium`。这项浏览器验收不检查教学视频的数学和关键帧。
