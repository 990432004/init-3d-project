# 三维项目初始化技能

`init-3d-project` 为数字孪生、三维可视化、模型制作和游戏项目建立目录、分模块设计文档、文档台账、迭代日志与 Git 基线。生成器和台账工具使用 Python 标准库。

## 安装到 Codex

把这句话发给 Codex 即可安装固定版本。

```text
请使用 $skill-installer 从 https://github.com/990432004/init-3d-project/tree/v0.1.0/skills/init-3d-project 安装这个技能。
```

也可以从 [v0.1.0 发布页](https://github.com/990432004/init-3d-project/releases/tag/v0.1.0) 下载 `init-3d-project-v0.1.0.zip`。将压缩包中的整个 `init-3d-project` 文件夹放入个人技能目录 `~/.codex/skills/`。如已设置 `CODEX_HOME`，使用其下的 `skills/`。安装后确认文件位于 `skills/init-3d-project/SKILL.md`。

## 使用

```text
用 $init-3d-project 初始化一个三维项目。我会提供项目根目录，功能模块是场景浏览和设备查看。
```

技能先确认根目录和技术栈。项目资料、文档、代码、模型、日志和成果分别进入六个编号目录。每个功能模块都有设计说明和索引，全项目共用一份文档总台账和一份版本日志。

## 直接运行脚本

在仓库根目录使用 Python 3.8 或更高版本运行。默认的本地仓库初始化需要支持 `git init -b` 的 Git。需要仅生成文件或沿用上级仓库时可传 `--no-git`。

```sh
python3 skills/init-3d-project/scripts/init_project.py "/你的项目根目录" \
  --name "设备运维" --module "场景浏览" --module "设备查看"
```

进入生成的项目后，运行以下命令核对文档台账与索引。新增文档时使用 `--write` 刷新登记。

```sh
python3 02-代码/工具/文档索引.py --check
```

已有内容的项目可让 Codex 按技能说明增量补齐。[技能说明](skills/init-3d-project/SKILL.md)
