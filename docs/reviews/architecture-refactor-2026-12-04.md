# math-notes 架构对齐验收记录 · 2026-12-04

基线：`origin/main@313f1c0b2265640651795ec4ea65b91886c6ffb3`。原工作区 main 有暂存改动，`git pull --ff-only origin main` 因 `validate-architecture.yml` 会被覆盖而拒绝。没有 stash、覆盖或提交原工作区；改造位于独立分支 `refactor/math-library-architecture`、相邻工作树 `manim_math-architecture`，该工作树再次 pull 返回 Already up to date。

新工作树检出文本，不检出历史 MP4/MP3/PDF、图片和历史 .skill 包。导入清单基于完整 Git 文件树，不代表所有媒体在本机存在。固定数学笔记来源为 `5f60b7c10d714e39ddf219bb686ffa17854179ce`，日常验证不依赖相邻仓库。

结果：675 条权威记录，661 个共享知识点 ID，14 个独立旧画廊待审条目；534 个旧画廊 ID 原样映射，5,606 个基线跟踪文件完成角色分类；历史媒体 1,054 项仅登记 Git blob 与角色，未验收内容。没有变更旧课程源码、旧画廊 JSON 或媒体内容。

实际执行：

```bash
python3 scripts/library/import_legacy.py --notes-root ../math-notes --notes-ref 5f60b7c10d714e39ddf219bb686ffa17854179ce
python3 tools/library.py views
python3 tools/sync_skills.py
python3 tools/legacy_contract.py --expect-count 534
python3 tools/audit_catalog.py --skip-file-check
python3 tools/prompt_suite.py check --root .
```

以上通过。旧契约哈希 `c83d08c1c2d78acc5cb721814fcbda89810f9ebc8a6cd7d8f5e11e1a2f9cfd0b`；Prompt 核对 522 个源、1,566 个平台模板。

系统 Python 3.9 的全套 unittest 首轮失败：旧画廊代码使用 Python 3.10+ 类型联合语法，另发现新校验器累积报告问题并修复。随后使用与 CI 一致的 Python 3.12，在仓库外 `/tmp/manim-architecture-venv` 安装 `numpy==1.26.4` 与 `scripts/requirements.txt`，执行：

```bash
/tmp/manim-architecture-venv/bin/python -m unittest discover -s tests -p 'test_*.py' -v
/tmp/manim-architecture-venv/bin/python tools/library.py check
/tmp/manim-architecture-venv/bin/python tools/sync_skills.py --check
/tmp/manim-architecture-venv/bin/python tools/check_repository.py
/tmp/manim-architecture-venv/bin/python tools/library.py scaffold JUN-G07-S1-C09-001
git diff --check
```

最终 199 项测试通过，包含 10 项新库回归；数据/依赖 DAG/视图/发布清单/旧契约/四套 Skill 镜像检查通过。脚手架 dry run 返回 `videos/junior/g07/JUN-G07-S1-C09-001/zh-CN/douyin`；没有在实际作品库生成空视频。真实写入、拒绝覆盖、路径与符号链接越界、缺失审核证据及哈希不符由临时目录测试覆盖。

未执行：Manim 低清或正式渲染、视频关键帧审核、ffprobe、公开 URL HTTP 验证、Pages 发布、社交发布。此次不修改任何 Scene 或视频；published 清单的结构通过也不能替代上述检查。
