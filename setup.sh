#!/bin/sh
set -e
cd "$(dirname "$0")"

if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

# uv's own Python builds target an old glibc, so the PyInstaller binary runs on older distros than the build host.
uv venv --allow-existing --python 3.12 --python-preference only-managed venv
uv pip install --python venv/bin/python -r requirements.txt pyinstaller
