# 仓库文件地图

| 分组 | 路径 | 职责与变更边界 |
| --- | --- | --- |
| 权威数据 | `data/topics/`、`data/scenes/`、`data/artifacts/`、`data/taxonomy.json` | 知识点、Scene 候选、历史媒体和词表；保持稳定 ID 和双向关联 |
| 数据契约 | `schemas/` | Topic v2、Scene、Artifact、publication 的 JSON Schema |
| 派生数据 | `data/views/` | 自动生成 CSV 和所有权清单，禁止手改；`tools/library.py views` 重建 |
| 迁移与旧契约 | `data/migrations/`、`data/legacy/`、`data/import-report.json` | 明确版本、逐文件前后哈希、旧 ID/URL；导入快照不作实时生产统计 |
| 新视频作品 | `videos/<stage>/<track>/<ID>/<language>/<platform>/` | 每版本独立数学规格、分镜、源码、审核证据、清单和视频产物；只创建选中版本 |
| 历史课程 | `小学/`、`初中/`、`高中/`、`external/` | 原 Prompt、description、分镜、Scene、视频；保留原路径，修改数学与素材须专项验收 |
| 历史输入与媒体 | `files/`、`videos/*.mp4`、课程就地媒体、独立专题媒体 | 原始资源；来源、权利和关联不明时明确待审，不凭名称删除 |
| 历史模型资料 | `catalog/` | 早期分类示例、文档迁移、Prompt 索引及 Scene 覆盖表；不与新权威记录双向自动同步 |
| 稳定 CLI | `tools/` | 数据、站点、技能同步、原渲染入口；旧 audit 命令保留兼容壳 |
| 实现 | `scripts/library/`、`scripts/audits/` | 数据与交付服务、只读审计实现；旧带写入修复脚本仍按原入口单独审查 |
| 页面壳 | `site/`、`assets/index.html` | 新知识库的静态模板/CSS/JS、旧画廊；不保存知识点正文 |
| 派生画廊 | `assets/catalog.json` | 固定旧记录＋明确已审核版本，由统一适配器生成 |
| 可发布构建 | `_site/` | 知识库、稳定知识点页、旧画廊与已审核作品的完整部署目录；不提交 |
| 构建工作区 | `.build/` | 生成或迁移试运行；不提交，不替代审核证据原件 |
| Skill 源 | `skills/source/` | 课程与视频两个自包含入口的唯一维护源 |
| Skill 镜像 | `.codex/`、`.opencode/`、`.pi/`、`.claude/skills/` | 通过 `tools/sync_skills.py` 同步完整包，不独立编辑 |
| 文档 | `docs/architecture/`、`curriculum/`、`math/`、`prompts/`、`engineering/`、`reviews/` | 当前设计、课程、数学、Prompt、工程、历史证据分开；根 README 为操作入口 |
| 测试与 CI | `tests/`、`tools/tests/`、`.github/workflows/` | 数据/迁移/领域回归、工具回归、真实浏览器、构建与发布 |
| 根 Shell | `install_manim.sh`、`concat_mp4.sh`、`find_finish_mp4.sh`、`clean_pycache.sh` | 历史环境安装、带写入后期、清单、清理；不能作整库默认流水线，本次不运行 |

新视频目录按 `input.json` → `math-spec.json` → `storyboard.md` → Scene → preview/render/final → `review.md`/evidence → `publication.json` 表达生产链，只有清单记录状态，不能从文件数量或 `_finish` 后缀推断完成。

`assets/build_catalog.py` 保留原函数供历史审计调用，CLI 已转向统一数据服务。站点构建不重新猜选某个目录中的第一个 Python 类或 MP4；历史文档中提到的扫描式生产链属于旧实现。详见[系统架构](../architecture/architecture.md)。
