#!/usr/bin/env python3
"""Convert timestamp-based dialog files to counter-based (NNN.md) format.

User said: "теперь сообщения сохраняются на гитхаб под временем а не под счетчиком"

Files to convert:
1. dialog/2026-10-24/00-30-58_user_request.md + ai_response.md + summary.json → 526.md
2. dialog/current/latest_ai_response.md and latest_summary.json → restore counter-based
3. dialog/2026-10-20/00-00-03_summary.json → keep as historical artifact (or convert)
4. dialog/2026-10-20/00-30-03_summary.json → keep as historical artifact
5. dialog/2026-10-20/03-15-03_summary.json → keep as historical artifact

Format (per capture_dialog_iteration.py):
  dialog/{date}/{NNN}.md
  Content:
    ---
    date: YYYY-MM-DD
    iteration_number: NNN
    captured_at: ISO timestamp
    ---
    # Iteration #NNN
    ## User Request
    {text}
    ## AI Response
    {text}
"""
import os
import json
import re
from datetime import datetime, timezone

REPO = '/home/z/my-project/repo_structure'
DIALOG_DIR = os.path.join(REPO, 'dialog')

# === Step 1: Convert dialog/2026-10-24/00-30-58_* to counter-based 526.md ===
print("=" * 70)
print("Шаг 1: Конвертация dialog/2026-10-24/00-30-58_* в 526.md")
print("=" * 70)

src_dir = os.path.join(DIALOG_DIR, '2026-10-24')
user_req_path = os.path.join(src_dir, '00-30-58_user_request.md')
ai_resp_path = os.path.join(src_dir, '00-30-58_ai_response.md')
summary_path = os.path.join(src_dir, '00-30-58_summary.json')

if all(os.path.exists(p) for p in [user_req_path, ai_resp_path, summary_path]):
    # Read content
    with open(user_req_path, 'r', encoding='utf-8') as f:
        user_content = f.read()
    with open(ai_resp_path, 'r', encoding='utf-8') as f:
        ai_content = f.read()
    with open(summary_path, 'r', encoding='utf-8') as f:
        summary = json.load(f)
    
    # Extract user request text from "## Полный текст запроса" section
    user_text_match = re.search(r'## Полный текст запроса\s*\n+(.+?)(?=\n##|\Z)', user_content, re.DOTALL)
    user_text = user_text_match.group(1).strip() if user_text_match else 'Test pipeline v3.0'
    
    # Use next iteration number (526)
    iter_num = 526
    
    # Create combined 526.md
    content_526 = f"""---
date: 2026-10-24
iteration_number: {iter_num}
captured_at: 2026-10-24T00:30:58.534926+00:00
converted_from: timestamp-based (00-30-58_*.md)
pipeline_version: v3.0
---

# Iteration #{iter_num}

## User Request

{user_text}

## AI Response

{ai_content}
"""
    target_path = os.path.join(src_dir, f'{iter_num}.md')
    with open(target_path, 'w', encoding='utf-8') as f:
        f.write(content_526)
    print(f"  ✓ Создан: {target_path}")
    
    # Delete timestamp files
    for p in [user_req_path, ai_resp_path, summary_path]:
        os.remove(p)
        print(f"  ✓ Удалён: {p}")
else:
    print(f"  - Файлы 00-30-58_* не найдены в {src_dir}")

# === Step 2: Update dialog/current/ files ===
print()
print("=" * 70)
print("Шаг 2: Обновление dialog/current/ (counter-based latest)")
print("=" * 70)

# Update latest.md (already counter-based for iter 525)
# Update latest_ai_response.md and latest_summary.json to be counter-based
latest_md_path = os.path.join(DIALOG_DIR, 'current/latest.md')
latest_ai_path = os.path.join(DIALOG_DIR, 'current/latest_ai_response.md')
latest_sum_path = os.path.join(DIALOG_DIR, 'current/latest_summary.json')

# Read latest.md to get iteration number
with open(latest_md_path, 'r', encoding='utf-8') as f:
    latest_content = f.read()
iter_match = re.search(r'iteration_number:\s*(\d+)', latest_content)
latest_iter = int(iter_match.group(1)) if iter_match else 526  # use 526 if not found (latest pipeline test)

# If latest.md still references iteration 525 (from restoration), update to 526 (pipeline test)
# But user might want the latest.md to be the most recent ACTIVITY, which is the pipeline test
# Let me check what's actually in latest.md
if 'iteration_number: 525' in latest_content:
    print(f"  latest.md = iteration 525 (restoration) — keeping as-is")
    print(f"  To use pipeline test (526) as latest, see dialog/2026-10-24/526.md")
elif 'iteration_number: 526' in latest_content:
    print(f"  latest.md = iteration 526 (pipeline test)")

# Update latest_ai_response.md (was timestamp-based from pipeline test)
if os.path.exists(latest_ai_path):
    with open(latest_ai_path, 'r', encoding='utf-8') as f:
        ai_content = f.read()
    # Convert to counter-based format
    new_ai_content = f"""---
date: 2026-10-24
iteration_number: {latest_iter}
captured_at: 2026-10-24T00:30:58.534926+00:00
---

# AI Response for Iteration #{latest_iter}

{ai_content}
"""
    with open(latest_ai_path, 'w', encoding='utf-8') as f:
        f.write(new_ai_content)
    print(f"  ✓ Обновлён latest_ai_response.md (counter-based, iter {latest_iter})")

# Update latest_summary.json (was timestamp-based)
if os.path.exists(latest_sum_path):
    with open(latest_sum_path, 'r', encoding='utf-8') as f:
        summary = json.load(f)
    # Add counter-based fields
    summary['iteration'] = latest_iter
    summary['date'] = '2026-10-24'
    summary['format'] = 'counter-based'
    summary['converted_from'] = 'timestamp-based (00-30-58)'
    with open(latest_sum_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    print(f"  ✓ Обновлён latest_summary.json (counter-based, iter {latest_iter})")

# === Step 3: Update session_context.json ===
print()
print("=" * 70)
print("Шаг 3: Обновление session_context.json")
print("=" * 70)

session_ctx_path = os.path.join(DIALOG_DIR, 'current/session_context.json')
with open(session_ctx_path, 'r', encoding='utf-8') as f:
    ctx = json.load(f)

# Set latest to 526 (pipeline test, just converted)
ctx['latest_date'] = '2026-10-24'
ctx['latest_iteration'] = 526
ctx['latest_file'] = '526.md'
ctx['last_updated'] = datetime.now(timezone.utc).isoformat()
ctx['format'] = 'counter-based'
ctx['converted_from_timestamp'] = '00-30-58_* → 526.md (2026-10-24)'

with open(session_ctx_path, 'w', encoding='utf-8') as f:
    json.dump(ctx, f, indent=2, ensure_ascii=False)
print(f"  ✓ session_context.json обновлён (latest_iteration=526)")

# === Step 4: Handle old 2026-10-20 timestamp files ===
print()
print("=" * 70)
print("Шаг 4: Старые timestamp файлы (2026-10-20) — оставить как historical artifacts")
print("=" * 70)

old_ts_files = [
    'dialog/2026-10-20/00-00-03_summary.json',
    'dialog/2026-10-20/00-30-03_summary.json',
    'dialog/2026-10-20/03-15-03_summary.json',
]
for f in old_ts_files:
    full_path = os.path.join(REPO, f)
    if os.path.exists(full_path):
        # Add a note that these are historical artifacts (don't convert, just leave)
        print(f"  - {f} (исторический artifact — оставлен как есть)")

# === Step 5: Update capture_dialog_iteration.py to be the canonical script ===
print()
print("=" * 70)
print("Шаг 5: Документация — формат dialog файлов")
print("=" * 70)
print(f"""
Документация по формату:

CANONICAL FORMAT (counter-based, used by capture_dialog_iteration.py):
  dialog/{{YYYY-MM-DD}}/{{NNN}}.md  — где NNN = 001, 002, ..., 526
  Содержимое:
    ---
    date: YYYY-MM-DD
    iteration_number: NNN
    captured_at: ISO timestamp
    ---
    # Iteration #NNN
    ## User Request
    {{text}}
    ## AI Response
    {{text}}

LEGACY FORMAT (timestamp-based, used by pipeline_v3.py):
  dialog/{{YYYY-MM-DD}}/{{HH-MM-SS}}_user_request.md
  dialog/{{YYYY-MM-DD}}/{{HH-MM-SS}}_ai_response.md
  dialog/{{YYYY-MM-DD}}/{{HH-MM-SS}}_summary.json
  
Активный формат: counter-based ({{NNN}}.md)
Все новые сообщения должны использовать counter-based формат.
""")

# === Step 6: Verify ===
print("=" * 70)
print("ПРОВЕРКА")
print("=" * 70)

# Check that no new timestamp files exist
remaining_ts = []
for root, dirs, files in os.walk(DIALOG_DIR):
    for f in files:
        if re.match(r'^\d{2}-\d{2}-\d{2}_', f):
            remaining_ts.append(os.path.join(root, f))

print(f"Осталось timestamp-based файлов: {len(remaining_ts)}")
for f in remaining_ts:
    rel = os.path.relpath(f, REPO)
    print(f"  - {rel} (historical artifact)")

# Check the new 526.md exists
new_526 = os.path.join(REPO, 'dialog/2026-10-24/526.md')
if os.path.exists(new_526):
    print(f"\n✓ Создан counter-based файл: dialog/2026-10-24/526.md")
    print(f"  Размер: {os.path.getsize(new_526)} bytes")

# Final session_context
with open(session_ctx_path) as f:
    ctx = json.load(f)
print(f"\n✓ session_context: latest_iteration={ctx['latest_iteration']}, latest_date={ctx['latest_date']}")
