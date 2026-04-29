"""srvctl tests - 单元测试"""

import pytest
from typer.testing import CliRunner
from srvctl.cli import app

runner = CliRunner()


def test_health_command():
    """测试 health 命令"""
    result = runner.invoke(app, ["health"])
    assert result.exit_code == 0
    assert "CPU" in result.stdout or "系统" in result.stdout


def test_monitor_cpu():
    """测试 monitor cpu 命令"""
    result = runner.invoke(app, ["monitor", "cpu"])
    assert result.exit_code == 0
    assert "CPU" in result.stdout or "使用率" in result.stdout


def test_monitor_mem():
    """测试 monitor mem 命令"""
    result = runner.invoke(app, ["monitor", "mem"])
    assert result.exit_code == 0
    assert "内存" in result.stdout or "memory" in result.stdout.lower()


def test_monitor_disk():
    """测试 monitor disk 命令"""
    result = runner.invoke(app, ["monitor", "disk"])
    assert result.exit_code == 0
    assert "磁盘" in result.stdout or "disk" in result.stdout.lower()


def test_log_search_help():
    """测试 log search 帮助"""
    result = runner.invoke(app, ["log", "search", "--help"])
    assert result.exit_code == 0
    assert "搜索" in result.stdout or "search" in result.stdout.lower()


def test_service_status_help():
    """测试 service status 帮助"""
    result = runner.invoke(app, ["service", "status", "--help"])
    assert result.exit_code == 0


def test_monitor_overview():
    """测试 monitor overview 命令"""
    result = runner.invoke(app, ["monitor", "overview"])
    assert result.exit_code == 0
    assert "监控" in result.stdout or "概览" in result.stdout


def test_health_json():
    """测试 health JSON 输出"""
    result = runner.invoke(app, ["health", "--json"])
    assert result.exit_code == 0
    assert "status" in result.stdout or "cpu" in result.stdout.lower()


def test_invalid_option():
    """测试无效选项"""
    result = runner.invoke(app, ["--invalid-option"])
    assert result.exit_code == 2  # 用法错误
