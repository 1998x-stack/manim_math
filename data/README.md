# 数学动画知识库

参照 `math-notes` 的数据与作品分离：`topics/**/*.jsonl` 为本仓库新知识库的唯一编辑源；`views/` 为自动生成的 CSV（UTF-8 BOM）。历史课程目录仍是 Scene、Prompt、description 的原始资料；`assets/catalog.json` 仍是旧画廊发布契约，不与新库自动双向同步。

| 路径 | 角色 |
| --- | --- |
| `taxonomy.json` | 学段与领域机器键；未知分类保留 proposed |
| `topics/<stage>/<track>.jsonl` | 稳定 ID、描述、课程定位、来源、旧路径、Scene 候选、历史媒体引用 |
| `views/by-grade/`、`views/by-domain/` | 可重建导航视图；禁止手改 |
| `migrations/legacy-topics.json` | 固定 ID、旧画廊 ID、原路径与新作品目录对照；未移动历史文件 |
| `migrations/legacy-files.json` | 导入时完整 Git 文件树角色、权限、blob SHA；不是本机文件存在或媒体验收证明 |
| `import-report.json` | 一次性导入快照，不充当实时生产统计 |

本次复用固定 `math-notes@5f60b7c10d714e39ddf219bb686ffa17854179ce` 中源于 manim_math 的知识点 ID。描述来自该固定笔记库快照，保留其编辑来源与原 manim 上游来源；**并未将后续全部编辑增补或教材候选直接改作已确认动画课程**。`source.sha256` 是来源 JSONL 文件哈希，`row` 从 1 开始。无法唯一匹配的旧画廊条目使用独立 `LEGACY-<旧ID>`；不按同名合并。数学审核统一未审核，先修图暂不导入，空数组表示未知。Scene AST 发现仅为候选，历史画廊选择不等同真实 Scene/MP4 已审核配对。

一次性导入（仅适用于空 `data/topics/`，不作为日常更新）：

```bash
python scripts/library/import_legacy.py --notes-root ../math-notes --notes-ref 5f60b7c10d714e39ddf219bb686ffa17854179ce
python tools/library.py views
python tools/library.py check
```

日常校验不访问相邻仓库或网络。新增记录追加至对应分片；ID 永不重用。新先修边须双向一致且无环。新作品依据 `videos/README.md` 单个创建，发布状态只在各 `publication.json` 中维护。不要将“有旧视频路径”显示为审核通过或发布完成。
