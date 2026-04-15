"""Typer entrypoint for the rclaude wrapper."""

from __future__ import annotations

import os
import shutil
import sys

import typer

from .config import ConfigError, LaunchConfig, load_launch_config


app = typer.Typer(
    add_completion=False,
    help="Launch Claude Code against the local LiteLLM proxy.",
)
COMMAND_NAMES = {"doctor", "launch", "--help", "-h"}
LAUNCH_CONTEXT = {"allow_extra_args": True, "ignore_unknown_options": True}


@app.command("doctor")
def doctor() -> None:
    """Print the effective wrapper configuration without exposing secrets."""
    try:
        launch_config = load_launch_config(require_api_key=False)
    except ConfigError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc

    typer.echo(render_doctor_output(launch_config))


@app.command("launch", context_settings=LAUNCH_CONTEXT)
def launch(ctx: typer.Context) -> None:
    """Exec claude with the LiteLLM proxy env and passthrough args."""
    try:
        launch_config = load_launch_config()
        launch_env = launch_config.build_launch_env()
    except ConfigError as exc:
        typer.echo(str(exc), err=True)
        raise typer.Exit(code=1) from exc

    claude_path = shutil.which("claude")
    if claude_path is None:
        typer.echo("Unable to find the `claude` executable on PATH.", err=True)
        raise typer.Exit(code=1)

    os.execve(claude_path, [claude_path, *ctx.args], launch_env)


def render_doctor_output(launch_config: LaunchConfig) -> str:
    """Format the noninteractive doctor summary."""
    claude_path = shutil.which("claude")
    claude_status = claude_path if claude_path else "MISSING"

    lines = [
        "rclaude doctor",
        f"ANTHROPIC_BASE_URL: {launch_config.base_url}",
        f"ANTHROPIC_API_KEY: {launch_config.redacted_api_key()}",
        f"ANTHROPIC_DEFAULT_OPUS_MODEL: {launch_config.default_opus_model}",
        f"ANTHROPIC_DEFAULT_SONNET_MODEL: {launch_config.default_sonnet_model}",
        f"ANTHROPIC_DEFAULT_HAIKU_MODEL: {launch_config.default_haiku_model}",
        f"claude executable: {claude_status}",
    ]
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    """Invoke Typer, defaulting bare `rclaude` calls to launch mode."""
    cli_args = list(sys.argv[1:] if argv is None else argv)

    if not cli_args:
        cli_args = ["launch"]
    elif cli_args[0] not in COMMAND_NAMES:
        cli_args = ["launch", *cli_args]

    app(prog_name="rclaude", args=cli_args)


if __name__ == "__main__":
    main()
