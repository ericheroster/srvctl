"""srvctl CLI - 主入口"""

import typer
from rich.console import Console

from srvctl.commands.monitor import monitor_app
from srvctl.commands.log import log_app
from srvctl.commands.service import service_app

app = typer.Typer(
    name="srvctl",
    help="Linux 服务器运维辅助工具",
    add_completion=False,
)

console = Console()


@app.callback()
def main(
    ctx: typer.Context,
    verbose: bool = typer.Option(False, "--verbose", "-v", help="详细输出"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="静默模式"),
    json_output: bool = typer.Option(False, "--json", "-j", help="JSON 输出"),
    no_color: bool = typer.Option(False, "--no-color", help="禁用颜色"),
):
    """srvctl - Linux 服务器运维辅助工具"""
    ctx.ensure_object(dict)
    ctx.obj["verbose"] = verbose
    ctx.obj["quiet"] = quiet
    ctx.obj["json"] = json_output
    ctx.obj["no_color"] = no_color


app.add_typer(monitor_app, name="monitor")
app.add_typer(log_app, name="log")
app.add_typer(service_app, name="service")


@app.command()
def health(
    ctx: typer.Context,
    json_output: bool = typer.Option(False, "--json", "-j", help="JSON 输出"),
):
    """系统健康检查"""
    from srvctl.commands.health import run_health_check
    run_health_check(json_output=json_output)


def main():
    app()
