# 单知识点视频作品

新作品使用 `videos/<stage>/<track>/<topic-id>/<language>/<platform>/`。track 为 `g01`…`g12`、`a-level`、`exploration` 等；语言 `zh-CN` / `en`，平台 `douyin` / `xiaohongshu` / `wechat`。默认中文抖音，与本仓库竖屏视频用途一致。只创建本次选中的知识点及版本，不批量生成空目录或视频。

```text
videos/junior/g07/JUN-G07-S1-C09-001/zh-CN/douyin/
  publication.json       # 唯一生产状态：draft / reviewing / published
  math-spec.json         # 数学前提、结论、反例与证据（创作时补充）
  storyboard.md          # 分镜（创作时补充）
  scene.py               # 新作品源码；也可在清单中明确引用旧 Scene
  review.md              # 数学、低清渲染、关键帧与媒体验收记录
  preview/               # 低清预览与代表帧
  render/                # 原始渲染
  final/                 # 后期成片、字幕和封面
```

查看目标目录和创建单个 draft：

```bash
python tools/library.py scaffold JUN-G07-S1-C09-001
python tools/library.py scaffold JUN-G07-S1-C09-001 --write
python tools/library.py check
```

已有目录拒绝覆盖。脚手架只写 draft 清单和未审核说明；没有执行渲染。Manim 中间 `media/` 与 MP4 仍受现有忽略规则管理，需按已有媒体存储流程显式纳管，不能将 Git 忽略误作已上传。

`publication.json` 的 Scene 必须显式填写源码与真实类名；产物路径相对仓库根，必须位于该版本目录内并匹配 SHA256。published 要求 final 产物、真实 Scene、四项检查 pass、日期与非空 review 证据；结构校验不能替代人工数学与关键帧审核。发布到画廊和社交平台是独立动作，本工具不执行。

历史 `videos/*.mp4`、课程就地视频、`external/` 和 `files/` 不搬动、不重编码；新数据通过 legacy_paths/artifacts 引用。旧 URL 继续由旧画廊消费。要迁移实物，先按 `data/migrations/` 建立每个资源的显式移动表、URL 兼容与回退，并实际预览验收。
