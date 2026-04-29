# srvctl

> Linux 服务器运维辅助工具

## 安装

```bash
pip install srvctl
```

## 快速开始

```bash
# 系统健康检查
srvctl health

# CPU 监控
srvctl monitor cpu

# 内存监控
srvctl monitor mem

# 搜索日志
srvctl log search "error" -f /var/log/syslog

# 服务状态
srvctl service status nginx
```

## 功能

### 系统监控 (monitor)

| 命令 | 描述 |
|------|------|
| `srvctl monitor cpu` | CPU 使用率 |
| `srvctl monitor mem` | 内存使用 |
| `srvctl monitor disk` | 磁盘空间 |
| `srvctl monitor net` | 网络 I/O |
| `srvctl monitor proc` | 进程监控 |
| `srvctl monitor overview` | 监控概览 |

### 日志分析 (log)

| 命令 | 描述 |
|------|------|
| `srvctl log search <pattern>` | 搜索日志 |
| `srvctl log tail -f <file>` | 实时 tail |
| `srvctl log analyze` | 日志分析 |

### 服务管理 (service)

| 命令 | 描述 |
|------|------|
| `srvctl service start <name>` | 启动服务 |
| `srvctl service stop <name>` | 停止服务 |
| `srvctl service restart <name>` | 重启服务 |
| `srvctl service status <name>` | 服务状态 |
| `srvctl service list` | 服务列表 |

### 健康检查 (health)

```bash
srvctl health
srvctl health --json
```

## 全局选项

| 选项 | 描述 |
|------|------|
| `-v, --verbose` | 详细输出 |
| `-q, --quiet` | 静默模式 |
| `-j, --json` | JSON 输出 |
| `--no-color` | 禁用颜色 |

## 开发

```bash
# 安装开发依赖
pip install -e ".[dev]"

# 运行测试
pytest

# 代码覆盖率
pytest --cov=srvctl
```

## 依赖

- typer >= 0.9.0
- psutil >= 5.9.0
- rich >= 13.0.0
