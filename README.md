# manim_math · 中文数学动画知识库与生产系统

以独立知识点为最小教学单元，把课程事实、数学规格、Manim Scene、审核证据和视频作品分别管理，再从权威数据构建知识库与兼容画廊。设计对齐相邻 math-notes：共享稳定 ID、JSONL 分片、派生视图、单知识点作品与真实生产状态。

现有登记：**675 个知识点、582 个 Scene 候选、1,054 个历史媒体条目**；534 个旧画廊 ID 和原媒体 URL 保留。661 个知识点 ID 复用固定 math-notes 来源，14 个旧画廊条目独立待审。登记数不等于通过审核的视频数；实际进度从 publication 清单派生。

## 快速开始

基础校验与构建建议 Python 3.12；无需 Manim，也不依赖相邻仓库或网络下载内容。

```bash
python -m pip install -r scripts/requirements.txt
python tools/library.py check
python tools/library.py summary
python tools/library.py inspect JUN-G07-S1-C09-001
python tools/build_site.py
python -m http.server 8000 --directory _site
```

访问 `http://localhost:8000/library/index.html` 查看知识库；根目录保留历史画廊；知识点稳定入口为 `topics/<ID>/index.html`。新站点只为符合证据门禁的独立版本提供视频与下载，没有成片就明确显示待制作/待审核。

## 仓库职责

```text
data/
  topics/<stage>/<track>.jsonl   # Topic v2：课程、数学域、来源、稳定 ID
  scenes/*.jsonl                # Scene 独立注册表，显式源码/类名候选
  artifacts/*.jsonl             # 历史媒体、Git blob、权利和关联状态
  taxonomy.json                 # 学段与领域词表
  legacy/gallery.json           # 原画廊的固定兼容源
  views/                        # 自动生成的年级/领域 CSV 与所有权清单
  migrations/                   # ID/路径映射、规范化与工具迁移日志
schemas/                        # Topic、Scene、Artifact、publication 契约
videos/<stage>/<track>/<ID>/<language>/<platform>/
  publication.json              # 此版本的唯一生产状态与证据绑定
  input.json / math-spec.json   # 作品输入与数学规格
  storyboard.md / review.md     # 分镜与实际审核记录
  preview/ render/ final/       # 按阶段归类的媒体产物
scripts/library/                # 数据、作品、兼容、视图和站点领域服务
scripts/audits/                 # 16 份只读课程/源码审计实现
tools/                          # 稳定 CLI、原审计兼容入口与渲染工具
site/                           # 知识库页面模板、CSS、JS
assets/                         # 历史画廊壳和派生 catalog.json
skills/source/                  # 两个自包含 Skill 的唯一维护源
.codex/ .opencode/ .pi/ .claude/skills/  # 四套完整包镜像
docs/                           # 架构、课程、数学、Prompt、工程、历史审阅
tests/ tools/tests/             # 领域、迁移、生产工具与浏览器回归
_site/                          # 可复现完整站点，忽略、不提交
```

历史 `小学/`、`初中/`、`高中/`、`external/`、`files/`、`videos/*.mp4` 仍保留原资料和媒体路径。`catalog/` 保留早期分类示例、Prompt 索引和迁移资料，不是第二套 Topic 权威源。根 Shell 的安装、媒体批处理和清理行为不属于默认构建流水线。

## 单知识点生产

```bash
# 先检查原题、课程定位、源码与媒体候选
python tools/library.py inspect JUN-G07-S1-C09-001
# 默认只显示目标目录；--write 才创建所选中文抖音版本的 draft
python tools/library.py scaffold JUN-G07-S1-C09-001 --write
```

按[两个 Skill](skills/README.md)选择课程数学/分镜或 Scene/视频工作流。脚手架不生成假证明、Scene 或视频。先核对数学条件、来源与反例，再写分镜与实现；中文解释放在 `Text` 等对象中，保持 9:16 和水印约束。使用真实低清渲染、代表帧和媒体检查取得证据后再制作成片。具体步骤见[工作流](docs/engineering/scene-workflow.md)、[视频目录与清单](videos/README.md)。

每项 pass 需要 evidence 文件及输入哈希；源码或成片修改会使旧证据失效。published 要求四项门禁、唯一成片、审核记录、日期、权利来源和现场 ffprobe。程序不能代替数学证明、画面审看和音轨听审。

## 数据维护与交付

```bash
python tools/library.py views                # 事务式重建派生视图
python tools/library.py catalog              # 只读预览画廊写入
python tools/library.py catalog --write      # 固定旧记录 + 已审核新版本
python tools/library.py check --json
python tools/build_site.py                   # 校验后构建完整 _site
```

不手改 CSV、派生画廊或知识点 HTML。生成目录只替换所有权清单中的文件；未知用户文件、符号链接或安装失败会阻止替换并保留旧输出。构建不编辑权威数据、不修改原媒体、不执行社交发布。GitHub Pages 工作流消费同一校验和构建服务。

## 验证

```bash
python tools/sync_skills.py --check
python tools/check_repository.py
python -m unittest discover -s tests -p 'test_*.py' -v
python -m unittest discover -s tools/tests -p 'test_*.py' -v
# 浏览器烟测（先构建；另需安装 playwright 和 chromium）
python tests/browser_library_smoke.py --site _site
```

根测试中部分课内数学回归另需 NumPy；与 CI 对齐可使用 `numpy==1.26.4`。浏览器依赖见 [tests/requirements-browser.txt](tests/requirements-browser.txt)。真实 Manim 制作另需 Manim Community、FFmpeg、LaTeX、中文字体及目标场景依赖；静态检查通过不表示 Scene 已渲染。

详细入口：[系统架构](docs/architecture/architecture.md) · [设计决策与回退](docs/architecture/adr-0002-authority-and-delivery.md) · [数据契约](data/README.md) · [文件地图](docs/engineering/repository-map.md) · [脚本实现](scripts/README.md) · [文档总目录](docs/README.md)。
