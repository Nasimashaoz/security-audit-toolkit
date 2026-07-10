from click.testing import CliRunner
import pytest
from sat import cli

def test_list_frameworks_success(monkeypatch):
    runner = CliRunner()

    # Mock list_frameworks and load_framework to avoid reading actual files
    def mock_list_frameworks():
        return ["test_fw"]

    def mock_load_framework(name):
        return {"framework": "Test Framework", "version": "1.0"}

    monkeypatch.setattr("sat.list_frameworks", mock_list_frameworks)
    monkeypatch.setattr("sat.load_framework", mock_load_framework)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "test_fw" in result.output
    assert "Test Framework" in result.output
    assert "v1.0" in result.output

def test_list_frameworks_empty(monkeypatch):
    runner = CliRunner()

    def mock_list_frameworks():
        return []

    monkeypatch.setattr("sat.list_frameworks", mock_list_frameworks)

    result = runner.invoke(cli, ["list"])
    assert result.exit_code == 0
    assert "Available Audit Frameworks" in result.output
    assert "No frameworks found" in result.output
