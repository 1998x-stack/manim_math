# 知识库与作品适配

仅在 manim_math 有 data/topics 时适用；独立复制 Skill 时沿用本包工作流，不依赖仓库服务。

用 `python tools/library.py inspect <ID>` 定位稳定知识点、source、curriculum、legacy_paths，以及独立 Scene/Artifact 注册表。Topic v2 只引用 scene_ids/artifact_ids，双向关联必须一致；candidate 和历史媒体不自动成为已审核作品。保留上海课程与两套六年级定位；先修为空表示未知，新增边双向一致且无环。

新作品位于 videos/<stage>/<track>/<ID>/<language>/<platform>；`scaffold <ID>` 只显示目录，`--write` 才创建一个版本。默认中文抖音，不批量创建占位作品；已有目录拒绝覆盖。填写生成的数学规格、分镜，执行本 Skill 适用的真实数学、运行时和视觉检查。

publication.json 是版本唯一生产状态。清单登记源码/真实类名、目录内产物及 SHA256；每项 pass 通过 evidence 文件哈希、method 和 inputs 哈希表绑定当前源码与最终成片。编辑输入后旧证据失效。published 需四项门禁 pass、唯一成片、审核记录、权利来源和日期；数据校验还会现场 ffprobe。静态校验不能代替证明、低清渲染、关键帧审看或音轨听审。

权威记录在 data/topics、data/scenes、data/artifacts，派生 CSV 不手改。完成后执行 `python tools/library.py views`、`catalog --write`、`check`、`python tools/build_site.py`。构建生成知识点稳定页面、旧画廊与已审核视频，不发布社交平台。

旧画廊兼容源在 data/legacy/gallery.json，assets/catalog.json 是派生输出。旧 ID/URL 原样保留，已审核新版本通过显式适配器加入；不恢复基于文件名的猜选。data/migrations 记录数据与工具迁移，不代表媒体实物已搬动。
