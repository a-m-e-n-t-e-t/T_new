#!/bin/bash
# capture_dialog.sh — удобный хелпер для сохранения итерации диалога
#
# Использование:
#   ./capture_dialog.sh --pre "user text"                     # PRE-PIPELINE (перед обработкой)
#   ./capture_dialog.sh "user text" "response text"            # POST-PIPELINE (после ответа ИИ) --full default
#   ./capture_dialog.sh "user text" "response text" --lite     # только capture + git push
#   ./capture_dialog.sh "user text" "response text" --full    # + pipeline_engine
#   ./capture_dialog.sh "user text" "response text" --deep    # + расширенные фазы 5-10
#   ./capture_dialog.sh --status                               # только статус
#
# Modes:
#   --pre   — PRE-PIPELINE: git fetch+pull, drift check, create placeholder
#   --lite  — POST-PIPELINE: drift + capture + git push
#   --full  — POST-PIPELINE (default): + pipeline_engine
#   --deep  — POST-PIPELINE: + расширенные фазы (fill_params, recalc, verify, sync, etc.)

set -e

REPO_DIR="/home/z/my-project/repo_structure"
PIPELINE="$REPO_DIR/scripts/pipeline.py"

if [ $# -lt 1 ]; then
    echo "Usage:"
    echo "  $0 --pre \"<user text>\"                                    # PRE-PIPELINE"
    echo "  $0 \"<user text>\" \"<response text>\" [--lite|--full|--deep]  # POST-PIPELINE"
    echo "  $0 --status                                                 # status only"
    echo ""
    echo "Workflow:"
    echo "  1. Пользователь пишет сообщение"
    echo "  2. ./capture_dialog.sh --pre \"user text\"       ← sync + placeholder"
    echo "  3. ИИ обрабатывает и отвечает"
    echo "  4. ./capture_dialog.sh \"user text\" \"AI response\"  ← update + push"
    exit 1
fi

if [ "$1" = "--status" ]; then
    cd "$REPO_DIR"
    python3 "$PIPELINE" --status
    exit 0
fi

if [ "$1" = "--pre" ]; then
    if [ $# -lt 2 ]; then
        echo "Error: --pre requires user text"
        echo "Usage: $0 --pre \"<user text>\""
        exit 1
    fi
    USER_TEXT="$2"
    echo "=== PRE-PIPELINE: запускается ПЕРЕД обработкой сообщения ==="
    echo "User (preview): ${USER_TEXT:0:80}..."
    echo "Pipeline: $PIPELINE"
    echo ""
    cd "$REPO_DIR"
    python3 "$PIPELINE" --pre --user "$USER_TEXT"
    exit 0
fi

# POST-PIPELINE mode (default)
if [ $# -lt 2 ]; then
    echo "Error: POST-PIPELINE requires user text AND response text"
    echo "Usage: $0 \"<user text>\" \"<response text>\" [--lite|--full|--deep]"
    exit 1
fi

USER_TEXT="$1"
RESPONSE_TEXT="$2"
MODE="${3:---full}"

echo "=== POST-PIPELINE: запускается ПОСЛЕ ответа ИИ ==="
echo "User: ${USER_TEXT:0:80}..."
echo "Response: ${RESPONSE_TEXT:0:80}..."
echo "Mode: $MODE"
echo "Pipeline: $PIPELINE"
echo ""

cd "$REPO_DIR"
python3 "$PIPELINE" --user "$USER_TEXT" --response "$RESPONSE_TEXT" "$MODE"
