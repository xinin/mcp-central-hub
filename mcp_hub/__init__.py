"""MCP CentralHub: one local endpoint for all MCP servers, with a GUI to manage them."""

import sys

# Checked here, before any module that needs 3.11 is imported, so an old Python gets a readable message.
if sys.version_info < (3, 11):
    sys.exit(f"MCP CentralHub needs Python 3.11 or newer, but {sys.executable} is Python {sys.version.split()[0]}.\n"
             "Start it with a newer python3 (on macOS, /usr/bin/python3 is too old: install one from python.org "
             "or Homebrew), and recreate any virtual environment with it.")
