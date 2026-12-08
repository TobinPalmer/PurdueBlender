"""Assemble the Wetherill second-pass builder from builder_src/ parts and run static checks.

Usage (from the working copy):  python audit/wetherill_laboratory_of_chemistry/second_pass/tools/assemble_builder.py
Exit code 0 = assembled and clean; 1 = static problems (the output file is still written for inspection).
"""
import ast, builtins, dis, os, sys, types

ID = 'wetherill_laboratory_of_chemistry'
HERE = os.path.dirname(os.path.abspath(__file__))
WC = os.path.abspath(os.path.join(HERE, '..', '..', '..', '..'))
SRC = os.path.join(HERE, 'builder_src')
OUT = os.path.join(WC, 'modular', 'buildings', 'build_%s_second_pass.py' % ID)
PARTS = ['p1_core.py', 'p2_materials_mesh.py', 'p3a_facade_kit.py', 'p3b_faces.py', 'p4_pavilion.py',
         'p5_cornice_roof_courts.py', 'p5b_roof_equipment.py', 'p6a_interior_shell.py', 'p6b_interior_spaces.py', 'p6b1_hall200.py',
         'p6c1_lab_kit.py',
         'p6c2_lab_fit.py', 'p6c3_rooms_corridors.py', 'p6b2_commons_west.py', 'p6b3_court_rooms.py',
         'p6b4_library.py', 'p7_cleanup_main.py']


def walk_code(co):
    yield co
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            yield from walk_code(c)


def names_in_target(t):
    return [n.id for n in ast.walk(t) if isinstance(n, ast.Name)]


def main():
    chunks, origin = [], {}
    line = 1
    for p in PARTS:
        s = open(os.path.join(SRC, p), encoding='utf-8').read().replace('\r\n', '\n').rstrip('\n') + '\n\n\n'
        n = s.count('\n')
        origin[p] = (line, line + n - 1)
        line += n
        chunks.append(s)
    text = ''.join(chunks).rstrip('\n') + '\n'
    with open(OUT, 'w', encoding='utf-8', newline='\n') as f:
        f.write(text)
    print('assembled', OUT, '| lines', text.count('\n'), '| bytes', len(text.encode('utf-8')))
    rev = [a for a in sys.argv[1:] if a.startswith('r') and a[1:].isdigit()]
    if rev:
        cp = OUT[:-3] + '_%s.py' % rev[0]
        with open(cp, 'w', encoding='utf-8', newline='\n') as f:
            f.write(text)
        print('revision copy', cp)

    def where(lineno):
        for p, (a, b) in origin.items():
            if a <= lineno <= b:
                return '%s:%d' % (p, lineno - a + 1)
        return str(lineno)

    problems = 0
    tree = ast.parse(text)
    code = compile(text, OUT, 'exec')
    defined = set(dir(builtins))
    funcs, seen = {}, {}
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
            if node.name in seen and isinstance(node, ast.FunctionDef):
                print('DUPLICATE def %s at %s (first at %s)' % (node.name, where(node.lineno), seen[node.name]))
                problems += 1
            seen[node.name] = where(node.lineno)
            defined.add(node.name)
            if isinstance(node, ast.FunctionDef):
                funcs[node.name] = node.args
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            for a in node.names:
                defined.add((a.asname or a.name).split('.')[0])
        elif isinstance(node, ast.Assign):
            for t in node.targets:
                defined.update(names_in_target(t))
        elif isinstance(node, (ast.AnnAssign, ast.AugAssign)):
            defined.update(names_in_target(node.target))
        elif isinstance(node, (ast.For, ast.With, ast.If, ast.Try)):
            for sub in ast.walk(node):
                if isinstance(sub, ast.Name) and isinstance(sub.ctx, ast.Store):
                    defined.add(sub.id)
    for node in ast.walk(tree):
        if isinstance(node, ast.Global):
            defined.update(node.names)
    bad = {}
    for co in walk_code(code):
        for ins in dis.get_instructions(co):
            if ins.opname in ('LOAD_GLOBAL', 'LOAD_NAME') and isinstance(ins.argval, str) \
                    and ins.argval not in defined:
                ln = ins.positions.lineno if getattr(ins, 'positions', None) and ins.positions.lineno else \
                    co.co_firstlineno
                bad.setdefault(ins.argval, set()).add('%s in %s' % (where(ln), co.co_name))
    for k in sorted(bad):
        print('UNDEFINED global %r: %s' % (k, sorted(bad[k])[:4]))
        problems += 1
    # call signature check for top-level functions called by bare name
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in funcs):
            continue
        a = funcs[node.func.id]
        pos = [x.arg for x in a.posonlyargs + a.args]
        npos_min = len(pos) - len(a.defaults)
        star = any(isinstance(x, ast.Starred) for x in node.args) or any(k.arg is None for k in node.keywords)
        if star:
            continue
        npos = len(node.args)
        kw = [k.arg for k in node.keywords]
        kwonly = [x.arg for x in a.kwonlyargs]
        msg = None
        if a.vararg is None and npos > len(pos):
            msg = 'too many positional (%d > %d)' % (npos, len(pos))
        else:
            for k in kw:
                if k not in pos and k not in kwonly and a.kwarg is None:
                    msg = 'unknown keyword %r' % k
                elif k in pos[:npos]:
                    msg = 'keyword %r repeats a positional' % k
            filled = set(pos[:npos]) | set(kw)
            need = [x for x in pos[:npos_min] if x not in filled]
            need += [x.arg for x, d in zip(a.kwonlyargs, a.kw_defaults) if d is None and x.arg not in filled]
            if need and msg is None:
                msg = 'missing %s' % need
        if msg:
            print('CALL %s() at %s: %s' % (node.func.id, where(node.lineno), msg))
            problems += 1
    print('static check problems:', problems)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
