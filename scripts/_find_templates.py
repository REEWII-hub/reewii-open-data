import json
d = json.load(open('dist/theme_files_all.json', encoding='utf-8'))
names = [x[0] for x in d]
print("total", len(names))
for n in names:
    if 'apartment' in n or 'ada-vs' in n or 'lighting-placement' in n:
        print("HIT", n)
print("PT:", [n for n in names if n.startswith('templates/page') and n.endswith('.json')])
