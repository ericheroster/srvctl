"""srvctl health - 健康检查"""

import psutil
import json
from rich.console import Console
from rich.table import Table


def run_health_check(json_output: bool = False):
    """执行健康检查"""
    console = Console()

    # Gather health info
    health_data = {
        "status": "healthy",
        "cpu": {"percent": psutil.cpu_percent(interval=1), "healthy": True},
        "memory": {
            "percent": psutil.virtual_memory().percent,
            "healthy": psutil.virtual_memory().percent < 80
        },
        "disk": [],
        "services": []
    }

    # Check disk
    for partition in psutil.disk_partitions():
        try:
            usage = psutil.disk_usage(partition.mountpoint)
            disk_info = {
                "mount": partition.mountpoint,
                "percent": usage.percent,
                "healthy": usage.percent < 80
            }
            health_data["disk"].append(disk_info)
            if not disk_info["healthy"]:
                health_data["status"] = "warning"
        except PermissionError:
            continue

    # Check overall status
    if not health_data["memory"]["healthy"] or any(not d["healthy"] for d in health_data["disk"]):
        health_data["status"] = "warning"

    if not health_data["cpu"]["healthy"] or not health_data["memory"]["healthy"]:
        health_data["status"] = "unhealthy"

    if json_output:
        console.print(json.dumps(health_data, indent=2))
    else:
        table = Table(title="系统健康检查")
        table.add_column("检查项", style="cyan")
        table.add_column("值", style="green")
        table.add_column("状态", style="yellow")

        cpu_status = "[green]✓[/green]" if health_data["cpu"]["healthy"] else "[red]✗[/red]"
        table.add_row("CPU", f"{health_data['cpu']['percent']:.1f}%", cpu_status)

        mem_status = "[green]✓[/green]" if health_data["memory"]["healthy"] else "[red]✗[/red]"
        table.add_row("内存", f"{health_data['memory']['percent']:.1f}%", mem_status)

        for disk in health_data["disk"]:
            status = "[green]✓[/green]" if disk["healthy"] else "[red]✗[/red]"
            table.add_row(f"磁盘 {disk['mount']}", f"{disk['percent']:.1f}%", status)

        console.print(table)

        status_icon = {
            "healthy": "[green]✓ 健康[/green]",
            "warning": "[yellow]⚠ 警告[/yellow]",
            "unhealthy": "[red]✗ 不健康[/red]"
        }
        console.print(f"\n总体状态: {status_icon.get(health_data['status'], health_data['status'])}")

    return health_data
