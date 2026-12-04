# 知识库与作品适配

仅在 manim_math 中存在 `data/topics/` 时使用本约定；独立复制 Skill 时沿用自身输入输出。

先按稳定知识点 ID 查权威 JSONL，读取 source、curriculum、legacy_paths 和 scene_candidates。候选不自动成为权威 Scene；检查数学条件和原课资料，保留上海课程定位。`data/views/` 为派生视图，使用 `python tools/library.py views`，不手改 CSV。新增记录保留跨库 ID 和可追溯来源；先修为空表示未知，新增边须双向一致且无环。

新作品使用 `videos/<stage>/<track>/<ID>/<language>/<platform>/`，中文抖音为默认。`python tools/library.py scaffold <ID>` 查看目录，`--write` 创建选中版本的 draft；已有目录拒绝覆盖，不批量铺设空作品。

`publication.json` 是该版本的唯一生产状态，显式登记 Scene 源码/类、目录内产物及 SHA256、数学/渲染/视觉/媒体检查与 review.md。只有实际通过四项门禁且有审核证据、最终视频与日期才可 published。`python tools/library.py check` 检查结构、哈希、视图和旧索引兼容，不代替数学证明、真实渲染、关键帧或音轨审核。

历史课程/视频原路径、`assets/catalog.json` 及旧 ID 保留；`data/migrations/` 为兼容对照，不表示历史媒体已经搬动。新作品暂不由旧画廊自动扫描，上线须另行显式适配和验证。
