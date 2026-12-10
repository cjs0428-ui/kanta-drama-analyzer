"""올바른 맞춤간편건강보험 1:1 이미지 2종(E1 CTA 검색창 / E4 CTA 검색창·메리가족) 메타 정규심의 심의안·첨부 생성
- 12/08 협회심의 가이드(준법/협회 영역 구분) + 12/09 박영빈 대리 메일 기준:
  기획의도·부가설명은 첨부 PPT에만, 심의필 히스토리는 1페이지 노트에만
usage: python3 build_e14.py <base_img_pptx> <out_dir>
"""
import sys, os
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from orig import *
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from lxml import etree as _et

BASE, OUT = sys.argv[1], sys.argv[2]
R = '/home/user/kanta-drama-analyzer/creatives/meritz_simple_health_2026-11-24/simple_1x1_e/'
W = OUT + '/_work/'; os.makedirs(W, exist_ok=True)
DATE = '261210'
NAME = '메타(인스타그램·페이스북)'
AD = {
    1: dict(img=R + '맞춤간편_1x1_E1_CTA_검색창_최종(수정본).png', nm='CTA 검색창',
            body=['아파도, 약을 먹고 있어도 보험 가입이 고민되셨나요?🤔',
                  '3가지 질문으로 간편하게 가입을 검토할 수 있어요.',
                  '올바른 맞춤간편건강보험, 내 보험료부터 확인해 보세요!',
                  '(인수지침에 따라 가입이 제한될 수 있음)',
                  '※ 간편보험은 일반심사 상품보다 보험료가 높을 수 있으며, 심사 결과에 따라 가입이 제한될 수 있습니다.'],
            title='3가지 질문으로 내 보험료 확인하기'),
    2: dict(img=R + '맞춤간편_1x1_E4_CTA_캐릭터_최종(수정본).png', nm='CTA 검색창 · 메리가족',
            body=['병력 있어도, 약을 먹고 있어도 가입될까 걱정이라면?🤔',
                  '메리와 친구들이 알려드려요! 3가지 질문으로 간편하게 가입 검토🙌',
                  '올바른 맞춤간편건강보험, 내 보험료부터 확인해 보세요!',
                  '(인수지침에 따라 가입이 제한될 수 있음)',
                  '※ 간편보험은 일반심사 상품보다 보험료가 높을 수 있으며, 심사 결과에 따라 가입이 제한될 수 있습니다.'],
            title='3가지 질문으로 내 보험료 확인하기'),
}
CTA = '더 알아보기'
HIST = ('<심의필 히스토리>\n문서번호 : \n접수 날짜 : \n심의완료 여부 : \n준법심의필 : \n준법심의 승인일자 : \n손해보험협회 심의필 : \n\n'
        '(신규 정규심의 건 · 기존 심의필 없음)')


def sq1080(n):
    f = W + f'E{n}_1080.jpg'
    Image.open(AD[n]['img']).convert('RGB').resize((1080, 1080), Image.LANCZOS).save(f, quality=93)
    return f


p = Presentation(BASE)
S = list(p.slides)
MOCK1, ENL1 = S[5], S[6]
MOCK2, ENL2 = dup_slide(p, MOCK1), dup_slide(p, ENL1)


def fill_mock(s, n):
    a = AD[n]
    for nm in ('직사각형 11', '상단 박스'):  # 부가설명 → 첨부 / [심의원안N] 머리표 삭제
        sh = find(s, nm)
        if sh is not None: remove(sh)
    set_text(find(s, 'TextBox 15'), f'소재명: {a["nm"]} (단일 이미지 · 대표 사이즈 1080x1080)', size=10.5, color=BLACK)
    geom(find(s, 'TextBox 15'), w=8.6)
    set_text(find(s, 'TextBox 21'), '※ 텍스트 vari, 이미지 내 색상·배경 변경, 사이즈 vari(1200x628·1080x1920 등)는 변경심의로 진행')
    g = [sh for sh in s.shapes if sh.name.startswith('Google Shape;112')]
    left = min(g, key=lambda x: x.left); right = max(g, key=lambda x: x.left)
    set_text(left, a['body'], size=5.5)
    set_text(right, ['1)'] + a['body'])
    for sh in s.shapes:
        if sh.name.startswith('Google Shape;111'):
            set_text(sh, a['title'], size=6 if sh.left < Inches(3) else None)
        elif sh.name.startswith('Google Shape;113'):
            set_text(sh, CTA)
    set_blob(s, find(s, '그림 5'), sq1080(n))
    lb = find(s, startswith='협회심의 대상')
    if lb is not None:
        set_text(lb, [[('협회심의 대상', {'bold': True, 'size': 12})], [(f'{a["nm"]} 이미지 · 협회 심의필 포함', {'size': 9.5})]])


def fill_enl(s, n):
    a = AD[n]
    sh = find(s, '상단 박스')
    if sh is not None: remove(sh)
    tb(s, 0.15, 0.97, 8.6, 0.3, f'소재명: {a["nm"]} (단일 이미지 · 1080 x 1080) 확대', size=11, bold=True)
    set_blob(s, find(s, 'Picture 37'), sq1080(n))
    set_text(find(s, 'TextBox 38'), f'{a["nm"]} · 1080 x 1080 (대표 사이즈)')
    lb = find(s, 'Rounded Rectangle 40')
    set_text(lb, [[('협회심의 대상', {'bold': True})], [(f'{a["nm"]} · 이미지 내 협회 심의필 기재', {})]])


fill_mock(MOCK1, 1); fill_enl(ENL1, 1); fill_mock(MOCK2, 2); fill_enl(ENL2, 2)
order = [MOCK1, ENL1, MOCK2, ENL2]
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
fn = OUT + f'/(에코)메리츠화재_간편건강_{NAME}_정규심의_심의안_{DATE}.pptx'
p.save(fn); print(fn, len(p.slides))

# ---------- 첨부(기획의도·가이드·증빙)
q = Presentation(BASE)
Q = list(q.slides)
plan, guide, expo = Q[4], Q[2], Q[3]
reorder(q, [plan, guide, expo] + [s for s in Q if s not in (plan, guide, expo)])
for s in list(q.slides)[3:]:
    delete_slide(q, s)
t = [sh for sh in plan.shapes if sh.has_table][0]
rows = [
    ('타겟(공통)', '병력·투약 이력 때문에 보험 가입을 고민하는 40~60대 유병자·고령자 (메타: 인스타그램·페이스북)'),
    ('1~2p CTA 검색창', '아파도·약을 먹고 있어도 3가지 질문으로 간편하게 가입 검토가 가능함을 알리고, 검색창 형태 CTA로 내 보험료 확인을 유도하는 소재'),
    ('3~4p CTA 검색창 · 메리가족', '같은 메시지를 메리 캐릭터 3인 배경으로 친근하게 전달해, 검색창 형태 CTA로 내 보험료 확인을 유도하는 소재'),
    ('부가 설명', '등록한 이미지 소재가 게재 지면에 맞게 사이즈 최적화되어 노출되며, 심의 받은 문구가 게재 지면에 맞게 조합되어 노출됩니다.\n'
              '이미지 내 검색창은 디자인 요소이며 실제 입력 기능은 없습니다(클릭 시 랜딩 페이지로 이동).'),
    ('비고', '1~2p·3~4p는 각각 독립된 소재로 접수 (각 소재 = 광고 문구 + 이미지 1장)'),
]
table_rows(t, len(rows) + 1)


def _fill(cell, text, size, bold=False, align=PP_ALIGN.LEFT):
    tf = cell.text_frame
    for pp in list(tf.paragraphs)[1:]:
        pp._p.getparent().remove(pp._p)
    p0 = tf.paragraphs[0]
    for r in list(p0.runs):
        r._r.getparent().remove(r._r)
    pPr = p0._p.get_or_add_pPr()
    for ch in list(pPr):
        if ch.tag.split('}')[1] in ('buChar', 'buAutoNum', 'buFont', 'buNone'):
            pPr.remove(ch)
    pPr.set('marL', '0'); pPr.set('indent', '0')
    _et.SubElement(pPr, qn('a:buNone'))
    p0.alignment = align
    for i, ln in enumerate(text.split('\n')):
        if i:
            p0.add_line_break()
        r = p0.add_run(); r.text = ln; r.font.size = Pt(size); r.font.bold = bold
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = cell.margin_right = Inches(0.12)


for r, (h, v) in zip(list(t.table.rows)[1:], rows):
    _fill(r.cells[0], h, 10.5, True, PP_ALIGN.CENTER)
    _fill(r.cells[1], v, 10.5)
t.left, t.top, t.width = Inches(0.6), Inches(0.75), Inches(12.1)
t.table.columns[0].width = Inches(2.4); t.table.columns[1].width = Inches(9.7)
for r, h in zip(t.table.rows, [0.4, 0.55, 0.55, 0.55, 0.75, 0.5]):
    r.height = Inches(h)
for s in q.slides:
    if s.has_notes_slide:
        s.notes_slide.notes_text_frame.text = ''
renumber(q)
fa = OUT + f'/(에코)메리츠화재_간편건강_{NAME}_정규심의_첨부(기획의도·가이드·증빙)_{DATE}.pptx'
q.save(fa); print(fa)
