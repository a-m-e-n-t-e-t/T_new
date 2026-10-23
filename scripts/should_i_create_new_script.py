#!/usr/bin/env python3
"""
should_i_create_new_script.py — Проверка: нужно ли создавать новый скрипт
или дополнить существующий.

Использование:
  python3 scripts/should_i_create_new_script.py --new-name "apply_verification_round5" --description "Web-verify 5 more materials"
  python3 scripts/should_i_create_new_script.py --new-name "verify_t-1000" --description "Verify T-1000 model" --keywords "verify, model, T-1000"

Алгоритм:
  1. Сканировать все существующие скрипты в /home/z/my-project/scripts/ и /home/z/my-project/repo_structure/scripts/
  2. Извлечь их описания (docstrings) и имена функций
  3. Сравнить с описанием нового скрипта:
     - Если есть похожий скрипт (по keywords / имени) → предложить дополнить его
     - Если есть существующий скрипт с тем же purpose → предложить merge
  4. Вывести рекомендации:
     - CREATE_NEW: новый скрипт уникален
     - EXTEND_EXISTING: дополнить существующий X (похожий purpose)
     - MERGE_WITH: объединить с существующим X (та же функциональность)
"""

import os
import re
import argparse
import json
from collections import defaultdict
from pathlib import Path

PROJECT_SCRIPTS_DIR = "/home/z/my-project/scripts"
REPO_SCRIPTS_DIR = "/home/z/my-project/repo_structure/scripts"


def log(msg):
    print(f"[check-new] {msg}", flush=True)


def scan_scripts():
    """Сканировать все скрипты и вернуть их метаданные."""
    scripts = []
    
    for scripts_dir, location in [(PROJECT_SCRIPTS_DIR, 'project'), (REPO_SCRIPTS_DIR, 'repo')]:
        if not os.path.exists(scripts_dir):
            continue
        for fn in os.listdir(scripts_dir):
            if not fn.endswith('.py'):
                continue
            path = os.path.join(scripts_dir, fn)
            try:
                with open(path, 'r', encoding='utf-8', errors='replace') as f:
                    content = f.read()
                
                # Extract docstring (first triple-quoted string)
                doc_match = re.search(r'^(""".*?"""|\'\'\'.*?\'\'\')', content, re.MULTILINE | re.DOTALL)
                docstring = doc_match.group(0).strip('\"\'').strip() if doc_match else ""
                
                # Extract function names
                funcs = re.findall(r'^def\s+(\w+)\s*\(', content, re.MULTILINE)
                
                # Extract keywords from name
                name_keywords = set(re.split(r'[_\-.]', fn.replace('.py', '')))
                name_keywords = {k.lower() for k in name_keywords if len(k) > 2}
                
                # Extract keywords from docstring
                doc_keywords = set()
                if docstring:
                    # Get words from docstring
                    words = re.findall(r'\b[a-zA-Z_]{4,}\b', docstring.lower())
                    doc_keywords = set(words)
                
                scripts.append({
                    'name': fn,
                    'path': path,
                    'location': location,
                    'size_bytes': os.path.getsize(path),
                    'lines': content.count('\n'),
                    'docstring': docstring[:500],
                    'functions': funcs,
                    'name_keywords': name_keywords,
                    'doc_keywords': doc_keywords,
                })
            except Exception as e:
                pass  # skip unreadable
    
    return scripts


def analyze_new_script(new_name, description, keywords):
    """Анализ: нужно ли создавать новый скрипт или дополнить существующий."""
    
    scripts = scan_scripts()
    log(f"Scanned {len(scripts)} existing scripts")
    
    # Parse new script name
    new_name_clean = new_name.replace('.py', '').replace('-', '_')
    new_name_keywords = set(re.split(r'[_\-.]', new_name_clean))
    new_name_keywords = {k.lower() for k in new_name_keywords if len(k) > 2}
    
    # Parse description keywords
    desc_keywords = set()
    if description:
        words = re.findall(r'\b[a-zA-Z_]{4,}\b', description.lower())
        desc_keywords = set(words)
    
    # Parse explicit keywords
    explicit_keywords = set()
    if keywords:
        explicit_keywords = {k.lower().strip() for k in keywords.split(',') if k.strip()}
    
    all_new_keywords = new_name_keywords | desc_keywords | explicit_keywords
    log(f"New script keywords: {sorted(all_new_keywords)}")
    
    # Find matching scripts
    matches = []
    for s in scripts:
        # Jaccard similarity
        existing_keywords = s['name_keywords'] | s['doc_keywords']
        if not existing_keywords or not all_new_keywords:
            continue
        
        intersection = all_new_keywords & existing_keywords
        union = all_new_keywords | existing_keywords
        jaccard = len(intersection) / len(union) if union else 0
        
        # Name-only match
        name_intersection = new_name_keywords & s['name_keywords']
        name_union = new_name_keywords | s['name_keywords']
        name_jaccard = len(name_intersection) / len(name_union) if name_union else 0
        
        if jaccard > 0.1 or name_jaccard > 0.3:
            matches.append({
                'name': s['name'],
                'path': s['path'],
                'location': s['location'],
                'jaccard_overall': round(jaccard, 3),
                'jaccard_name': round(name_jaccard, 3),
                'matched_keywords': sorted(intersection)[:10],
                'size': s['size_bytes'],
                'lines': s['lines'],
            })
    
    # Sort by similarity
    matches.sort(key=lambda x: (-x['jaccard_overall'], -x['jaccard_name']))
    
    # Determine recommendation
    if not matches:
        recommendation = "CREATE_NEW"
        reason = "No similar scripts found"
    else:
        best = matches[0]
        if best['jaccard_overall'] > 0.5:
            recommendation = "MERGE_WITH"
            reason = f"Very similar to {best['name']} (Jaccard={best['jaccard_overall']})"
        elif best['jaccard_overall'] > 0.25 or best['jaccard_name'] > 0.5:
            recommendation = "EXTEND_EXISTING"
            reason = f"Similar to {best['name']} (Jaccard={best['jaccard_overall']}, name={best['jaccard_name']})"
        else:
            recommendation = "CREATE_NEW_BUT_REVIEW"
            reason = f"Slight similarity to {best['name']} (Jaccard={best['jaccard_overall']})"
    
    return {
        'new_script_name': new_name,
        'description': description or '',
        'keywords': keywords or '',
        'new_keywords': sorted(all_new_keywords),
        'total_existing_scripts': len(scripts),
        'recommendation': recommendation,
        'reason': reason,
        'top_matches': matches[:10],
    }


def main():
    parser = argparse.ArgumentParser(description="Check if new script should be created or existing extended")
    parser.add_argument("--new-name", required=True, help="Proposed name of new script (e.g., 'apply_verification_round5')")
    parser.add_argument("--description", help="Description of what the new script does")
    parser.add_argument("--keywords", help="Comma-separated keywords (e.g., 'verify, materials, web')")
    args = parser.parse_args()
    
    log(f"Analyzing new script: {args.new_name}")
    log(f"Description: {args.description}")
    log(f"Keywords: {args.keywords}")
    
    result = analyze_new_script(args.new_name, args.description, args.keywords)
    
    print()
    print("=" * 60)
    print(f"RECOMMENDATION: {result['recommendation']}")
    print(f"REASON: {result['reason']}")
    print("=" * 60)
    print()
    print(f"New script keywords: {', '.join(result['new_keywords'])}")
    print(f"Total existing scripts scanned: {result['total_existing_scripts']}")
    print()
    print("Top matches:")
    for m in result['top_matches']:
        print(f"  [{m['location']:7s}] {m['name']:45s} J={m['jaccard_overall']:.3f} name={m['jaccard_name']:.3f}")
        print(f"             matched: {', '.join(m['matched_keywords'])}")
    
    # Save result
    out_path = '/home/z/my-project/download/script_creation_recommendation.json'
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print(f"\nReport saved: {out_path}")


if __name__ == "__main__":
    main()
