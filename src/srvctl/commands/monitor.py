"""srvctl monitor - 系统监控"""

import typer
import psutil
from rich.console import Console
from rich.table import Table

monitor_app = typer.Typer(help="系统监控")
console = Console()


@monitor_app.command()
def cpu(
    per_core: bool = typer.Option(False, "--per-core", "-p", help="按核心显示"),
    top: int = typer.Option(10, "--top", "-t", help="显示 top N 进程"),
):
    """CPU 使用率监控"""
    cpu_percent = psutil.cpu_percent(interval=1, percpu=per_core)
    cpu_count = psutil.cpu_count()

    table = Table(title="CPU 使用率")
    table.add_column("指标", style="cyan")
    table.add_column("值", style="green")

    if per_core:
        for i, pct in enumerate(cpu_percent):
            table.add_row(f"核心 {i}", f"{pct:.1f}%")
        table.add_row("平均", f"{sum(cpu_percent)/len(cpu_percent):.1f}%")
    else:
        table.add_row("总使用率", f"{cpu_percent:.1f}%")
        table.add_row("核心数", str(cpu_count))

    console.print(table)

    # Top processes
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent']):
        try:
            processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    processes.sort(key=lambda x: x.get('cpu_percent') or 0, reverse=True)

    proc_table = Table(title=f"Top {top} CPU 进程")
    proc_table.add_column("PID", style="yellow")
    proc_table.add_column("名称", style="cyan")
    proc_table.add_column("CPU%", style="green")

    for p in processes[:top]:
        proc_table.add_row(
            str(p['pid']),
            p['name'][:30],
            f"{p.get('cpu_percent') or 0:.1f}%"
        )

    console.print(proc_table)


@monitor_app.command()
def mem(
    threshold: int = typer.Option(80, "--threshold", "-t", help="告警阈值"),
):
    """内存使用监控"""
    mem = psutil.virtual_memory()

    table = Table(title="内存使用情况")
    table.add_column("指标", style="cyan")
    table.add_column("值", style="green")
    table.add_column("使用率", style="yellow")

    table.add_row("总内存", f"{mem.total / (1024**3):.2f} GB", f"{mem.percent:.1f}%")
    table.add_row("已用", f"{mem.used / (1024**3):.2f} GB", f"{mem.percent:.1f}%")
    table.add_row("可用", f"{mem.available / (1024**3):.2f} GB")

    console.print(table)

    if mem.percent > threshold:
        console.print(f"[red]警告: 内存使用率 ({mem.percent:.1f}%) 超过阈值 ({threshold}%)[/red]")


@monitor_app.command()
def disk(
    threshold: int = typer.Option(80, "--threshold", "-t", help="告警阈值"),
):
    """磁盘空间监控"""
    table = Table(title="磁盘使用情况")
    table.add_column("挂载点", style="cyan")
    table.add_column("文件系统", style="yellow")
    table.add_column("总大小", style="green")
    table.add_column("已用", style="red")
    table.add_column("可用", style="blue")
    table.add_column("使用率", style="magenta")

    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            table.add_row(
                partition.mountpoint,
                partition.fstype,
                f"{usage.total / (1024**3):.2f} GB",
                f"{usage.used / (1024**3):.2f} GB",
                f"{usage.free / (1024**3):.2f} GB",
                f"{usage.percent}%"
            )
            if usage.percent > threshold:
                console.print(f"[red]警告: {partition.mountpoint} 使用率 ({usage.percent}%) 超过阈值[/red]")
        except PermissionError:
            continue

    console.print(table)


@monitor_app.command()
def net():
    """网络 I/O 监控"""
    net_io = psutil.net_io_counters()

    table = Table(title="网络 I/O")
    table.add_column("指标", style="cyan")
    table.add_column("值", style="green")

    table.add_row("发送", f"{net_io.bytes_sent / (1024**2):.2f} MB")
    table.add_row("接收", f"{net_io.bytes_recv / (1024**2):.2f} MB")
    table.add_row("发送包", f"{net_io.packets_sent:,}")
    table.add_row("接收包", f"{net_io.packets_recv:,}")

    console.print(table)


@monitor_app.command()
def proc(
    top: int = typer.Option(10, "--top", "-t", help="显示 top N 进程"),
):
    """进程监控"""
    processes = []
    for proc in psutil.process_iter(['pid', 'name', 'cpu_percent', 'memory_percent']):
        try:
            processes.append(proc.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    processes.sort(key=lambda x: x.get('memory_percent') or 0, reverse=True)

    table = Table(title=f"Top {top} 内存进程")
    table.add_column("PID", style="yellow")
    table.add_column("名称", style="cyan")
    table.add_column("内存%", style="green")
    table.add_column("CPU%", style="blue")

    for p in processes[:top]:
        table.add_row(
            str(p['pid']),
            p['name'][:30],
            f"{p.get('memory_percent') or 0:.1f}%",
            f"{p.get('cpu_percent') or 0:.1f}%"
        )

    console.print(table)


@monitor_app.command()
def overview(
    threshold: int = typer.Option(80, "--threshold", "-t", help="告警阈值"),
):
    """系统监控概览"""
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()

    table = Table(title="系统监控概览")
    table.add_column("指标", style="cyan")
    table.add_column("值", style="green")
    table.add_column("状态", style="yellow")

    # CPU
    cpu_status = "[green]正常[/green]" if cpu < threshold else "[red]告警[/red]"
    table.add_row("CPU", f"{cpu:.1f}%", cpu_status)

    # Memory
    mem_status = "[green]正常[/green]" if mem.percent < threshold else "[red]告警[/red]"
    table.add_row("内存", f"{mem.percent:.1f}%", mem_status)

    # Disk
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            if usage.percent > threshold:
                status = "[red]告警[/red]"
            else:
                status = "[green]正常[/green]"
            table.add_row(f"磁盘 {partition.mountpoint}", f"{usage.percent:.1f}%", status)
        except PermissionError:
            continue

    console.print(table)
