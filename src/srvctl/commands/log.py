"""srvctl log - 日志分析"""

import typer
import re
import subprocess
from pathlib import Path
from typing import Optional
from rich.console import Console
from rich.table import Table

log_app = typer.Typer(help="日志分析")
console = Console()


@log_app.command()
def search(
    pattern: str = typer.Argument(..., help="搜索模式"),
    file: str = typer.Option("/var/log/syslog", "--file", "-f", help="日志文件路径"),
    lines: int = typer.Option(100, "--lines", "-n", help="显示行数"),
    ignore_case: bool = typer.Option(False, "--ignore-case", "-i", help="忽略大小写"),
):
    """搜索日志文件"""
    flag = re.IGNORECASE if ignore_case else 0

    try:
        with open(file, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
    except PermissionError:
        console.print(f"[red]权限不足: 无法读取 {file}[/red]")
        raise typer.Exit(code=1)
    except FileNotFoundError:
        console.print(f"[red]文件不存在: {file}[/red]")
        raise typer.Exit(code=1)

    regex = re.compile(pattern, flag)
    matches = []
    for i, line in enumerate(content.split('\n'), 1):
        if regex.search(line):
            matches.append((i, line))
            if len(matches) >= lines:
                break

    if not matches:
        console.print(f"[yellow]未找到匹配 '{pattern}' 的内容[/yellow]")
        return

    table = Table(title=f"搜索结果: {pattern}")
    table.add_column("行号", style="yellow")
    table.add_column("内容", style="cyan")

    for line_num, line_content in matches:
        table.add_row(str(line_num), line_content[:200])

    console.print(table)
    console.print(f"\n[green]找到 {len(matches)} 条匹配记录[/green]")


@log_app.command()
def tail(
    file: str = typer.Option("/var/log/syslog", "--file", "-f", help="日志文件路径"),
    lines: int = typer.Option(20, "--lines", "-n", help="初始行数"),
    follow: bool = typer.Option(False, "--follow", help="实时跟踪"),
):
    """实时 tail 日志"""
    try:
        with open(file, 'r', encoding='utf-8', errors='ignore') as f:
            # Get last N lines
            all_lines = f.readlines()
            last_lines = all_lines[-lines:] if len(all_lines) > lines else all_lines

            for line in last_lines:
                console.print(line.rstrip())

            if follow:
                console.print("\n[yellow]实时跟踪中 (Ctrl+C 退出)...[/yellow]")
                f.seek(f.tell())
                while True:
                    line = f.readline()
                    if not line:
                        import time
                        time.sleep(0.5)
                    else:
                        console.print(line.rstrip())

    except PermissionError:
        console.print(f"[red]权限不足: 无法读取 {file}[/red]")
        raise typer.Exit(code=1)
    except FileNotFoundError:
        console.print(f"[red]文件不存在: {file}[/red]")
        raise typer.Exit(code=1)


@log_app.command()
def analyze(
    file: str = typer.Option("/var/log/syslog", "--file", "-f", help="日志文件路径"),
):
    """日志分析 - 检测异常模式"""
    try:
        with open(file, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except PermissionError:
        console.print(f"[red]权限不足: 无法读取 {file}[/red]")
        raise typer.Exit(code=1)
    except FileNotFoundError:
        console.print(f"[red]文件不存在: {file}[/red]")
        raise typer.Exit(code=1)

    # Pattern analysis
    error_count = 0
    warning_count = 0
    patterns = {
        "error": 0,
        "warning": 0,
        "failed": 0,
        "timeout": 0,
        "refused": 0,
    }

    for line in lines:
        line_lower = line.lower()
        for pattern in patterns:
            if pattern in line_lower:
                patterns[pattern] += 1
                if pattern == "error":
                    error_count += 1
                elif pattern == "warning":
                    warning_count += 1

    table = Table(title="日志分析结果")
    table.add_column("类型", style="cyan")
    table.add_column("数量", style="green")

    table.add_row("总行数", str(len(lines)))
    table.add_row("错误 (error)", str(patterns["error"]))
    table.add_row("警告 (warning)", str(patterns["warning"]))
    table.add_row("失败 (failed)", str(patterns["failed"]))
    table.add_row("超时 (timeout)", str(patterns["timeout"]))
    table.add_row("拒绝 (refused)", str(patterns["refused"]))

    console.print(table)

    if error_count > 10:
        console.print("[red]检测到大量错误，建议检查日志[/red]")
    elif error_count > 0:
        console.print("[yellow]检测到一些错误[/yellow]")
    else:
        console.print("[green]未检测到明显异常[/green]")
