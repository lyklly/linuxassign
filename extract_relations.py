import json
import re
import os

# 加载数据
macro_list = json.load(open('macro_list.json', encoding='utf-8'))
all_entities = {str(e['id']): e for e in json.load(open('all_entities.json', encoding='utf-8'))}
entity_by_name_scope = {}
for e in all_entities.values():
    k = (e['name'], e.get('scope', 'global'))
    entity_by_name_scope.setdefault(k, []).append(e)

# 集合所有可能用到的头文件和源文件（包括各addition/*.h, *.c）
addition_dir = 'addition'
filelist = [os.path.join(addition_dir, f) for f in os.listdir(addition_dir) if f.endswith('.h') or f.endswith('.c')]
# 提前收集所有struct名字
struct_names = [e['name'] for e in all_entities.values() if e['type']=='STRUCT']

# ========== 新增：解析types.h中的struct字段类型 ===========
types_field_type_map = {}
types_h_file = os.path.join(addition_dir, 'types.h')
if os.path.exists(types_h_file):
    with open(types_h_file, encoding='utf-8') as f:
        lines = f.readlines()
    cur_struct = None
    for ln in lines:
        sln = ln.strip().replace(';','; ')
        if sln.startswith('struct '):
            cur_struct = sln.split()[1]
            types_field_type_map[cur_struct] = {}
        elif cur_struct and sln and not sln.startswith('}'):
            # 匹配 like `struct device_ops ops;` or `int status;` or `void (*func)(...)`:
            fmatch = re.match(r'([a-zA-Z0-9_ *\(\)]+)\s+([a-zA-Z0-9_]+)\s*[;[]', sln)
            if fmatch:
                ftype0 = fmatch.group(1).replace('struct ','').strip()
                fname = fmatch.group(2)
                types_field_type_map[cur_struct][fname] = ftype0
        if sln.startswith('}'): cur_struct = None

# ========== END types_field_type_map =========

# 辅助函数

def resolve_func_var_id(name):
    # 只找type=FUNCTION
    candidates = [ent['id'] for (n, s), ls in entity_by_name_scope.items() for ent in ls if n==name and ent['type']=='FUNCTION']
    return candidates[0] if candidates else None

def resolve_var_id(name):
    candidates = [ent['id'] for (n, s), ls in entity_by_name_scope.items() for ent in ls if n==name and ent['type']=='VARIABLE']
    return candidates[0] if candidates else None

def resolve_field_id(field_name, struct_type):
    # struct_type必须精准
    return next((e['id'] for e in all_entities.values() if e['type']=='FIELD' and e['name']==field_name and e['scope']==struct_type), None)

def find_decl_type_in_files(varname):
    for filename in filelist:
        try:
            with open(filename, encoding='utf-8') as f:
                lines=f.readlines()
        except Exception:
            continue
        for ln in lines:
            if ln.find(varname)>=0 and (ln.strip().endswith(varname+';') or ln.strip().endswith(varname)):
                parts = ln.replace(';','').strip().split()
                if len(parts)>=2 and parts[-1]==varname:
                    typestr = parts[-2]
                    if typestr=='struct' and len(parts)>=3:
                        return parts[-3]
                    elif typestr.startswith('struct '):
                        return typestr.replace('struct ','')
                    else:
                        return typestr
    return None

def resolve_type_for_variable(varname):
    # 优先实体style，否则查声明
    for (n, s), es in entity_by_name_scope.items():
        for e in es:
            if n == varname and e['type'] == 'VARIABLE':
                st = e.get('style') or ''
                if isinstance(st, str):
                    st = st.strip()
                if st.startswith('struct '):
                    st = st.replace('struct ', '')
                if st:
                    return st
    st2 = find_decl_type_in_files(varname)
    if st2:
        return st2
    if varname in struct_names:
        return varname
    return None

def strip_pointer_and_struct(type_str):
    if not type_str:
        return ''
    s = type_str.replace('const ', '').replace('struct ', '').strip()
    if '(' in s and ')' in s:
        # 函数指针
        return None # 终止点
    s = s.rstrip('*').strip()
    return s

def recursive_struct_type(varname, chain, log):
    cur_type = resolve_type_for_variable(varname)
    struct_chain_types = [cur_type] if cur_type else []
    parent_struct = cur_type
    for idx, field in enumerate(chain[:-1]):
        if not cur_type:  # 断链尝试parent_struct fallback全局查找
            log.append(f'(断链-fallback) before field={field} parent_struct={parent_struct}')
            break
        # 1. entity style优先
        style = None
        fields = [e for e in all_entities.values() if e['type']=='FIELD' and e['scope']==cur_type]
        fmatch = [e for e in fields if e['name']==field]
        if fmatch:
            style = fmatch[0].get('style','')
            next_type = strip_pointer_and_struct(style)
            # 若为函数指针终止点, parent_struct就该是cur_type
            if next_type is None:
                log.append(f'函数指针断点: field={field} parent_struct={cur_type}')
                parent_struct = cur_type
                break
            if next_type:
                cur_type = next_type
                parent_struct = cur_type
                struct_chain_types.append(cur_type)
                log.append(f'(实体) 推进: field={field} type={cur_type}')
                continue
        # 2. types_field_type_map做兜底
        type_guess = types_field_type_map.get(cur_type, {}).get(field, None)
        if type_guess:
            cur_type = strip_pointer_and_struct(type_guess)
            parent_struct = cur_type
            struct_chain_types.append(cur_type)
            log.append(f'(types.h) 推进: field={field} type={cur_type}')
            continue
        # 3. fallback: 字段同名struct名尝试
        cur_type = field if field in struct_names else None
        parent_struct = cur_type
        struct_chain_types.append(cur_type)
        log.append(f'(全局fallback) try struct_name={cur_type} for field={field}')
    return parent_struct, struct_chain_types

def extract_assigns(macro_code):
    code = macro_code
    code = re.sub(r'do\s*\{','', code)
    code = re.sub(r'\}\s*while\s*\(0\);?','', code)
    assigns = re.findall(r'([a-zA-Z_0-9->.()&* ]+?)\s*=\s*([^;]+)', code)
    return assigns

def parse_lvalue_chain(expr):
    expr = expr.replace('(', '').replace(')', '').replace('*', '').replace('&', '').strip()
    items = re.split(r'->|\.', expr)
    var = items[0].strip()
    chain = [x.strip() for x in items[1:]]
    return var, chain

relations = []
log_lines = []
for macro in macro_list:
    assigns = extract_assigns(macro['macro'])
    for left, right in assigns:
        lhs_var, chain = parse_lvalue_chain(left)
        right_clean = right.replace('(','').replace(')','').replace('*','').replace('&','').strip()
        llog = []
        if chain:
            final_struct, struct_chain_types = recursive_struct_type(lhs_var, chain, llog)
            last_field = chain[-1]
            llog.append(f'最终parent_struct={final_struct}, last_field={last_field}')
            fieldid = resolve_field_id(last_field, final_struct)
            tailid = resolve_func_var_id(right_clean)
            llog.append(f'  => fieldid={fieldid}, tailid={tailid}, RHS={right_clean}')
            log_lines += llog
            if fieldid and tailid:
                relations.append({'head': fieldid, 'tail': tailid, 'type': 'ASSIGNED_TO'})
        else:
            lid = resolve_var_id(lhs_var)
            rid = resolve_func_var_id(right_clean)
            llog.append(f'[变量直赋] {lhs_var}={right_clean} lid={lid} rid={rid}')
            log_lines += llog
            if lid and rid:
                relations.append({'head': lid, 'tail': rid, 'type': 'ASSIGNED_TO'})
with open('has_assignedto_relation.json','w',encoding='utf-8') as f:
    json.dump(relations, f, indent=2, ensure_ascii=False)
open('extract_relations.log','w',encoding='utf-8').write('\n'.join(log_lines))
print(f'提取关系数：{len(relations)} 见extract_relations.log')
