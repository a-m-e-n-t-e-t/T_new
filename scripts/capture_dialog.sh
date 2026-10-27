#!/bin/bash
# capture_dialog.sh — удобный хелпер для сохранения итерации диалога
#
# Использование:
#   ./capture_dialog.sh "user text" "response text"
#   ./capture_dialog.sh "user text" "response text" --full
#   ./capture_dialog.sh "user text" "response text" --lite   (по умолчанию)
#
# Запускает pipeline.py — главный оркестратор:
#   Phase 0: autosync_helper (drift check)
#   Phase 1: capture_dialog_iteration → dialog/YYYY-MM-DD/NNN.md
#   Phase 2: git add/commit/push → GitHub sync
#   Phase 3: pipeline_engine (если --full, иначе skip)
#   Phase 4: worklog update

set -e

REPO_DIR="/home/z/my-project/repo_structure"
PIPELINE="$REPO_DIR/scripts/pipeline.py"

if [ $# -lt 2 ]; then
    echo "Usage: $0 \"<user text>\" \"<response text>\" [--lite|--full]"
    echo ""
    echo "Modes:"
    echo "  --lite (default)  — только capture + git push (без pipeline_engine)"
    echo "  --full             — capture + git push + полный pipeline_engine цикл"
    exit 1
fi

USER_TEXT="$1"
RESPONSE_TEXT="$2"
MODE="${3:---lite}"

echo "=== capture_dialog.sh ==="
echo "User: ${USER_TEXT:0:80}..."
echo "Response: ${RESPONSE_TEXT:0:80}..."
echo "Mode: $MODE"
echo "Pipeline: $PIPELINE"
echo ""

cd "$REPO_DIR"
python3 "$PIPELINE" --user "$USER_TEXT" --response "$RESPONSE_TEXT" "$MODE"
