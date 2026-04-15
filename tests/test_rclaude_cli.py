from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from typer.testing import CliRunner

from src.rclaude import cli
from src.rclaude.config import load_launch_config


def write_runtime_files(repo_root: Path) -> None:
    config_dir = repo_root / "config"
    config_dir.mkdir(parents=True)
    (repo_root / ".env").write_text(
        "\n".join(
            [
                "LITELLM_PORT=4123",
                "LITELLM_MASTER_KEY=top-secret-value",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    (config_dir / "routing.yaml").write_text(
        "\n".join(
            [
                "default_routes:",
                "  opus:",
                "    public_model: claude-opus-4-6",
                "  sonnet:",
                "    public_model: claude-sonnet-4-6",
                "  haiku:",
                "    public_model: claude-haiku-4-5",
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def test_launch_config_builds_expected_proxy_env(tmp_path: Path) -> None:
    write_runtime_files(tmp_path)

    launch_config = load_launch_config(repo_root=tmp_path)
    launch_env = launch_config.build_launch_env({"PATH": "/tmp/bin"})

    assert launch_config.base_url == "http://127.0.0.1:4123"
    assert launch_env["ANTHROPIC_BASE_URL"] == "http://127.0.0.1:4123"
    assert launch_env["ANTHROPIC_API_KEY"] == "top-secret-value"
    assert launch_env["ANTHROPIC_DEFAULT_OPUS_MODEL"] == "claude-opus-4-6"
    assert launch_env["ANTHROPIC_DEFAULT_SONNET_MODEL"] == "claude-sonnet-4-6"
    assert launch_env["ANTHROPIC_DEFAULT_HAIKU_MODEL"] == "claude-haiku-4-5"


def test_doctor_redacts_api_key_and_reports_aliases(monkeypatch) -> None:
    runner = CliRunner()
    launch_config = cli.LaunchConfig(
        repo_root=Path.cwd(),
        env_file=Path.cwd() / ".env",
        litellm_port="4000",
        litellm_master_key="top-secret-value",
        default_opus_model="claude-opus-4-6",
        default_sonnet_model="claude-sonnet-4-6",
        default_haiku_model="claude-haiku-4-5",
    )

    monkeypatch.setattr(cli, "load_launch_config", lambda require_api_key=False: launch_config)
    monkeypatch.setattr(cli.shutil, "which", lambda name: "/usr/bin/claude")

    result = runner.invoke(cli.app, ["doctor"])

    assert result.exit_code == 0
    assert "ANTHROPIC_BASE_URL: http://127.0.0.1:4000" in result.output
    assert "ANTHROPIC_API_KEY: REDACTED" in result.output
    assert "claude-opus-4-6" in result.output
    assert "claude-sonnet-4-6" in result.output
    assert "claude-haiku-4-5" in result.output
    assert "claude executable: /usr/bin/claude" in result.output
    assert "top-secret-value" not in result.output
