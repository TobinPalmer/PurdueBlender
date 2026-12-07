"""Static call-signature check for the Union Club Hotel builder (runs outside Blender).

Parses the lib, the four parts, the main builder and the shared sp_kit with `ast` and checks
every call of the form L.f(...), K.f(...), L.K.f(...), W.f(...) and calls of module-level
functions in the same file against the definitions: unknown functions, too many positional
arguments, unknown keywords and missing required arguments. Also flags names that are read
but never bound anywhere in the module (a cheap undefined-name check).

Usage: python static_check.py <repo root>      exit 0 = clean, 1 = problems found
"""
import ast
import builtins
import os
import sys

REPO = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
SP = 'modular/buildings/second_pass/build_massing_union_club_hotel_0d22460_'
LIB = SP + 'lib.py'
KIT = 'scripts/second_pass/sp_kit.py'
FILES = [LIB] + [SP + f'part{c}.py' for c in 'ABCD'] + \
        ['modular/buildings/build_massing_union_club_hotel_0d22460_second_pass.py']


def parse(rel):
    with open(os.path.join(REPO, rel), encoding='utf-8') as f:
        return ast.parse(f.read(), rel)


def defs(tree):
    out = {}
    for node in tree.body:
        if isinstance(node, ast.FunctionDef):
            out[node.name] = node.args
        elif isinstance(node, ast.ClassDef):
            for b in node.body:
                if isinstance(b, ast.FunctionDef):
                    out[node.name + '.' + b.name] = b.args
                    if b.name == '__init__':
                        out[node.name] = b.args          # constructor call; self skipped below
    return out


def check_call(call, args, label, skip_self, probs, where):
    pos = [a.arg for a in args.posonlyargs + args.args]
    if skip_self:
        pos = pos[1:]
    kwo = [a.arg for a in args.kwonlyargs]
    ndef = len(args.defaults)
    required = pos[:len(pos) - ndef] if ndef else pos[:]
    required += [a.arg for a, d in zip(args.kwonlyargs, args.kw_defaults) if d is None]
    npos = sum(1 for a in call.args if not isinstance(a, ast.Starred))
    has_star = any(isinstance(a, ast.Starred) for a in call.args)
    has_dstar = any(k.arg is None for k in call.keywords)
    if npos > len(pos) and args.vararg is None:
        probs.append(f'{where}: {label}: {npos} positional > {len(pos)}')
    names = set(pos + kwo)
    given = set(pos[:npos])
    for k in call.keywords:
        if k.arg is None:
            continue
        if k.arg not in names and args.kwarg is None:
            probs.append(f'{where}: {label}: unknown keyword {k.arg!r}')
        if k.arg in given:
            probs.append(f'{where}: {label}: {k.arg!r} given twice')
        given.add(k.arg)
    if not has_star and not has_dstar:
        miss = [r for r in required if r not in given]
        if miss:
            probs.append(f'{where}: {label}: missing {miss}')


def undefined_names(tree, rel, probs):
    bound = set(dir(builtins)) | {'__file__'}
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            bound.add(node.name)
            if isinstance(node, ast.FunctionDef):
                a = node.args
                for x in a.posonlyargs + a.args + a.kwonlyargs:
                    bound.add(x.arg)
                for x in (a.vararg, a.kwarg):
                    if x is not None:
                        bound.add(x.arg)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, (ast.Store, ast.Del)):
            bound.add(node.id)
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for al in node.names:
                bound.add((al.asname or al.name).split('.')[0])
        elif isinstance(node, ast.ExceptHandler) and node.name:
            bound.add(node.name)
        elif isinstance(node, ast.arg):
            bound.add(node.arg)
    for node in ast.walk(tree):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id not in bound:
            probs.append(f'{rel}:{node.lineno}: name {node.id!r} is never bound')


def main():
    kit = defs(parse(KIT))
    lib = defs(parse(LIB))
    probs = []
    ncalls = 0
    for rel in FILES:
        tree = parse(rel)
        own = defs(tree)
        undefined_names(tree, rel, probs)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            f = node.func
            where = f'{rel}:{node.lineno}'
            if isinstance(f, ast.Attribute):
                v = f.value
                if isinstance(v, ast.Name) and v.id == 'L':
                    table, key, label, skip = lib, f.attr, 'L.' + f.attr, False
                elif (isinstance(v, ast.Name) and v.id == 'K') or (
                        isinstance(v, ast.Attribute) and v.attr == 'K' and isinstance(v.value, ast.Name)
                        and v.value.id == 'L'):
                    table, key, label, skip = kit, f.attr, 'K.' + f.attr, False
                elif isinstance(v, ast.Name) and v.id == 'W':
                    table, key, label, skip = kit, 'Wing.' + f.attr, 'W.' + f.attr, True
                else:
                    continue
                if rel == LIB and isinstance(v, ast.Name) and v.id == 'L':
                    continue
                if key not in table:
                    probs.append(f'{where}: unknown function {label}')
                    continue
                ncalls += 1
                skip = skip or (key[:1].isupper() and '.' not in key)
                check_call(node, table[key], label, skip, probs, where)
            elif isinstance(f, ast.Name) and f.id in own:
                ncalls += 1
                check_call(node, own[f.id], f.id, False, probs, where)
    for p in probs:
        print('PROBLEM', p)
    print(f'STATIC CHECK calls={ncalls} problems={len(probs)}')
    return 1 if probs else 0


if __name__ == '__main__':
    sys.exit(main())
