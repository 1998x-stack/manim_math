# 知识库与视频生产入口

当前完整架构已收敛至[系统架构](architecture.md)，设计决策见 [ADR-0002](adr-0002-authority-and-delivery.md)。本页保留上一轮入口，避免维护两份相互冲突的现行设计。

- [权威数据与规范化注册表](../../data/README.md)
- [单作品视频目录和发布证据](../../videos/README.md)
- [脚本实现与稳定命令](../../scripts/README.md)
- [全仓库文件职责](../engineering/repository-map.md)

上一轮 `db84bfa` 引入的数据增量层已经升级：Topic v2 不再嵌入 Scene/媒体对象，旧画廊产物由显式清单生成，知识库与新作品纳入同一构建链。旧课程和媒体路径保持兼容；迁移日志不代表媒体实物已经搬动。
