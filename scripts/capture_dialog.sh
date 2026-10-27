#!/bin/bash
# capture_dialog.sh — удобный хелпер для сохранения итерации диалога
#
# Использование:
#   ./capture_dialog.sh "user text" "response text"               # --full (default)
#   ./capture_dialog.sh "user text" "response text" --lite        # только capture + git
#   ./capture_dialog.sh "user text" "response text" --full        # capture + git + pipeline_engine
#   ./capture_dialog.sh "user text" "response text" --deep        # + fill_params, recalc, verify, sync, update_readme, dialog_manager
#   ./capture_dialog.sh --status                                  # только статус
#
# Modes:
#   --lite  — только drift check + capture + git push (быстро, ~5 сек)
#   --full  — + pipeline_engine (полный цикл обработки сообщения, ~30-60 сек)
#   --deep  — + расширенные фазы (fill_missing_params, recalculate_params_v3, verify, sync, update_readme, dialog_manager)
#             (~2-5 минут, для серьёзных обновлений архива)

set -e

REPO_DIR="/home/z/my-project/repo_structure"
PIPELINE="$REPO_DIR/scripts/pipeline.py"

if [ $# -lt 2 ] && [ "$1" != "--status" ]; then
    echo "Usage: $0 \"<user text>\" \"<response text>\" [--lite|--full|--deep]"
    echo "       $0 --status"
    echo ""
    echo "Modes:"
    echo "  --lite (быстро)    — drift + capture + git push"
    echo "  --full (default)   — + pipeline_engine (полный цикл)"
    echo "  --deep (долго)     — + fill_params, recalc, verify, sync, update_readme, dialog_manager"
    exit 1
fi

if [ "$1" = "--status" ]; then
    cd "$REPO_DIR"
    python3 "$PIPELINE" --status
    exit 0
fi

USER_TEXT="$1"
RESPONSE_TEXT="$2"
MODE="${3:---full}"

echo "=== capture_dialog.sh ==="
echo "User: ${USER_TEXT:0:80}..."
echo "Response: ${RESPONSE_TEXT:0:80}..."
echo "Mode: $MODE"
echo "Pipeline: $PIPELINE"
echo ""

cd "$REPO_DIR"
python3 "$PIPELINE" --user "$USER_TEXT" --response "$RESPONSE_TEXT" "$MODE"
