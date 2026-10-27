#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
dispatch_dialog_to_github.py — локальный dispatcher, который отправляет
repository_dispatch webhook на GitHub для запуска dialog-capture Action.

Используется:
  1. Вручную:  python3 dispatch_dialog_to_github.py --user "..." --response "..."
  2. Из IM gateway как post-response hook
  3. Через autosync_helper после локального capture (как backup механизм)

Альтернатива локальному pipeline.py: вместо локального git commit/push,
отправляем webhook на GitHub — Actions runner сделает capture + commit + push.
"""
import os
import sys
import json
import argparse
import urllib.request
import urllib.error
from datetime import datetime, timezone

TZ = timezone.utc

# Configuration
GITHUB_REPO = "a-m-e-n-t-e-t/T"   # owner/repo
TOKEN_FILE = "/tmp/github_token"   # PAT хранится вне репозитория
EVENT_TYPE = "dialog-capture"      # должно совпадать с on.repository_dispatch.types в workflow

# Alternative: read from .env if /tmp/github_token not available
ENV_FILE = "/home/z/my-project/repo_structure/.env"


def log(msg, level="INFO"):
    ts = datetime.now(TZ).strftime('%H:%M:%S')
    print(f"[{ts}] [dispatch] [{level}] {msg}", flush=True)


def get_github_token():
    """Получить GitHub PAT из /tmp/github_token или .env."""
    if os.path.exists(TOKEN_FILE):
        with open(TOKEN_FILE, 'r') as f:
            return f.read().strip()
    if os.path.exists(ENV_FILE):
        with open(ENV_FILE, 'r') as f:
            for line in f:
                if line.startswith("GITHUB_TOKEN=") or line.startswith("GH_TOKEN="):
                    return line.split("=", 1)[1].strip().strip('"').strip("'")
    # Fallback: environment variable
    return os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN", "")


def dispatch_webhook(user_text, response_text, source="im-gateway"):
    """Отправить repository_dispatch webhook на GitHub API."""
    token = get_github_token()
    if not token:
        log("ERROR: No GitHub token found. Set /tmp/github_token or GITHUB_TOKEN env var", "ERROR")
        return False

    url = f"https://api.github.com/repos/{GITHUB_REPO}/dispatches"
    payload = {
        "event_type": EVENT_TYPE,
        "client_payload": {
            "user_text": user_text[:5000],
            "response_text": response_text[:5000],
            "source": source,
            "timestamp": datetime.now(TZ).isoformat(),
        }
    }

    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode('utf-8'),
        method='POST',
        headers={
            'Accept': 'application/vnd.github+json',
            'Authorization': f'Bearer {token}',
            'X-GitHub-Api-Version': '2022-11-28',
            'Content-Type': 'application/json',
            'User-Agent': 'dialog-dispatcher/1.0',
        }
    )

    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            status = resp.status
            log(f"  ✓ Webhook dispatched. HTTP {status}")
            return True
    except urllib.error.HTTPError as e:
        log(f"  ❌ HTTP {e.code}: {e.reason}", "ERROR")
        try:
            body = e.read().decode('utf-8')
            log(f"  Body: {body[:500]}", "ERROR")
        except Exception:
            pass
        return False
    except Exception as e:
        log(f"  ❌ Network error: {e}", "ERROR")
        return False


def main():
    parser = argparse.ArgumentParser(description='Dispatch dialog to GitHub Actions')
    parser.add_argument('--user', required=True, help='User message text')
    parser.add_argument('--response', required=True, help='AI response text')
    parser.add_argument('--source', default='im-gateway',
                        help='Source identifier (im-gateway, cli, autosave, etc.)')
    args = parser.parse_args()

    log("=" * 60)
    log("dispatch_dialog_to_github.py — START")
    log(f"  Repo: {GITHUB_REPO}")
    log(f"  Event type: {EVENT_TYPE}")
    log(f"  Source: {args.source}")
    log(f"  User text preview: {args.user[:100]}...")
    log(f"  Response text preview: {args.response[:100]}...")
    log("=" * 60)

    success = dispatch_webhook(args.user, args.response, args.source)

    if success:
        log("✓ Webhook dispatched. GitHub Action will capture iteration in ~30-60 seconds.")
        log("  Check: https://github.com/" + GITHUB_REPO + "/actions")
        sys.exit(0)
    else:
        log("❌ Webhook dispatch failed. Falling back to local pipeline.py...", "ERROR")
        # Try fallback: local pipeline.py
        try:
            import subprocess
            pipeline_path = "/home/z/my-project/repo_structure/scripts/pipeline.py"
            if os.path.exists(pipeline_path):
                log(f"  Fallback: running {pipeline_path}")
                r = subprocess.run(
                    ["python3", pipeline_path, "--user", args.user, "--response", args.response, "--lite"],
                    capture_output=True, text=True, timeout=120
                )
                if r.returncode == 0:
                    log("  ✓ Fallback succeeded (local capture + git push)")
                else:
                    log(f"  ❌ Fallback also failed: {r.stderr[-300:]}", "ERROR")
                    sys.exit(2)
            else:
                log(f"  ❌ Fallback not available: {pipeline_path} not found", "ERROR")
                sys.exit(3)
        except Exception as e:
            log(f"  ❌ Fallback exception: {e}", "ERROR")
            sys.exit(4)


if __name__ == '__main__':
    main()
