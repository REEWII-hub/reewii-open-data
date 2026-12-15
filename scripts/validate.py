#!/usr/bin/env python3
"""数据集守门：CSV 与 JSON 必须一致，每条数据必须可追溯来源。

阻断条件（任一即失败）：
  1. 表头与约定不符 / id 重复
  2. min/recommended/max 非数字且非空
  3. 必填字段为空（id, item, dimension_type, unit, constraint_condition, source_type, source_ref, last_verified）
  4. source_type 为 code / standard_body 却缺 source_url
  5. source_url 不是 http(s)
  6. last_verified 不是 YYYY-MM-DD
  7. JSON 与 CSV 行数或内容不一致（JSON 是构建产物，不允许手改）
"""
import csv
import json
import re
import sys

CSV_PATH = 'data/furniture-clearances.csv'
JSON_PATH = 'data/furniture-clearances.json'
HEADER = [
    'id', 'item', 'dimension_type', 'min_value', 'recommended_value', 'max_value',
    'unit', 'constraint_condition', 'source_type', 'source_ref', 'source_url', 'last_verified',
]
REQUIRED = ['id', 'item', 'dimension_type', 'unit', 'constraint_condition', 'source_type', 'source_ref', 'last_verified']
NEEDS_URL = {'code', 'standard_body'}
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')

errors = []

with open(CSV_PATH, newline='', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    if reader.fieldnames != HEADER:
        errors.append(f'表头不符:\n  实际 {reader.fieldnames}\n  期望 {HEADER}')
    rows = list(reader)

seen = set()
for i, r in enumerate(rows, start=2):
    rid = r.get('id', '')
    if rid in seen:
        errors.append(f'第 {i} 行: id 重复 {rid}')
    seen.add(rid)

    for col in REQUIRED:
        if not (r.get(col) or '').strip():
            errors.append(f'第 {i} 行 ({rid}): 必填字段为空 {col}')

    for col in ('min_value', 'recommended_value', 'max_value'):
        v = (r.get(col) or '').strip()
        if v:
            try:
                float(v)
            except ValueError:
                errors.append(f'第 {i} 行 ({rid}): {col} 不是数字 -> {v!r}')

    st = (r.get('source_type') or '').strip()
    if st not in {'code', 'standard_body', 'reewii_standard'}:
        errors.append(f'第 {i} 行 ({rid}): source_type 非法 -> {st!r}')
    url = (r.get('source_url') or '').strip()
    if st in NEEDS_URL and not url:
        errors.append(f'第 {i} 行 ({rid}): source_type={st} 必须给 source_url')
    if url and not re.match(r'^https?://', url):
        errors.append(f'第 {i} 行 ({rid}): source_url 必须是 http(s) -> {url!r}')

    if not DATE_RE.match((r.get('last_verified') or '').strip()):
        errors.append(f'第 {i} 行 ({rid}): last_verified 需 YYYY-MM-DD')

try:
    with open(JSON_PATH, encoding='utf-8') as f:
        j = json.load(f)
except FileNotFoundError:
    errors.append(f'缺少 {JSON_PATH}，先跑 node scripts/build.mjs')
    j = None

if j is not None:
    if j.get('row_count') != len(rows):
        errors.append(f'JSON row_count={j.get("row_count")} 与 CSV {len(rows)} 行不一致')
    if len(j.get('data', [])) != len(rows):
        errors.append('JSON data 长度与 CSV 不一致')
    for c, d in zip(rows, j.get('data', [])):
        if c['id'] != d.get('id'):
            errors.append(f'JSON 与 CSV 行错位: {c["id"]} vs {d.get("id")}')
            break
        for col in ('item', 'dimension_type', 'unit', 'source_type', 'source_ref', 'last_verified'):
            if (c.get(col) or '').strip() != (d.get(col) or ''):
                errors.append(f'{c["id"]}: 字段 {col} CSV/JSON 不一致')
        if (c.get('source_url') or '').strip() != (d.get('source_url') or ''):
            errors.append(f'{c["id"]}: source_url CSV/JSON 不一致')

if errors:
    print(f'校验失败：{len(errors)} 项')
    for e in errors[:40]:
        print('  x', e)
    sys.exit(1)

by_type = {}
for r in rows:
    by_type[r['source_type']] = by_type.get(r['source_type'], 0) + 1
print(f'校验通过：{len(rows)} 行，{", ".join(f"{k}={v}" for k, v in sorted(by_type.items()))}')
