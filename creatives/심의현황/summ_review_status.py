import openpyxl, re, collections, sys
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
src, out = sys.argv[1], sys.argv[2]
wb = openpyxl.load_workbook(src, data_only=True)
ws = wb['심의 접수']
PRODS = ['보장분석', '100세건강', '올케어수술비', '올케어암', '올케어치아', '올바른맞춤간편']
rows = []
for i, r in enumerate(ws.iter_rows(min_row=41, max_row=ws.max_row, values_only=True), 41):
    if r[2] not in ('진행중', '확인필요'):
        continue
    fn, path = r[5] or '', str(r[6] or '')
    prod = next(p for p in PRODS if p in fn)
    if '영상' in fn or '6. 영상' in path or '9대16' in fn or '16대9' in fn:
        kind = '영상'
    else:
        kind = '이미지'  # 이미지 표기 · 캐러셀 · 1. 기획안(이미지) 경로
    med = [m for m in ('메타틱톡', 'DA(메타틱톡)', '메타', '틱톡', '구글') if f'_{m}' in fn]
    med = med[0] if med else ''
    med = {'DA(메타틱톡)': '메타·틱톡', '메타틱톡': '메타·틱톡'}.get(med, med)
    d = r[3].strftime('%Y-%m-%d') if hasattr(r[3], 'strftime') else str(r[3] or '')
    rows.append(dict(row=i, prod=prod, kind=kind, med=med, cls=r[1], date=d, fn=fn.strip(), status=r[2], st2=r[7] or ''))

B = Side(style='thin', color='BFBFBF'); BD = Border(B, B, B, B)
HF = PatternFill('solid', fgColor='C00000'); HFont = Font(bold=True, color='FFFFFF')
o = openpyxl.Workbook()
s = o.active; s.title = '보종별 요약'
s['A1'] = '보종별 이미지/영상 심의 진행 현황'; s['A1'].font = Font(bold=True, size=14)
s['A2'] = '기준: 심의 관리 시트 [심의 접수] 탭 · 심의 현황 = 진행중 (확인필요는 별도 열)'
s['A2'].font = Font(size=9, color='7F7F7F')
hdr = ['보종', '이미지', '영상', '진행중 합계', '확인필요 (영상)', '총계']
s.append([]); s.append(hdr)
cnt = collections.Counter((x['prod'], x['kind'], x['status']) for x in rows)
tot = [0] * 5
for p in PRODS:
    a = cnt[(p, '이미지', '진행중')]; b = cnt[(p, '영상', '진행중')]
    c = cnt[(p, '이미지', '확인필요')] + cnt[(p, '영상', '확인필요')]
    v = [a, b, a + b, c, a + b + c]
    tot = [x + y for x, y in zip(tot, v)]
    s.append([p] + [x or '-' for x in v])
s.append(['합계'] + tot)
for row in s.iter_rows(min_row=4, max_row=s.max_row):
    for c in row:
        c.border = BD; c.alignment = Alignment(horizontal='center', vertical='center')
for c in s[4]:
    c.fill = HF; c.font = HFont
for c in s[s.max_row]:
    c.font = Font(bold=True); c.fill = PatternFill('solid', fgColor='F2F2F2')
for col, w in zip('ABCDEF', (16, 10, 10, 13, 15, 10)):
    s.column_dimensions[col].width = w

d = o.create_sheet('상세 목록')
h2 = ['보종', '이미지/영상', '매체', '심의분류', '심의 현황', '전달 일자', '심의 접수 파일명', '상태', '원본 행']
d.append(h2)
order = {p: i for i, p in enumerate(PRODS)}
for x in sorted(rows, key=lambda x: (order[x['prod']], x['kind'] != '이미지', x['status'] != '진행중', x['date'])):
    d.append([x['prod'], x['kind'], x['med'], x['cls'], x['status'], x['date'], x['fn'], x['st2'], x['row']])
for c in d[1]:
    c.fill = HF; c.font = HFont; c.alignment = Alignment(horizontal='center')
for row in d.iter_rows(min_row=1, max_row=d.max_row):
    for c in row:
        c.border = BD
        if c.column != 7: c.alignment = Alignment(horizontal='center', vertical='center')
    if row[4].value == '확인필요':
        for c in row: c.fill = PatternFill('solid', fgColor='FFF2CC')
for col, w in zip('ABCDEFGHI', (13, 11, 10, 10, 10, 12, 92, 14, 8)):
    d.column_dimensions[col].width = w
d.freeze_panes = 'A2'
o.save(out)
for p in PRODS:
    print(p, cnt[(p,'이미지','진행중')], cnt[(p,'영상','진행중')], cnt[(p,'이미지','확인필요')]+cnt[(p,'영상','확인필요')])
print('total', tot, len(rows))
for x in rows: print(x['row'], x['prod'], x['kind'], x['med'], x['status'], x['fn'][:60])
