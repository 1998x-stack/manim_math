# 实现包与命令入口

`tools/` 提供稳定 CLI 和兼容模块；`scripts/` 放实际实现。根 Shell 的安装、媒体批处理和清理行为不纳入默认流水线。

| 实现 | 职责 |
| --- | --- |
| `library/storage.py` | 严格 JSON/JSONL、schema、路径、哈希和原子文件写入 |
| `library/topics.py`、`registries.py` | Topic、Scene、Artifact、词表、双向关系和迭代 DAG |
| `library/publications.py` | 版本清单、证据与输入绑定、权利声明、ffprobe |
| `library/repository.py` | 一次加载权威数据，组合门禁和真实进度 |
| `library/compatibility.py`、`gallery.py` | 原画廊兼容与显式发布版本适配 |
| `library/generated.py` | 生成目录所有权、暂存替换和失败回退 |
| `library/views.py`、`site.py` | CSV、稳定知识点页面、完整静态交付 |
| `library/scaffold.py` | 带锁创建一个选中作品的草稿 |
| `library/cli.py` | 参数、只读预览和显式写入调度 |
| `library/model.py` | 上一版 API 的兼容导出，不再承载业务 |
| `library/import_legacy.py`、`migrate_v2.py` | 历史 v1 导入和一次性规范化，不作日常同步 |
| `audits/` | 16 份只读课程/源码审计实现；旧 tools 命令与导入保留 |
| `requirements.txt` | JSON Schema 校验依赖；渲染依赖单独准备 |

Skill 的 `skills/source/*/scripts/` 仍随技能独立分发，不通过导入本包取得自包含能力。审计实现的迁移清单在 `data/migrations/tool-modules.json`；CI 的触发器和稀疏检出同步更新。旧修复脚本带写入，不与只读审计混淆。

```bash
python tools/library.py --help
python tools/library.py check --json
python tools/library.py inspect JUN-G07-S1-C09-001
python tools/library.py catalog           # 预览
python tools/library.py catalog --write   # 写派生画廊
python tools/library.py build             # _site，不编辑源数据
python tools/audit_grade7.py --help        # 旧入口继续工作
```
