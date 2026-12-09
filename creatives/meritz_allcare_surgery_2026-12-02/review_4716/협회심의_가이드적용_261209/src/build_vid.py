"""정규심의 영상 PPT(표지·구분·가이드·노출지면·심의원안·기획의도·장면) → 12/08 협회심의 파일 작성 가이드 적용
준법심의/협회심의 각각 [심의안] + [첨부(기획의도·가이드·증빙)] 생성
usage: python3 build_vid.py in.pptx 보종 상품명 문서번호 out_dir
"""
import copy, sys, os, re
from pptx import Presentation
from pptx.util import Inches

SRC, BOJONG, PROD, DOCNO, OUT = sys.argv[1:6]
DATE = '261209'
MEDIA = '메타(인스타그램·페이스북)'
os.makedirs(OUT, exist_ok=True)
LABELS = {'특이사항', '심의 원안'}


def remove(sh):
    sh._element.getparent().remove(sh._element)


def keep_slides(p, idx):
    lst = p.slides._sldIdLst
    els = list(lst)
    R = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
    for i, el in enumerate(els):
        if i not in idx:
            p.part.drop_rel(el.get(R))
            lst.remove(el)
    cur = {i: els[i] for i in idx}
    for el in list(lst):
        lst.remove(el)
    for i in idx:
        lst.append(cur[i])


def info(kind):
    return (f'<심의 정보>\n{kind} 접수 / {BOJONG}({PROD})\n\n'
            f'- 문서 번호 : {DOCNO}\n- 접수 날짜 : \n- 심의완료 여부 : \n- 준법심의필 : \n- 준법심의 승인일자 : \n'
            '- 손해보험협회 심의필 : ' + ('' if kind in ('협회심의', '정규심의') else '(협회심의 건만 기재)') + '\n')


def clean(t):
    return re.sub(r'\s*[\x0b/\n]\s*', ' ', t).strip()


def classify(p):
    S = list(p.slides)
    d = {}
    for i, s in enumerate(S):
        txt = [sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame]
        if any(t.startswith('S#') for t in txt):
            d.setdefault('scenes', []).append(i)
        elif '기획의도' in txt:
            d['plan'] = i
        elif '매체 가이드' in txt:
            d['guide'] = i
        elif any(t.startswith('노출 지면 예시') for t in txt):
            d['expo'] = i
        elif '기본문구' in txt:
            d['mock'] = i
    return d


def scene_ids(s):
    return sorted((sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame and re.fullmatch(r'S#\d+', sh.text_frame.text.strip())),
                  key=lambda x: int(x[2:]))


p0 = Presentation(SRC)
C = classify(p0)
tbl = [sh for sh in p0.slides[C['plan']].shapes if sh.has_table][0].table
PLAN = f'{clean(tbl.cell(1, 0).text)} — {clean(tbl.cell(1, 1).text)}'
allsc = [x for i in C['scenes'] for x in scene_ids(p0.slides[i])]
LAST = allsc[-1]
print(C, PLAN, LAST)


def build_review(kind):
    p = Presentation(SRC)
    S = list(p.slides)
    idx = ([C['mock']] if kind in ('준법심의', '정규심의') else []) + C['scenes']
    keep_slides(p, idx)
    for k, i in enumerate(idx):
        s = S[i]
        for sh in list(s.shapes):
            if sh.has_text_frame and (sh.text_frame.text.strip() in LABELS or sh.text_frame.text.startswith('등록한 영상소재가')):
                remove(sh)
        if i == C['mock']:
            body = ('*등록한 영상소재가 게재 지면에 맞게 사이즈 최적화되어 노출됩니다.\n'
                    '*심의 받은 문구가 게재 지면에 맞게 사이즈 최적화되어 노출될 예정입니다.\n'
                    '*① 기본문구 ② 제목 ③ 행동유도 영역에 심의 받은 문구를 조합하여 사용 예정입니다.\n')
            what = '광고 문구'
        else:
            ns = scene_ids(s)
            what = '영상 ' + (ns[0] if len(ns) == 1 else f'{ns[0]}~{ns[-1]}')
            body = (f'*영상 1편 = 광고 1개 (9:16 1080x1920, 총 {len(allsc)}장면 S#1~{LAST})\n'
                    '*장면별 영상 내 텍스트·나레이션·모션 설명은 장표 내 기재\n'
                    + (f'*마지막 엔드카드({LAST})에 손해보험협회 심의필 기재\n' if LAST in ns else '')
                    + '*등록한 영상소재가 게재 지면에 맞게 자동으로 최적화되어 노출되며, 소재 내 문구와 심의 번호가 잘리지 않도록 사이즈에 맞게 베리하여 사용할 예정입니다.\n')
        s.notes_slide.notes_text_frame.text = (info(kind) + f'\n<기획 의도>\n{PLAN}\n(해당 장표: {k + 1}p {what})\n\n<부가 설명>\n'
                                               + body + '*소재 게재 지면은 별도 첨부파일(기획의도·가이드·증빙) 내 가이드에 포함')
    fn = os.path.join(OUT, f'(에코)메리츠화재_{BOJONG}_{MEDIA}_{kind}_심의안_{DATE}.pptx')
    p.save(fn)
    return fn, len(idx)


def build_attach(kind, npg):
    p = Presentation(SRC)
    S = list(p.slides)
    keep_slides(p, [C['plan'], C['guide'], C['expo']])
    gf = [sh for sh in S[C['plan']].shapes if sh.has_table][0]
    t = gf.table
    t._tbl.append(copy.deepcopy(t._tbl.tr_lst[-1]))
    n = len(t.rows) - 1
    rng = (f'심의안 1p 광고 문구 · 2~{npg}p 영상 장면 구성(S#1~{LAST})' if kind in ('준법심의', '정규심의')
           else f'심의안 1~{npg}p 영상 장면 구성(S#1~{LAST})')
    for c, v in ((t.cell(n, 0), '해당 장표'), (t.cell(n, 1), rng), (t.cell(n, 2), '')):
        tf = c.text_frame
        for extra in list(tf.paragraphs)[1:]:
            extra._p.getparent().remove(extra._p)
        par = tf.paragraphs[0]
        for br in par._p.findall('{http://schemas.openxmlformats.org/drawingml/2006/main}br'):
            par._p.remove(br)
        runs = par.runs
        if runs:
            runs[0].text = v
            for r in runs[1:]:
                r._r.getparent().remove(r._r)
        else:
            par.text = v
    t.cell(n, 1).merge(t.cell(n, 2))
    t.rows[n].height = Inches(0.5)
    fn = os.path.join(OUT, f'(에코)메리츠화재_{BOJONG}_{MEDIA}_{kind}_첨부(기획의도·가이드·증빙)_{DATE}.pptx')
    p.save(fn)
    return fn


for kind in ('정규심의',):
    fn, npg = build_review(kind)
    print(fn, npg)
    print(build_attach(kind, npg))
