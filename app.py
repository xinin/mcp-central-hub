#!/usr/bin/env python3
"""Start MCP CentralHub: `python3 app.py [--port N] [--log FILE]`, the same as `python3 -m mcp_hub`."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mcp_hub.server import main  # noqa: E402

if __name__ == "__main__":
    main()
