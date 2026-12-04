# 权威知识库与注册表

`topics/`、`scenes/`、`artifacts/` 和 `taxonomy.json` 是现行元数据维护源。`views/`、`assets/catalog.json` 和 `_site/` 是派生物。课程目录仍保留原 Scene、Prompt、description 和历史媒体，不自动双向覆盖。

| 路径 | 契约 |
| --- | --- |
| `topics/<stage>/<track>.jsonl` | Topic v2：稳定 ID、描述、课程/数学分类、来源、双向依赖，引用 scene_ids/artifact_ids |
| `scenes/*.jsonl` | Scene 独立身份、源码/类名、关联状态与双向 Topic 引用 |
| `artifacts/*.jsonl` | 历史媒体独立身份、路径、类型、Git blob、权利状态与双向 Topic 引用 |
| `taxonomy.json` | 学段与领域注册表；未知课程定位不得猜填 |
| `views/by-grade/`、`views/by-domain/` | UTF-8 BOM CSV；带生成物所有权清单，事务式重建 |
| `legacy/gallery.json` | 原画廊 534 个记录的固定兼容源；迁移哈希保护，禁止重新扫描后覆盖 |
| `migrations/legacy-topics.json` | 旧 ID/路径与稳定 Topic、新作品目录的对应 |
| `migrations/legacy-files.json` | 导入时 5,606 个 Git 文件的角色、权限、blob；不是媒体存在/播放证明 |
| `migrations/normalize-v2.json` | v1→v2 逐文件前后哈希与恢复基线，未移动源码或媒体 |
| `migrations/tool-modules.json` | 审计实现迁往 scripts/audits 的对照，旧 tools 入口保留 |
| `import-report.json` | 一次性导入快照，不作实时生产统计 |

共有 675 个 Topic：661 个 ID 来自固定 `math-notes@5f60b7c10d714e39ddf219bb686ffa17854179ce` 中原本源于 manim_math 的记录，14 个旧画廊条目保留 `LEGACY-*` 待审身份。未自动接入笔记库后续全部编辑增补。描述保留笔记库固定版本编辑来源和原 manim 上游来源；`source.sha256` 是来源 JSONL 文件哈希，`row` 从 1 开始。两套六年级体系不合并。

注册了 582 个 Scene 候选与 1,054 个历史媒体。无 topic_ids 的记录表示尚未建立关联，不能按近似名称自动配对。ID 一经分配永久保留，不因路径或类名改变而重算。候选、未审核、unknown 权利状态均不等于错误，也不等于已验证。

日常命令无需相邻仓库或网络：

```bash
python tools/library.py inspect JUN-G07-S1-C09-001
python tools/library.py summary
python tools/library.py views
python tools/library.py catalog --write
python tools/library.py check
python tools/build_site.py
```

追加知识点后更新对应分片；新增 Scene/媒体同步双向引用。先修边须双向一致且无环，空表示未知。不得手改 CSV、派生画廊或 `_site` 页面。

`import_legacy.py` 是历史 v1 引导导入器；`tools/library.py migrate-v2` 可预览一次性规范化，加 `--write` 执行，仅接受全量 v1 且拒绝重复迁移。当前库已经 v2，日常禁止重跑导入/迁移覆盖编辑成果。迁移中断按日志与 Git 基线恢复，不能将它误作可反复同步的命令。详见 [ADR-0002](../docs/architecture/adr-0002-authority-and-delivery.md)。
