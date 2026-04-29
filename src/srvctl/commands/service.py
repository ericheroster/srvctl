"""srvctl service - 服务管理"""

import typer
import subprocess
import json
from rich.console import Console
from rich.table import Table

service_app = typer.Typer(help="服务管理")
console = Console()


def run_systemctl(command: str, service: str) -> tuple[int, str, str]:
    """运行 systemctl 命令"""
    try:
        result = subprocess.run(
            ["systemctl", command, service],
            capture_output=True,
            text=True
        )
        return result.returncode, result.stdout, result.stderr
    except FileNotFoundError:
        return 127, "", "systemctl not found (not a systemd system?)"
    except Exception as e:
        return 1, "", str(e)


@service_app.command()
def start(
    name: str = typer.Argument(..., help="服务名称"),
):
    """启动服务"""
    console.print(f"[cyan]启动服务: {name}[/cyan]")
    code, stdout, stderr = run_systemctl("start", name)

    if code == 0:
        console.print(f"[green]✓ 服务 {name} 已启动[/green]")
    else:
        console.print(f"[red]✗ 启动失败: {stderr}[/red]")
        raise typer.Exit(code=code)


@service_app.command()
def stop(
    name: str = typer.Argument(..., help="服务名称"),
):
    """停止服务"""
    console.print(f"[cyan]停止服务: {name}[/cyan]")
    code, stdout, stderr = run_systemctl("stop", name)

    if code == 0:
        console.print(f"[green]✓ 服务 {name} 已停止[/green]")
    else:
        console.print(f"[red]✗ 停止失败: {stderr}[/red]")
        raise typer.Exit(code=code)


@service_app.command()
def restart(
    name: str = typer.Argument(..., help="服务名称"),
):
    """重启服务"""
    console.print(f"[cyan]重启服务: {name}[/cyan]")
    code, stdout, stderr = run_systemctl("restart", name)

    if code == 0:
        console.print(f"[green]✓ 服务 {name} 已重启[/green]")
    else:
        console.print(f"[red]✗ 重启失败: {stderr}[/red]")
        raise typer.Exit(code=code)


@service_app.command()
def status(
    name: str = typer.Argument(..., help="服务名称"),
    json_output: bool = typer.Option(False, "--json", "-j", help="JSON 输出"),
):
    """检查服务状态"""
    code, stdout, stderr = run_systemctl("status", name)

    if json_output:
        status_info = {
            "service": name,
            "running": code == 0,
            "output": stdout,
            "error": stderr if code != 0 else None
        }
        console.print(json.dumps(status_info, indent=2))
    else:
        if code == 0:
            console.print(f"[green]✓ 服务 {name} 正在运行[/green]")
        elif code == 3:
            console.print(f"[yellow]○ 服务 {name} 未运行[/yellow]")
        elif code == 4:
            console.print(f"[red]✗ 服务 {name} 不存在或无权限[/red]")
        else:
            console.print(f"[red]✗ 状态检查失败: {stderr}[/red]")

        if stdout:
            console.print("\n--- systemctl status output ---")
            console.print(stdout)

    raise typer.Exit(code=code)


@service_app.command()
def list(
    json_output: bool = typer.Option(False, "--json", "-j", help="JSON 输出"),
):
    """列出所有服务"""
    try:
        result = subprocess.run(
            ["systemctl", "list-units", "--type=service", "--all", "--no-pager"],
            capture_output=True,
            text=True
        )
        lines = result.stdout.split('\n')

        if json_output:
            services = []
            for line in lines[1:]:
                if ".service" in line:
                    parts = line.split()
                    if len(parts) >= 4:
                        services.append({
                            "name": parts[0],
                            "load": parts[1],
                            "active": parts[2],
                            "sub": parts[3] if len(parts) > 3 else "",
                            "description": " ".join(parts[4:]) if len(parts) > 4 else ""
                        })
            console.print(json.dumps(services, indent=2))
        else:
            console.print(result.stdout)

    except FileNotFoundError:
        console.print("[red]systemctl not found (not a systemd system?)[/red]")
        raise typer.Exit(code=1)
