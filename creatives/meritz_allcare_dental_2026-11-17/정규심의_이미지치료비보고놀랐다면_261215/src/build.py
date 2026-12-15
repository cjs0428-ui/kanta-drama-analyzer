"""올케어치아 메타 이미지 '치료비 보고 놀랐다면' 정규심의 → 12월 협회심의 양식(심의안·첨부 분리)
usage: python3 build.py <원본 pptx> <out_dir>"""
import sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orig import *

SRC, OUT = sys.argv[1], sys.argv[2]
DATE = '261215'
PRE = '(에코)메리츠화재_올케어치아_메타(인스타그램·페이스북)_이미지치료비보고놀랐다면_정규심의'
HIST = ('<심의필 히스토리>\n문서번호 : \n접수 날짜 : \n심의완료 여부 : \n준법심의필 : \n준법심의 승인일자 : \n손해보험협회 심의필 : \n\n'
        '(신규 정규심의 건 · 기존 심의필 없음)')

EDIT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'edited')


def swap_edited(prs):
    # src/edited/<원본 이미지 md5[:10]>.png (make_edited.py 생성) 로 이미지 교체 → 심의안·첨부 원안 동시 반영
    import hashlib
    for part in prs.part.package.iter_parts():
        if part.partname.startswith('/ppt/media/'):
            f = os.path.join(EDIT, hashlib.md5(part.blob).hexdigest()[:10] + '.png')
            if os.path.exists(f) and str(part.partname).endswith('.png'):
                part._blob = open(f, 'rb').read()


p = Presentation(SRC)
swap_edited(p)
S = list(p.slides)
MA, EA, MB, EB, MC, EC = S[5], S[6], S[7], S[8], S[9], S[10]


def grp_pics(s):
    g = [sh for sh in s.shapes if sh.shape_type == 6][0]
    pics = sorted(g.shapes, key=lambda x: x.left)
    return g, [(pc.image.blob, pc.image.ext) for pc in pics]


def enl_pages(src, nm, caps):
    g, blobs = grp_pics(src)
    out = []
    for i, ((blob, ext), cap) in enumerate(zip(blobs, caps)):
        s = dup_slide(p, src)
        remove([sh for sh in s.shapes if sh.shape_type == 6][0])
        f = OUT + f'/_work/{nm}_{i+1}.{ext}'
        open(f, 'wb').write(blob)
        x, y, w = 4.17, 1.75, 5.0
        s.shapes.add_picture(f, Inches(x), Inches(y), Inches(w), Inches(w))
        for nm_ in ('직사각형 35', '직사각형 36', '직사각형 11'):
            sh_ = find(s, nm_)
            if sh_ is not None: remove(sh_)
        s._element.set('showMasterSp', '0')
        out.append(s)
    return out


def fix_mock(s, nm, coll=False):
    sh = find(s, '직사각형 11')
    if sh is not None:
        remove(sh)  # 부가설명 → 첨부 기획의도
    legend(s, 8.5, 1.0)
    pics = [x for x in s.shapes if x.shape_type == 13]
    if coll:
        # 좌측 미리보기 전체(커버+카드) 영역
        frame(s, 0.57, 2.79, 2.33, 3.06, 'kyo')
        frame(s, 3.19, 2.1, 5.12, 4.06, 'kyo')
        label(s, 3.3, 6.3, 4.9, 'kyo', '협회심의 대상', '커버·카드 이미지 4장 (각 장 확대 페이지 참조)')
    else:
        pc = pics[0]
        x, y, w = pc.left / 914400, pc.top / 914400, pc.width / 914400
        frame(s, x, y, w, w, 'kyo')
        label(s, 4.0, 3.9, 3.6, 'kyo', '협회심의 대상', f'{nm} 이미지 · 협회 심의필 포함')
        arrow(s, 4.0, 4.21, x + w + 0.06, 4.21, 'kyo')
        label(s, 4.0, 2.3, 3.6, 'jun', '준법심의 대상', '① 기본문구 · 협회심의 비대상')
        arrow(s, 4.0, 2.6, 3.05, 2.6, 'jun')
        label(s, 4.0, 5.95, 3.6, 'jun', '준법심의 대상', '② 제목 · ③ 행동유도 · 협회심의 비대상')
        arrow(s, 4.0, 6.26, 3.6, 6.26, 'jun')


os.makedirs(OUT + '/_work', exist_ok=True)
eA = enl_pages(EA, 'A', ['치료비 보고 놀랐다면 #1', '치료비 보고 놀랐다면 #2'])
eB = enl_pages(EB, 'B', ['잇몸질환 2,000만명 #1(뉴스)', '잇몸질환 2,000만명 #2'])
eC = enl_pages(EC, 'C', ['컬렉션 커버(웹툰)', '컬렉션 카드1 보철치료', '컬렉션 카드2 골라 담는', '컬렉션 카드3 온가족'])
order = eA + eB + eC
rest = [s for s in p.slides if all(s is not o for o in order)]
reorder(p, order + rest)
for s in rest:
    delete_slide(p, s)
for i, s in enumerate(p.slides):
    if i == 0:
        s.notes_slide.notes_text_frame.text = HIST
    elif s.has_notes_slide:
        s.notes_slide.notes_text_frame.text = ''
renumber(p)
fn = OUT + f'/{PRE}_심의안_{DATE}.pptx'
p.save(fn); print(fn, len(p.slides))

# ---------- 첨부: 기획의도(+부가설명) · 매체가이드 · 노출지면 · 컬렉션 노출예시 · 증빙
q = Presentation(SRC)
swap_edited(q)
Q = list(q.slides)
plan, guide, expo, cexpo, proof = Q[4], Q[2], Q[3], Q[11], Q[12]
fix_mock(Q[5], '치료비 보고 놀랐다면'); fix_mock(Q[7], '잇몸질환 2,000만명'); fix_mock(Q[9], '컬렉션', coll=True)
keep = [plan, guide, expo, cexpo, proof, Q[5], Q[7], Q[9]]
reorder(q, keep + [s for s in Q if all(s is not k for k in keep)])
for s in list(q.slides)[8:]:
    delete_slide(q, s)
t = [sh for sh in plan.shapes if sh.has_table][0]
n0 = len(t.table.rows)
table_rows(t, n0 + 1)
r = list(t.table.rows)[-1]
set_cell(r.cells[0], '부가 설명')
set_cell(r.cells[1], '등록한 이미지소재가 게재 지면에 맞게 사이즈 최적화되어 노출됩니다. 심의 받은 문구가 게재 지면에 맞게 사이즈 최적화되어 노출될 예정이며, '
         '1(기본문구)·2(제목)·3(행동유도) 영역에 심의 받은 문구가 적절하게 조합되어 사용될 예정입니다. '
         '다양한 DA 지면에서 카피를 활용하며(메타 세로형 vari 예정), 텍스트 vari 및 이미지 내 색상·배경, 매체 가이드에 따른 배너 사이즈 변경 등은 변경심의로 진행합니다.')
for s, ttl in [(guide, '[증빙 및 가이드] 매체 가이드'), (expo, '[증빙 및 가이드] 노출 지면 예시_메타'),
               (cexpo, '[증빙 및 가이드] 컬렉션 소재 노출 예시'), (proof, '[증빙 및 가이드] 증빙내용')]:
    for c in s.shapes:
        if c.has_text_frame and c.text_frame.text.strip() in ('매체 가이드', '노출 지면 예시_메타(인스타그램)', '11p 컬렉션 소재 노출 예시', '증빙내용'):
            set_text(c, ttl); c.width = Inches(6.2)
    if s.has_notes_slide: s.notes_slide.notes_text_frame.text = ''
for c in proof.shapes:
    if c.has_text_frame and c.text_frame.text.strip().startswith('8~9p'):
        c.width = Inches(6.2); set_text(c, '심의안 4~6p ‘잇몸질환 2,000만명’ 문구 증빙')
renumber(q)
fa = OUT + f'/{PRE}_첨부(기획의도·가이드·증빙)_{DATE}.pptx'
q.save(fa); print(fa)
