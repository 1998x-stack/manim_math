# 知识库与视频生产架构

本实现对齐相邻 math-notes 的设计原则：稳定知识点身份、按学段分片的权威 JSONL、可重建视图、独立作品清单与审核证据。数学笔记与数学视频共享知识点 ID；不将笔记的 PNG/平台产物直接视为视频，不从“文件存在”推导“已审核发布”。本页描述已实现的增量层；旧 phase-2 文档中的未实现目标不自动升级为事实。

## 文件职责

```text
data/topics/<stage>/<track>.jsonl       权威知识点，复用笔记库原始 661 个 ID
     taxonomy.json                     学段与领域
     views/by-{grade,domain}/           派生 CSV
     migrations/                       原文件分类、旧 ID/路径与新作品目录对照
     import-report.json                固定版本导入快照
schemas/{topic,publication}.schema.json 机器契约
videos/<stage>/<track>/<ID>/<lang>/<platform>/
     publication.json                  此作品版本的唯一生产状态
     scene.py / math-spec.json         按需创作
     storyboard.md / review.md         分镜、真实审核记录
     preview/ render/ final/           按阶段归类的视频产物
scripts/library/                       导入、数据与作品校验实现
tools/library.py                       check / views / scaffold 稳定命令
skills/source/                         两个自包含 Skill 的唯一源
.codex/ .opencode/ .pi/ .claude/skills/ 自动镜像
docs/                                 架构、课程、数学、Prompt、工程、历史审阅
```

| 事实 | 权威入口 | 更新方式 |
| --- | --- | --- |
| 知识点描述、课程定位、跨库 ID | `data/topics/` | 按独立知识点编辑并保留来源 |
| 数学领域词表 | `data/taxonomy.json` | 显式注册机器键 |
| 新作品版本与审核状态 | 各 `publication.json` | 真实检查后逐项更新 |
| 旧 Scene、原描述与 Prompt | 原课程目录、`external/` | 保留历史路径与教学目标；修改后审查新数据是否需同步 |
| 旧画廊 ID、源码、视频 URL | `assets/catalog.json` | 原画廊构建链；新数据不覆盖 |
| 历史分类示例和设计快照 | `catalog/` | 保留兼容引用，新生产数据进入 `data/` |
| 全库现行文件类型 | `tools/inventory_repository.py` | 只读扫描；不同于固定迁移快照 |

## 身份与来源

导入来源固定为 math-notes 的 Git 版本，逐行记录来源路径、行号和文件哈希，同时保留原 manim 来源。只接入源于本仓库的 661 条原始记录；原笔记库后续独立编辑增补不自动改变动画课程范围。14 个无法唯一对应的画廊条目单独登记 `LEGACY-*`，维持 534 个旧 ID 全覆盖。未知年级不强行归入高中；相邻仓库两套六年级保持区分。

Scene 候选通过 AST 获取，不执行历史源码，不自动选第一个类。旧视频仅记录历史引用关系，不凭后缀认定已完成；没有完整媒体检出也可以校验 Git 文件树与旧画廊兼容性，但不得宣称视频存在或可播放。

## 生产与发布

`scaffold <ID>` 默认只显示目录，加 `--write` 才创建一个 draft。数据层和脚手架不要求渲染环境；真正制作仍按视频 Skill 执行数学测试、低清渲染、关键帧审核和 ffprobe。published 清单必须有 Scene、目录内的最终产物及哈希、四项 pass、审核证据和日期。校验器验证证据字段与文件完整性，不能证明审核者的数学判断或音轨评价。

新 `videos/` 暂不加入旧画廊自动扫描，避免路径哈希生成新的旧 ID、混淆多语言版本或覆盖旧链接。新作品进入旧画廊前须实现显式适配、部署触发与页面联调；此次无新视频、无线上发布。原扫描器和 Pages workflow 保持既有职责。当前新增 CI 只做新数据、视图、兼容和作品清单校验。

## 实物迁移与回退

此次不搬动既有 Scene、视频、音乐、PDF、历史 Skill 压缩包和 Shell。`legacy-topics.json` 指向的是新生产目录，`existing_files_moved=false`，不是已完成搬运的声明。这样既能立刻按新体系生产，也不破坏公开 URL 或相对资源引用。

后续迁移按单知识点实施：先补齐 Scene/媒体明确关联和许可，再列逐文件 old→new、生成媒体校验、准备 URL 兼容、修复素材引用、低清渲染和代表帧，最后原子更新索引与映射。回退恢复对应单批提交及其索引。当前增量层可整体回退，不重写旧课程或媒体历史。
