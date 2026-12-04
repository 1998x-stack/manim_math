# 数学动画系统架构

当前系统以知识点数据与独立视频作品为输入，经校验生成知识库、画廊和可下载产物。详细决策与边界见 [ADR-0002](adr-0002-authority-and-delivery.md)；命令和目录见[文件地图](../engineering/repository-map.md)。

```mermaid
flowchart LR
    T["data/topics · Topic v2"] --> R[Repository 校验服务]
    S["data/scenes · Scene 注册表"] --> R
    A["data/artifacts · 历史媒体注册表"] --> R
    P["videos/.../publication.json + 审核证据"] --> R
    L["data/legacy/gallery.json"] --> R
    R --> V["data/views · 派生视图"]
    R --> G["兼容画廊适配器"]
    G --> C["assets/catalog.json"]
    R --> B[静态站点构建器]
    G --> B
    B --> O["_site · 知识库 + 画廊 + 已审核视频"]
```

## 权威边界

| 对象 | 唯一维护位置 | 关系与证据 |
| --- | --- | --- |
| Topic | `data/topics/<stage>/<track>.jsonl` | 共享稳定 ID、课程定位、数学域、来源、先修 DAG；引用 Scene/Artifact ID |
| Scene | `data/scenes/*.jsonl` | 独立 ID、源码与真实类名候选、双向 Topic 引用；candidate 不等于渲染通过 |
| 历史 Artifact | `data/artifacts/*.jsonl` | 独立 ID、路径、Git blob、类型、权利状态；不要求稀疏检出时读取媒体 |
| 新视频版本 | `videos/<stage>/<track>/<ID>/<language>/<platform>/publication.json` | 显式 Scene、目录内产物 SHA256、状态、审核证据与输入快照 |
| 原画廊 | `data/legacy/gallery.json` | 受固定迁移哈希保护的旧记录；旧 ID/路径/URL 不重算 |
| 分类词表 | `data/taxonomy.json` | 学段与数学域机器键；课程轴与数学轴分离 |

现有课程 `description.json`、`prompt.md`、分镜与源码仍是原始资料；新知识点记录保留固定来源和导入状态。两套体系不自动双向改写。`catalog/` 是早期词表、Prompt 索引、示例与迁移资料，不是第二套现行 Topic 权威源。

## 依赖与实现

`tools/library.py` → `scripts/library/cli.py` → Repository／领域模块。领域模块不解析命令行，不执行历史 Scene；只有 published 作品门禁调用 ffprobe。数学模型、Manim 编排、媒体后期和页面壳仍分别维护。

- `storage.py`：路径、重复 JSON 键、JSONL、schema 缓存、流式哈希与原子文件写入。
- `topics.py`、`registries.py`：身份、词表、关联、迭代式 DAG 校验。
- `publications.py`：文件完整性、证据与输入绑定、权利声明、媒体探测。
- `compatibility.py`、`gallery.py`：旧路径契约与生产画廊适配；没有视频模糊匹配。
- `generated.py`：生成物所有权、暂存、替换与失败回退。
- `views.py`、`site.py`：CSV、稳定知识点页与完整站点产物。
- `scaffold.py`：单作品草稿创建；`model.py` 为原 API 兼容导出。

两个自包含 Skill 的唯一维护源仍为 `skills/source/`，四套 Agent 镜像自动同步；独立复制 Skill 时不依赖本仓库数据服务。16 份历史只读审计实现已归 `scripts/audits/`，原 tools 命令与导入保持兼容。

## 已实现与尚未证明

当前元数据覆盖 675 个 Topic、582 个 Scene 候选、1,054 个历史媒体；这些计数不是完成视频数。实际生产进度从有效 publication 清单派生。新站点完整展示知识点，并只为真实通过门禁的版本提供视频。

本次没有把原视频重新编码、搬移或升级为已审核成片，没有重写课程数学，没有声称历史公开 URL 已逐一联网验证。已有 Scene 的真实运行仍按[工作流](../engineering/scene-workflow.md)与[质量门禁](../engineering/quality-gates.md)执行。
