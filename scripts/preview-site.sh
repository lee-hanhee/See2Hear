#!/usr/bin/env bash
# Stage site/ plus shared assets from docs/ and Report/ and serve locally.
# Usage:
#   ./scripts/preview-site.sh              # Stage into temp dir and serve on http://127.0.0.1:8000
#   ./scripts/preview-site.sh --port 8080  # Serve on custom port
#   ./scripts/preview-site.sh --build-only /tmp/see2hear-site
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PORT="8000"
BUILD_ONLY=""

while [[ $# -gt 0 ]]; do
  case "$1" in
    --port)
      PORT="$2"
      shift 2
      ;;
    --build-only)
      BUILD_ONLY="$2"
      shift 2
      ;;
    *)
      echo "Unknown option: $1" >&2
      exit 1
      ;;
  esac
done

stage_site() {
  local dest="$1"
  rm -rf "$dest"
  mkdir -p "$dest/assets"
  cp -R "$REPO_ROOT/site/." "$dest/"
  cp "$REPO_ROOT/docs/app-icon.svg" "$dest/assets/"
  cp "$REPO_ROOT/docs/orchestration-state-transitions.svg" "$dest/assets/"
  local asset
  for asset in "$REPO_ROOT/Report/png/"*.png "$REPO_ROOT/Report/gif/"*.gif; do
    case "${asset##*/}" in
      live_demo.gif|live_demo_poster.png) continue ;;
    esac
    cp "$asset" "$dest/assets/"
  done
}

if [[ -n "$BUILD_ONLY" ]]; then
  stage_site "$BUILD_ONLY"
  echo "Staged GitHub Pages bundle to: $BUILD_ONLY"
  exit 0
fi

TMP_DIR="$(mktemp -d "${TMPDIR:-/tmp}/see2hear-site.XXXXXX")"
trap 'rm -rf "$TMP_DIR"' EXIT
stage_site "$TMP_DIR"

echo "Serving See2Hear project page at http://127.0.0.1:${PORT}/ (Ctrl+C to stop)"
python3 -m http.server "$PORT" --bind 127.0.0.1 --directory "$TMP_DIR"
