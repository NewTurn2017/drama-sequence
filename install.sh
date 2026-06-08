#!/usr/bin/env bash
set -euo pipefail

REPO_URL="${DRAMA_SEQUENCE_REPO_URL:-https://github.com/NewTurn2017/drama-sequence}"
BRANCH="${DRAMA_SEQUENCE_BRANCH:-main}"
SKILL_NAME="drama-sequence"
INSTALL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/$SKILL_NAME"
TMP_DIR=""

cleanup() {
  if [ -n "${TMP_DIR:-}" ]; then
    rm -rf "$TMP_DIR"
  fi
}

trap cleanup EXIT

copy_skill() {
  local source_dir="$1"
  mkdir -p "$(dirname "$INSTALL_DIR")"
  rm -rf "$INSTALL_DIR"
  mkdir -p "$INSTALL_DIR"

  tar \
    --exclude='.git' \
    --exclude='.omx' \
    --exclude='.pytest_cache' \
    --exclude='__pycache__' \
    --exclude='tmp' \
    --exclude='.DS_Store' \
    -C "$source_dir" -cf - . | tar -C "$INSTALL_DIR" -xf -
}

main() {
  local source_dir
  if [ -f "SKILL.md" ] && [ -d "references" ] && [ -f "scripts/drama_image_package.py" ]; then
    source_dir="$(pwd)"
  else
    TMP_DIR="$(mktemp -d)"
    curl -fsSL "$REPO_URL/archive/refs/heads/$BRANCH.tar.gz" | tar -xz -C "$TMP_DIR"
    source_dir="$TMP_DIR/$SKILL_NAME-$BRANCH"
  fi

  copy_skill "$source_dir"

  if command -v python3 >/dev/null 2>&1; then
    python3 "$INSTALL_DIR/scripts/drama_image_package.py" package \
      --sample \
      --episode 1 \
      --out "$INSTALL_DIR/output/drama-sequence/install-smoke" \
      --mock-images \
      --force >/dev/null
  fi

  echo "Installed $SKILL_NAME to $INSTALL_DIR"
  echo "Credit: 여승호(우주먼지)"
}

main "$@"
