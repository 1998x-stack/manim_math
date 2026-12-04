# 深度架构重构验收 · 2026-12-04

基线 `db84bfa`，继续在独立 `manim_math-architecture` 工作树实施，未改动原工作区的暂存内容。

## 交付

- Topic v2 与独立 Scene/Artifact 注册表；675 / 582 / 1,054 条记录。规范化日志含逐文件前后哈希，知识点来源、数学文字、稳定 ID 不变。
- 领域服务拆分，model API 兼容；严格 JSON、迭代 DAG、双向关联、生成目录所有权与替换回退。
- 16 份只读审计实现迁入 scripts/audits，旧 tools CLI/import 保留；根路径和包内导入适配，相关 CI 触发和稀疏检出同步。
- 画廊 CLI 改读固定旧契约与有效 publication；534 个旧记录、ID/媒体路径及完整 catalog 字节不变。历史扫描 helper 仍可供审计导入，但不作生产来源。
- 每个 pass 绑定证据/源码/成片哈希；published 加验权利、唯一 final、日期、审核记录、真实 ffprobe。新作品 scaffold 仅创建选中版本的真实待填写输入。
- 完整 _site 构建：682 个交付文件，675 个稳定知识点页、知识库、兼容画廊。搜索、学段/领域、空状态、版本与真实进度，无新增外部页面资源依赖。当前零个有效 publication，不伪造完成视频。
- 修复原渲染工具在 macOS /var 与 /private/var 别名下的根路径判定，并支持合法中文 Scene 标识符。

## 实际验证

Python 3.12 独立 `/tmp/manim-architecture-venv`，沿用 `numpy==1.26.4` 与 scripts/requirements.txt；浏览器使用本机已有 Playwright 1.60.0/Chromium。

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
python -m unittest discover -s tools/tests -p 'test_*.py' -v
python tools/library.py check --json
python tools/sync_skills.py --check
python tools/check_repository.py
python tools/prompt_suite.py check --root .
python assets/build_catalog.py
python tools/legacy_contract.py --expect-count 534
python tools/build_site.py
python tests/browser_library_smoke.py --site _site --screenshots /tmp/manim-library-review
git diff --check
```

结果：216 项仓库测试、85 项工具测试通过，合计 301 项；522 个课程源及 1,566 个平台 Prompt、四套 Skill 镜像、结构与旧画廊契约通过。旧 catalog SHA256 仍为 `c83d08c1c2d78acc5cb721814fcbda89810f9ebc8a6cd7d8f5e11e1a2f9cfd0b`。Skill Creator 的 quick_validate 对两个入口均通过；所有 workflow YAML 解析与工具迁移实现哈希核对通过。

浏览器真实 HTTP 服务使用 `/manim_math/` 项目子路径，检查标题/ID 搜索、学段/领域组合、空结果、稳定知识点跳转、无成片状态、Tab 跳转、390px 无横向溢出及根历史画廊初始化；无页面 JavaScript 错误。已查看桌面和手机截图并调整手机筛选与统计排布。

新测试覆盖重复键/身份、长 DAG、非互惠/悬空关联、已登记生成文件淘汰、未知文件保留、替换安装失败回退、草稿无假 Scene/视频、输入修改证据过期、权利与证据缺失、完整站点链接/统计、HTML 转义、禁止覆盖源目录、重复迁移拒绝、中文 Scene。真实 ffmpeg/ffprobe 只用于临时黑帧媒体夹具，另验证伪 MP4 被拒绝；不是教学场景渲染。发布打包测试对媒体探测使用明确 mock，只验证文件复制和旧记录保留。

全工具测试首轮发现原 build_video 的 macOS 根别名问题（4 项失败），修复后 85 项通过。没有隐瞒初轮失败或以 mock 宣称真实视频已制作。

未执行：历史视频播放/音轨/许可的全量审核、教学 Scene 的 Manim 预览和正式渲染、历史 URL HTTP 全量验证、线上 Pages 验收、社交发布。此轮没有移动或重编码原媒体，没有修改课程数学。数据规范化恢复与实物迁移边界见 ADR-0002。

推送后 CI 的数据、结构、216 项根测试和站点构建通过，但浏览器安装因 ubuntu-latest 已变为 Playwright 1.60.0 不支持的 Ubuntu 26.04 而失败。浏览器验收工作流改固定 ubuntu-24.04，避免浮动 runner 改变运行契约；后续结果以实际 Actions 运行记录为准。
