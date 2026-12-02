#!/bin/bash
# Double-click this file to start the dashboard on a Mac.
cd "$(dirname "$0")"
if command -v python3 >/dev/null 2>&1 && python3 -c "import sys; sys.exit(0 if sys.version_info >= (3, 11) else 1)" 2>/dev/null; then
  python3 launcher.py
else
  echo
  echo "  Python is not installed yet (or it is too old). Please do Step 1 of the guide first."
  echo
  read -p "  Press Enter to close this window..."
fi
