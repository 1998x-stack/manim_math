# 单知识点视频作品

新作品：`videos/<stage>/<track>/<topic-id>/<language>/<platform>/`。语言为 `zh-CN` / `en`，平台为 `douyin` / `xiaohongshu` / `wechat`；默认中文抖音。一次只创建选中的知识点及版本，不批量铺空目录。

```text
videos/junior/g07/JUN-G07-S1-C09-001/zh-CN/douyin/
  publication.json   # 唯一生产状态：draft / reviewing / published
  input.json         # 本次输入与来源快照，不是另一套权威知识库
  math-spec.json     # 数学前提、结论、证明/来源与反例
  storyboard.md      # 镜头、对象生命周期、字幕、检查点
  scene.py           # 创作时编写；可在清单中显式引用原 Scene
  review.md          # 数学与视觉审核记录
  evidence/          # 实际日志、关键帧、ffprobe 等证据
  preview/ render/ final/  # 低清预览、原始渲染、后期产物
```

```bash
python tools/library.py inspect JUN-G07-S1-C09-001
python tools/library.py scaffold JUN-G07-S1-C09-001
python tools/library.py scaffold JUN-G07-S1-C09-001 --write
```

脚手架仅事务式创建前五个输入/说明文件，全部检查 not_run；不生成假 Scene、证明、截图或视频，已有目录拒绝覆盖。真实创作按两个 Skill 和[场景工作流](../docs/engineering/scene-workflow.md)执行。

## 清单与证据

Scene 显式填写 `source` 与 `class`；产物填写 `role`、仓库相对 `path`、SHA256，且在当前版本目录内。每个 pass 检查必须有 `evidence.<gate>`：

```json
{
  "path": "videos/.../evidence/visual-review.md",
  "sha256": "<证据文件的64位SHA256>",
  "method": "审看的具体帧位置、设备尺寸、问题与修正说明",
  "inputs": {
    "videos/.../scene.py": "<当前源码SHA256>",
    "videos/.../final/video.mp4": "<当前最终视频SHA256>"
  }
}
```

上例路径与哈希是格式说明，不能直接作为通过证据。inputs 至少覆盖清单中的全部源码与最终视频；额外登记的数学规格、素材等输入也会逐个核对。源码、媒体或证据修改后，旧 pass 将失效，须重新执行适用检查并更新输入快照。

published 要求真实 Scene、唯一 final、math/render/visual/media 四项 pass、非空审核文档、带时区日期和非 unknown 的权利来源。校验现场执行 ffprobe，拒绝不可解析、非正时长或非 9:16 视频。机器不能代替数学证明、关键帧审看或音轨听审。

完成后运行 `python tools/library.py catalog --write`、`python tools/library.py check`、`python tools/build_site.py`。站点只复制通过门禁的作品文件，并提供独立版本视频和下载；草稿不公开产物。发布至社交平台不在构建命令的授权范围内。

旧课程就地视频、`videos/*.mp4`、音乐与 PDF 保留原位，通过历史注册表与旧画廊引用，不重新编码或升级状态。MP4 仍受既有 Git 忽略规则管理，须按媒体纳管流程显式提交/存储；忽略不代表已经上传。
