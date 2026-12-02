# ponytail: replaced typer + rich with argparse (stdlib); merged app into single file
import argparse
from pathlib import Path

from ponytail.config import Settings
from ponytail.db import get_connection

ENV_TEMPLATE = """# job-finder Configuration
# Copy this file to .env and fill in your values

# Ollama
# OLLAMA_URL=http://localhost:11434
# OLLAMA_MODEL=gemma3:4b

# Data directory (default: ~/.job-finder)
# JOB_FINDER_DATA_DIR=

# Board Credentials
# BOARD_LINKEDIN_USERNAME=
# BOARD_LINKEDIN_PASSWORD=
# BOARD_INDEED_USERNAME=
# BOARD_INDEED_PASSWORD=
"""


def cmd_init(args: argparse.Namespace) -> None:
    settings = Settings.from_env()
    settings.data_dir.mkdir(parents=True, exist_ok=True)
    env_path = settings.data_dir / ".env.template"
    if not env_path.exists():
        env_path.write_text(ENV_TEMPLATE)
    get_connection(settings.db_path)
    print(f"job-finder initialized\n  Data directory: {settings.data_dir}\n  Database:       {settings.db_path}")


def cmd_config(args: argparse.Namespace) -> None:
    settings = Settings.from_env()
    print(f"Ollama URL:      {settings.ollama_url}")
    print(f"Ollama Model:    {settings.ollama_model}")
    print(f"Data Directory:  {settings.data_dir}")
    print(f"Database Path:   {settings.db_path}")
    print(f"Embedding Dim:   {settings.embedding_dim}")
    for board, creds in settings.board_credentials.items():
        masked = {k: "****" if k in {"password", "token", "secret", "api_key"} else v for k, v in creds.items()}
        print(f"Board: {board}  {', '.join(f'{k}={v}' for k, v in masked.items())}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Autonomous job application pipeline")
    parser.add_argument("--version", action="store_true", help="Show version")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("init", help="Initialize data directory and database")
    sub.add_parser("config", help="Show current configuration")
    args = parser.parse_args()
    if args.version:
        print("job-finder v0.1.0")
        return
    if args.command == "init":
        cmd_init(args)
    elif args.command == "config":
        cmd_config(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
