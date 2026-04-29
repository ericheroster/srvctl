# srvctl - Linux 服务器运维辅助工具

CLI 工具开发框架：命令设计 → 核心实现 → 测试 → 文档 → 发布。

## 项目概述

- **名称**: srvctl
- **用途**: Linux 服务器运维辅助工具
- **功能**: 系统监控告警 + 日志分析 + 一键服务管理
- **语言**: Python

## 目录结构

```
srvctl/
├── .claude/
│   ├── agents/                 # 5 个 Agent 定义
│   │   ├── command-designer.md  # 命令设计师
│   │   ├── core-developer.md    # 核心开发者
│   │   ├── test-engineer.md     # 测试工程师
│   │   ├── docs-writer.md       # 文档工程师
│   │   └── release-engineer.md  # 发布工程师
│   ├── skills/                 # 扩展技能
│   │   ├── cli-tool-builder/    # 主编排技能
│   │   ├── arg-parser-generator/ # 参数解析生成
│   │   └── ux-linter/           # UX 检查
│   └── CLAUDE.md
├── _workspace/                 # 开发工作区
│   ├── 00_input.md             # 需求输入
│   ├── 01_command_design.md     # 命令设计
│   ├── 02_core_implementation.md # 核心实现
│   ├── 03_test_suite.md        # 测试套件
│   ├── 04_documentation.md      # 文档
│   ├── 05_release_config.md     # 发布配置
│   └── src/                    # 源代码
```

## 使用方法

触发 `/cli-tool-builder` 技能，或使用自然语言如"帮我构建一个 CLI 工具"。

## 输出

所有输出存储在 `_workspace/` 目录中。

## 5 个 Agent

| Agent | 职责 |
|-------|------|
| command-designer | 命令结构设计（子命令树、选项、UX） |
| core-developer | 核心实现（解析器、处理器、配置管理） |
| test-engineer | 测试（单元/集成/E2E，fixture 管理） |
| docs-writer | 文档（README、命令参考、教程） |
| release-engineer | 发布（构建、打包、CI/CD） |
