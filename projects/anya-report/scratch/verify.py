"""Сверка цифр презентации (build/data.json) с сырыми строками Excel (лист «Детализированный отчет»)."""
import json, os, sys, collections
import openpyxl
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
D = json.load(open(os.path.join(ROOT, 'build', 'data.json')))
wb = openpyxl.load_workbook(os.path.join(ROOT, 'source', 'detailed.xlsx'), read_only=True, data_only=True)
rows = [r for r in list(wb['Детализированный отчет'].iter_rows(values_only=True))[3:] if r[0] is not None]
SP = {'Терапевт': 'Терапевты', 'Кардиолог': 'Кардиологи', 'Невролог': 'Неврологи'}
bad = []
def chk(name, got, exp):
    if got != exp: bad.append(f'{name}: в презентации {exp}, по Excel {got}')
grp = lambda v: None if v is None else ('S' if v >= 9 else 'N' if v >= 7 else 'C')
def nps(vals):
    vals = [v for v in vals if v is not None]; n = len(vals)
    return n, sum(v <= 6 for v in vals), sum(7 <= v <= 8 for v in vals), sum(v >= 9 for v in vals), round((sum(v >= 9 for v in vals) - sum(v <= 6 for v in vals)) / n * 100)
COL = {'V': (11, 12, 13, 19, 20), 'D': (15, 16, 17, 22, 23)}
FQ = ['Регулярно назначаю его в своей практике', 'Назначаю время от времени', 'Не использую в своей практике']
REASONS = D['REASONS']
for code, sp in SP.items():
    R = [r for r in rows if r[3] == code]
    C = [r for r in R if r[2] == 'Завершён']
    chk(f'{sp} завершили', len(C), D['DONE'][D['SPEC'].index(sp)])
    for b, (cf, c1, cr1, c2, cr2) in COL.items():
        t = D['NPSTAB'][sp][b]
        n, cr, ne, su, v = nps([r[c1] for r in R]); chk(f'{sp} {b} NPS до', (n, cr, ne, su, v), tuple(t[0][:5]))
        n, cr, ne, su, v = nps([r[c2] for r in R]); chk(f'{sp} {b} NPS после', (n, cr, ne, su, v), tuple(t[1][:5]))
        for gi, f in enumerate(FQ):
            G = [r for r in C if r[cf] == f]
            exp = D['FREQ'][sp][b][gi]
            got = (len(G), round(len(G) / len(C) * 100), nps([r[c1] for r in G])[4], nps([r[c2] for r in G])[4])
            chk(f'{sp} {b} частота «{f}»', got, tuple(exp))
        tr = collections.Counter((grp(r[c1]), grp(r[c2])) for r in C if r[c1] is not None and r[c2] is not None)
        got = ((tr['C', 'S'], tr['C', 'N'], tr['C', 'C']), (tr['N', 'S'], tr['N', 'N'], tr['N', 'C']), tr['S', 'S'])
        exp = D['TRANS'][sp][b]; exp = (tuple(exp[0]), tuple(exp[1]), exp[2])
        chk(f'{sp} {b} переходы', got, exp)
        if tr['S', 'N'] or tr['S', 'C']: bad.append(f'{sp} {b}: сторонники, ушедшие вниз: {tr["S","N"]+tr["S","C"]}')
        for k, (cv, cr_, cond) in enumerate([(c1, cr1, 'S'), (c2, cr2, 'S'), (c1, cr1, 'NC'), (c2, cr2, 'NC')]):
            cnt = collections.Counter(r[cr_] for r in R if r[cv] is not None and grp(r[cv]) in cond)
            got = [cnt.get(x, 0) for x in REASONS]
            chk(f'{sp} {b} причины[{["драйв до","драйв после","барьер до","барьер после"][k]}]', got, D['DRB'][sp][b][k])
    # оценки материала
    a = [r[31] for r in C if r[31] is not None]; o = [r[32] for r in C if r[32] is not None]
    got = (round(sum(a) / len(a), 1), round(sum(x >= 9 for x in a) / len(a) * 100), round(sum(x <= 6 for x in a) / len(a) * 100),
           round(sum(o) / len(o), 1), round(sum(x >= 9 for x in o) / len(o) * 100), round(sum(x <= 6 for x in o) / len(o) * 100))
    chk(f'{sp} оценка материала', got, tuple(D['RATE'][sp]))
    # опрос (доля ответов, мультивыбор через «;»?)
    for key, col in [('props', 25), ('topics', 27), ('influence', 29)]:
        cnt = collections.Counter()
        for r in C:
            if r[col]:
                for x in str(r[col]).split(';'): cnt[x.strip()] += 1
        tot = sum(cnt.values())
        top = sorted(((round(v / tot * 100, 1), k) for k, v in cnt.items()), reverse=True)
        exp = sorted(D['SURVEY'][key][sp].values(), reverse=True)
        got = [p for p, _ in top][:len(exp)]
        chk(f'{sp} опрос {key} (%)', got, exp)
print('Расхождений:', len(bad)); print('\n'.join(bad))
