import json

with open('has_assignedto_relation.json', encoding='utf-8') as f:
    relations = json.load(f)
with open('field_id_map.json', encoding='utf-8') as f:
    field_id_map = json.load(f)
with open('variable_id_map.json', encoding='utf-8') as f:
    variable_id_map = json.load(f)
with open('function_id_map.json', encoding='utf-8') as f:
    function_id_map = json.load(f)
with open('param_id_map.json', encoding='utf-8') as f:
    param_id_map = json.load(f)

# 汇总所有可用id
all_field_ids = set()
for v in field_id_map.values():
    if isinstance(v, list):
        all_field_ids.update(v)
    else:
        all_field_ids.add(v)
all_var_ids = set(variable_id_map.values())
all_func_ids = set()
for v in function_id_map.values():
    if isinstance(v, list):
        all_func_ids.update(v)
    else:
        all_func_ids.add(v)
all_param_ids = set(param_id_map.values())

all_ids = all_field_ids | all_var_ids | all_func_ids | all_param_ids

invalid_head = []
invalid_tail = []

for rel in relations:
    if rel['head'] not in all_ids:
        invalid_head.append(rel)
    if rel['tail'] not in all_ids:
        invalid_tail.append(rel)
    if rel.get('type') != 'ASSIGNED_TO':
        print(f"类型不符: {rel}")

print('===== 验证报告 =====')
print(f'总共关系: {len(relations)}')
print(f'无效head id: {len(invalid_head)}')
for r in invalid_head:
    print('  head无效:', r)
print(f'无效tail id: {len(invalid_tail)}')
for r in invalid_tail:
    print('  tail无效:', r)

# 统计分布
from collections import Counter
h_counter = Counter(r['head'] for r in relations)
t_counter = Counter(r['tail'] for r in relations)
print('\n-- head id出现次数分布 --')
for k, v in h_counter.most_common():
    print(f'{k}: {v}')
print('-- tail id出现次数分布 --')
for k, v in t_counter.most_common():
    print(f'{k}: {v}')
print('\n验证结束')

