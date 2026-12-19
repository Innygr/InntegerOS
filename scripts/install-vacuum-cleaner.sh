#!/usr/bin/env bash
set -Eeuo pipefail

if [[ "${EUID}" -eq 0 ]]; then
  echo "Run this as your normal user, not with sudo." >&2
  exit 1
fi

ROOT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
BIN_DIR="${HOME}/.local/bin"
APP_DIR="${HOME}/.local/share/integeros/vacuum-cleaner"
DESKTOP_DIR="${HOME}/.local/share/applications"

for required in apps/vacuum-cleaner/vacuum-cleaner.py packaging/integeros-vacuum-cleaner.desktop; do
  [[ -f "${ROOT_DIR}/${required}" ]] || {
    echo "Missing required file: ${required}" >&2
    exit 1
  }
done

command -v python3 >/dev/null 2>&1 || {
  echo "Python 3 is required. Install it through Discover or APT, then retry." >&2
  exit 1
}
python3 -c 'import tkinter' 2>/dev/null || {
  echo "Python Tkinter is required. On Kubuntu, install it with: sudo apt install python3-tk" >&2
  exit 1
}

mkdir -p "${BIN_DIR}" "${APP_DIR}" "${DESKTOP_DIR}"
install -m 0755 "${ROOT_DIR}/apps/vacuum-cleaner/vacuum-cleaner.py" "${APP_DIR}/vacuum-cleaner.py"
cat > "${BIN_DIR}/integeros-vacuum-cleaner" <<EOF
#!/usr/bin/env bash
exec python3 "${APP_DIR}/vacuum-cleaner.py" "\$@"
EOF
chmod 0755 "${BIN_DIR}/integeros-vacuum-cleaner"
install -m 0644 "${ROOT_DIR}/packaging/integeros-vacuum-cleaner.desktop" "${DESKTOP_DIR}/integeros-vacuum-cleaner.desktop"

echo "Vacuum Cleaner installed for the current user."
echo "Search for Vacuum Cleaner in the application launcher, or run: integeros-vacuum-cleaner"
echo "This version only scans and exports reports; it does not modify files."
