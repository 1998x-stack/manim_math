# 语义分类和迁移清单（不替换现有画廊）

- [`categories.json`](categories.json)：机器可读的分类值注册表；`docs/architecture/categories.md` 解释使用规则。分类值表示教学检索语义，不要求按标签逐层建物理文件夹。
- [`topic.example.json`](topic.example.json)：未来稳定作品 ID + Scene/媒体关联的示例，**不是现有 `assets/catalog.json` 的输入文件**，不表示所有旧作品已分类。
- [`documentation-moves.json`](documentation-moves.json)：本次整理的原路径与目标路径清单；旧位置保持跳转入口，原始内容在新路径。

现有画廊仍由 `assets/build_catalog.py` 生成 `assets/catalog.json`。不要把两个 JSON 结构混用；启用新 schema 之前先做旧 ID、新 ID、视频 URL 和课程数量的完整映射及前端兼容测试。

## 新知识库入口

现行新增权威记录与词表位于 `data/topics/` 和 `data/taxonomy.json`，契约位于 `schemas/`。本目录保留既有分类示例、Prompt 索引与文档迁移引用；不与新数据双向自动同步。见 [data/README.md](../data/README.md)。

旧画廊固定契约已收敛到 `data/legacy/gallery.json`；`assets/catalog.json` 由统一适配器生成。Topic v2 通过独立 Scene/Artifact 注册表维护双向关联；本目录不新增平行权威模型。
