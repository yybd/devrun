#!/bin/sh
# Links both commands into ~/.local/bin and starts the diskwatch server.
set -e
here=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$HOME/.local/bin"
for t in devrun diskwatch; do
  chmod +x "$here/$t.py"
  ln -sfn "$here/$t.py" "$HOME/.local/bin/$t"
done
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) echo "Add ~/.local/bin to your PATH to run devrun and diskwatch by name." ;; esac
"$here/diskwatch.py" install
