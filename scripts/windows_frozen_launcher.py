"""PyInstaller entry point for the Windows installer build."""

from illi_ai.cli import main


if __name__ == "__main__":
    raise SystemExit(main())
