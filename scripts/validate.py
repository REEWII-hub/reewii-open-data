#!/usr/bin/env python3
"""数据集守门：每个数据集的 CSV 与 JSON 必须一致，每条数据必须可追溯来源。

数据集清单在 datasets.json（key / 必填列 / 数值列 / 需要 URL 的来源类型）。
本脚本不写死字段名与文件名，新增数据集只改 datasets.json + 放 CSV。

阻断条件（任一即失败）：
  1. 表头与约定不符 / id 重复
  2. numeric 列非数字且非空
  3. required 列有空值
  4. needs_url 里的 source_type 缺 source_url
  5. source_url 不是 http(s)
  6. last_verified 不是 YYYY-MM-DD
  7. JSON 与 CSV 行数或内容不一致（JSON 是构建产物，不允许手改）
"""
import csv
import json
import re
import sys

CONFIG_PATH = 'datasets.json'
DATE_RE = re.compile(r'^\d{4}-\d{2}-\d{2}$')
CHECK_PARITY = ['source_type', 'source_ref', 'last_verified']

errors = []

with open(CONFIG_PATH, encoding='utf-8') as f:
    config = json.load(f)

for ds in config['datasets']:
    key = ds['key']
    csv_path = f'data/{key}.csv'
    json_path = f'data/{key}.json'
    numeric = ds.get('numeric', [])
    required = ds.get('required', [])
    needs_url = set(ds.get('needs_url', []))
    allowed_types = set((ds.get('source_types') or {}).keys())

    with open(csv_path, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        header = reader.fieldnames or []
        rows = list(reader)

    for col in required:
        if col not in header:
            errors.append(f'{key}: 表头缺必填列 {col}')
    for col in numeric:
        if col not in header:
            errors.append(f'{key}: 表头缺数值列 {col}')

    seen = set()
    for i, r in enumerate(rows, start=2):
        rid = r.get('id', '')
        if rid in seen:
            errors.append(f'{key} 第 {i} 行: id 重复 {rid}')
        seen.add(rid)

        for col in required:
            if col in header and not (r.get(col) or '').strip():
                errors.append(f'{key} 第 {i} 行 ({rid}): 必填字段为空 {col}')

        for col in numeric:
            if col not in header:
                continue
            v = (r.get(col) or '').strip()
            if v:
                try:
                    float(v)
                except ValueError:
                    errors.append(f'{key} 第 {i} 行 ({rid}): {col} 不是数字 -> {v!r}')

        st = (r.get('source_type') or '').strip()
        if allowed_types and st not in allowed_types:
            errors.append(f'{key} 第 {i} 行 ({rid}): source_type 非法 -> {st!r}')
        url = (r.get('source_url') or '').strip()
        if st in needs_url and not url:
            errors.append(f'{key} 第 {i} 行 ({rid}): source_type={st} 必须给 source_url')
        if url and not re.match(r'^https?://', url):
            errors.append(f'{key} 第 {i} 行 ({rid}): source_url 必须是 http(s) -> {url!r}')

        if not DATE_RE.match((r.get('last_verified') or '').strip()):
            errors.append(f'{key} 第 {i} 行 ({rid}): last_verified 需 YYYY-MM-DD')

    try:
        with open(json_path, encoding='utf-8') as f:
            j = json.load(f)
    except FileNotFoundError:
        errors.append(f'{key}: 缺少 {json_path}，先跑 node scripts/build.mjs')
        continue

    if j.get('row_count') != len(rows):
        errors.append(f'{key}: JSON row_count={j.get("row_count")} 与 CSV {len(rows)} 行不一致')
    if j.get('fields') != header:
        errors.append(f'{key}: JSON fields 与 CSV 表头不一致')
    if len(j.get('data', [])) != len(rows):
        errors.append(f'{key}: JSON data 长度与 CSV 不一致')
    for c, d in zip(rows, j.get('data', [])):
        if c['id'] != d.get('id'):
            errors.append(f'{key}: JSON 与 CSV 行错位: {c["id"]} vs {d.get("id")}')
            break
        for col in CHECK_PARITY:
            if col in header and (c.get(col) or '').strip() != (d.get(col) or ''):
                errors.append(f'{key} {c["id"]}: 字段 {col} CSV/JSON 不一致')
        if 'source_url' in header and (c.get('source_url') or '').strip() != (d.get('source_url') or ''):
            errors.append(f'{key} {c["id"]}: source_url CSV/JSON 不一致')
        for col in numeric:
            if col not in header:
                continue
            cv = (c.get(col) or '').strip()
            dv = d.get(col)
            want = None if cv == '' else float(cv)
            if dv != want:
                errors.append(f'{key} {c["id"]}: 字段 {col} CSV/JSON 数值不一致')
                break

if errors:
    print(f'校验失败：{len(errors)} 项')
    for e in errors[:40]:
        print('  x', e)
    sys.exit(1)

print(f'校验通过：{len(config["datasets"])} 个数据集')
for ds in config['datasets']:
    with open(f'data/{ds["key"]}.csv', newline='', encoding='utf-8') as f:
        rows = list(csv.DictReader(f))
    by_type = {}
    for r in rows:
        by_type[r['source_type']] = by_type.get(r['source_type'], 0) + 1
    summary = ', '.join(f'{k}={v}' for k, v in sorted(by_type.items()))
    print(f'  {ds["key"]}: {len(rows)} 行 ({summary})')
