# 生产和数据脚本

`tools/` 是稳定命令入口；`scripts/` 存放可复用实现及受控迁移，不批量移动旧工具，避免破坏 CI、Skill 自包含性和历史调用。

| 位置 | 职责 |
| --- | --- |
| `library/model.py` | 权威数据校验、派生视图、Scene 候选、视频清单审核 |
| `library/import_legacy.py` | 从固定 math-notes Git 版本一次性导入；目标非空即拒绝覆盖 |
| `requirements.txt` | 数据契约校验依赖；Manim 渲染依赖单独准备 |
| `../tools/` | 原课程审计、修复、技能同步、渲染工具及稳定 CLI |
| `../skills/source/*/scripts/` | 随 Skill 独立分发的脚本，仍由 Skill 自身维护 |

日常：`python tools/library.py check`。追加知识点后运行 `python tools/library.py views`，再 `check`。脚本不执行媒体重编码、删除或社交发布。一次性导入命令及固定版本见 `data/README.md`。

历史根目录 Shell 为兼容入口；`install_manim.sh` 是环境安装，`concat_mp4.sh` 是带写入的后期批处理，`find_finish_mp4.sh` 是清单，`clean_pycache.sh` 是清理。此次均不运行、不移动；新自动化使用明确输入输出，不递归处理整库视频。
