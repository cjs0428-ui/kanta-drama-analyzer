from pptx.oxml.ns import qn
import copy
"""간편건강 DLPO(정방형 A/B + 상세페이지 A/B) 메타 정규심의 심의안·첨부 생성
- 12/08 협회심의 가이드(준법/협회 영역 구분) + 12/09 박영빈 대리 메일 기준:
  기획의도·부가설명은 첨부 PPT에만(슬라이드 노트 중복 X), 심의필 히스토리는 1페이지 노트에만
usage: python3 build_dlpo.py <base_img_pptx> <out_dir>
"""
import sys, os, copy, json
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from orig import *

BASE, OUT = sys.argv[1], sys.argv[2]
R = '/home/user/kanta-drama-analyzer/creatives/meritz_simple_health_2026-11-24/'
W = OUT + '/_work/'; os.makedirs(W, exist_ok=True)
DATE = '261209'
NAME = '메타(인스타그램·페이스북)'

AD = {
    'A': dict(sq=R + 'dlpo_square/DLPO_간편건강_A_메리_정방형.png', lp=R + 'dlpo_longform/DLPO_간편건강_A_롱폼(916)_v6.png',
              nm='DLPO A · 메리',
              body=['아파도 가입이 될까? 고민되셨나요?🤔',
                    '혈압이 높아도, 병력이 있어도 간편심사로 가입을 검토할 수 있어요.',
                    '간편심사 기준으로 내 보험료부터 확인해 보세요!',
                    '(인수지침에 따라 가입이 제한될 수 있음)'],
              title='간편심사 보험료 확인하기'),
    'B': dict(sq=R + 'dlpo_square/DLPO_간편건강_B_메리가족_정방형.png', lp=R + 'dlpo_longform/DLPO_간편건강_B_롱폼(917)_v7.png',
              nm='DLPO B · 메리가족',
              body=['병력 있는데 건강체 될까?🤔',
                    '일반심사? 간편심사? 3가지 질문으로 간편하게 확인해요.',
                    '보험료부터 확인하고, 일반심사도 가능한지 전문 상담사와 함께 확인해 보세요🙌',
                    '(간편심사 통과 시 가입 가능 · 인수 거절 가능)'],
              title='3가지 질문으로 내 보험료 확인'),
}
CTA = '더 알아보기'
SEG = 6  # 상세페이지 분할 수 (페이지당 3컬럼 × 2페이지)

HIST = ('<심의필 히스토리>\n문서번호 : \x0b접수 날짜 :\n심의완료 여부 : \n준법심의필 :\n준법심의 승인일자 :\n\n'
        '(신규 정규심의 건 · 기존 심의필 없음)')  # 12/09 사용자 수정본 그대로


def sq1080(k):
    f = W + f'{k}_1080.jpg'
    Image.open(AD[k]['sq']).convert('RGB').resize((1080, 1080), Image.LANCZOS).save(f, quality=92)
    return f


def segs(k):
    im = Image.open(AD[k]['lp']).convert('RGB')
    w, h = im.size
    out = []
    for i in range(SEG):
        y0, y1 = round(h * i / SEG), round(h * (i + 1) / SEG)
        f = W + f'{k}_lp{i + 1}.jpg'
        im.crop((0, y0, w, y1)).save(f, quality=88)
        out.append((f, w, y1 - y0))
    return out, (w, h)


def chip(sh, txt, w=None):
    set_text(sh, txt)
    if w: geom(sh, w=w)


p = Presentation(BASE)
S = list(p.slides)
MOCK, ENL = S[5], S[6]
for s in (MOCK, ENL):  # 부가설명 문구는 첨부로 → 장표에서 삭제
    sh = find(s, '직사각형 11')
    if sh is not None: remove(sh)


def fill_mock(s, n, k):
    a = AD[k]
    chip(find(s, '상단 박스'), f'[심의원안{n}]')
    set_text(find(s, 'TextBox 15'), f'소재명: {a["nm"]} (단일 이미지 · 대표 사이즈 1080x1080 · 랜딩: 상세페이지 {k})', size=10.5, color=BLACK)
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
    set_blob(s, find(s, '그림 5'), sq1080(k))
    lb = find(s, startswith='협회심의 대상')
    set_text(lb, [[('협회심의 대상', {'bold': True, 'size': 12})], [(f'심의원안{n} 이미지 · 협회 심의필 포함', {'size': 9.5})]])


def fill_enl(s, n, k):
    a = AD[k]
    remove(find(s, '상단 박스'))
    tb(s, 0.15, 0.97, 8.6, 0.3, f'소재명: {a["nm"]} 정방형 단컷 (단일 이미지 · 1080 x 1080)', size=11, bold=True)
    set_blob(s, find(s, 'Picture 37'), sq1080(k))
    set_text(find(s, 'TextBox 38'), f'{a["nm"].split(" · ")[0]} 정방형 · 1080 x 1080')
    for sh in list(s.shapes):
        if sh.name in ('Rectangle 39',) or sh.shape_type == 9 or (sh.has_text_frame and '협회심의 대상' in sh.text_frame.text):
            remove(sh)


CUTS = json.load(open(os.path.dirname(os.path.abspath(__file__)) + '/../cuts.json'))


def lp_pages(n, k):
    """상세페이지를 섹션/내용 블록 경계(cuts.json, CSS px)로 나눠 2단 배치 → 텍스트 가독성 우선"""
    im = Image.open(AD[k]['lp']).convert('RGB')
    W0, H0 = im.size
    sc = W0 / 800
    pages = []
    for gi, g in enumerate([CUTS[k]['thirds']]):  # 롱폼 1개 = 1장, 텍스트가 잘리지 않는 블록 경계에서 3분할
        grp = []
        for j, (a, b) in enumerate(g):
            f = W + f'{k}_sec{gi + 1}_{j + 1}.jpg'
            im.crop((0, round(a * sc), W0, min(H0, round(b * sc)))).save(f, quality=90)
            grp.append((f, b - a))
        s = dup_slide(p, ENL)
        for sh in list(s.shapes):
            if sh.name in ('Picture 37', 'TextBox 38', 'Rectangle 39', '상단 박스') or sh.shape_type == 9 or (
                    sh.has_text_frame and (sh.text_frame.text.startswith('소재명') or '협회심의 대상' in sh.text_frame.text)):
                remove(sh)
        tb(s, 0.15, 0.97, 9.5, 0.3, f'소재명: {AD[k]["nm"]} 상세페이지 롱폼 (단일 이미지 {W0} x {H0} · 왼쪽→오른쪽 순서로 3분할 배치)',
           size=11, bold=True)
        top, hmax, wmax, gap = 1.45, 5.85, 5.9, 0.6
        dims = []
        wu = min(wmax, hmax * 800 / max(hc for _, hc in grp))  # 3조각 동일 폭
        for f, hc in grp:
            w = wu
            dims.append((f, w, w * hc / 800))
        tot = sum(d[1] for d in dims) + gap * (len(dims) - 1)
        x = (13.333 - tot) / 2
        for f, w, h in dims:
            s.shapes.add_picture(f, Inches(x), Inches(top), Inches(w), Inches(h))
            fr = frame(s, x, top, w, h, 'ref', pad=0.0, lw=0.75)
            fr.line.dash_style = None; fr.line.color.rgb = RGBColor(0xC8, 0xC8, 0xC8)
            x += w + gap
        pages.append(s)
    return pages


for nm in ('Rectangle 43', 'Rectangle 44'):  # 준법/협회 범례 삭제: DLPO는 이미지만 접수, 영역 표기 없음
    sh = find(ENL, nm)
    if sh is not None: remove(sh)
ENL_B = dup_slide(p, ENL)
LA = lp_pages(1, 'A'); LB = lp_pages(2, 'B')
fill_enl(ENL, 1, 'A'); fill_enl(ENL_B, 2, 'B')
order = [ENL, ENL_B] + LA + LB  # 정방형 단컷 2종 먼저, 상세페이지 롱폼 2종 뒤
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
fn = OUT + f'/(에코)메리츠화재_간편건강DLPO_{NAME}_정규심의_심의안_{DATE}.pptx'
p.save(fn)
print(fn, len(p.slides))
npA = 1 + len(LA)  # (사용 안 함)

# ---------- 첨부(기획의도·가이드·증빙)
q = Presentation(BASE)
Q = list(q.slides)
plan, guide, expo = Q[4], Q[2], Q[3]
reorder(q, [plan, guide, expo] + [s for s in Q if s not in (plan, guide, expo)])
for s in list(q.slides)[3:]:
    delete_slide(q, s)
t = [sh for sh in plan.shapes if sh.has_table][0]
table_rows(t, 7)
rows = [
    ('타겟(공통)', '메타 지면(인스타그램·페이스북)에서 고혈압·당뇨 등 병력이나 나이 때문에 보험 가입을 고민하는 40~60대 유병자·고령자'),
    ('1p\nDLPO A\n정방형 단컷', '"아파도 가입이 될까?" 고민하는 메리 캐릭터로 공감을 유도하고, 혈압이 높아도 간편심사 기준으로 보험료를 확인할 수 있음을 안내. '
     '유병자가 흔히 갖는 오해 2가지(혈압 높으면 가입 자체가 안 된다 / 증상 없으면 안 알려도 된다)를 문답으로 바로잡아 '
     '간편심사로 가입 검토가 가능하다는 점과 질문별로 확인하고 알려야 한다는 올바른 고지 의무를 함께 전달'),
    ('2p\nDLPO B\n정방형 단컷', '"병력 있는데 건강체 될까?" 일반심사·간편심사 사이에서 고민하는 고객에게 3가지 질문으로 간편하게 확인할 수 있음을 제시. '
     '보험료부터 확인하고 일반심사 가능 여부는 전문 상담사와 함께 확인하도록 안내하며, '
     '간편심사 통과 시 가입 가능(인수 거절 가능) 조건을 함께 표기. 메리가족 캐릭터로 친근하게 전달'),
    ('3p\nDLPO A\n상세페이지 롱폼', '아파도·나이가 많아도 3가지 질문(간편고지)만 통과하면 가입할 수 있다는 점을 중심으로 구성. '
     '3가지 질문 → 가입 검토 대상(나이·고혈압·당뇨·약 복용) → 3대 질병 진단비(특약) → 다양한 선택 담보(특약) → 상담사 가입 조건 확인 절차 → 유의사항 순으로, '
     '40~60대 유병자가 간편심사 가입 조건과 보장 구성을 한 페이지에서 큰 글씨로 쉽게 이해하도록 기획'),
    ('4p\nDLPO B\n상세페이지 롱폼', '일반심사와 간편심사의 차이를 캐릭터 비교와 비교표(심사 방식·가입 조건·보험료·대상)로 보여주어, 내 조건에 맞는 심사 방식을 고를 수 있도록 구성. '
     '간편심사 3가지 질문 → 3대 질병 진단비(특약) → 다양한 선택 담보(특약) → 보험료 확인 후 상담사가 심사 방식 안내 → 유의사항 순으로 정보 전달'),
    ('비고', '심의안 1~4p는 각각 독립된 소재로 접수 / 이미지만 접수(광고 문구 없음)'),
]
from pptx.enum.text import PP_ALIGN
from pptx.enum.text import MSO_ANCHOR
from lxml import etree as _et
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
    lines = text.split('\n')
    for i, ln in enumerate(lines):
        if i:
            p0.add_line_break()
        r = p0.add_run(); r.text = ln; r.font.size = Pt(size); r.font.bold = bold
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = cell.margin_right = Inches(0.12)
for r, (h, v) in zip(list(t.table.rows)[1:], rows):
    _fill(r.cells[0], h, 10.5, True, PP_ALIGN.CENTER)
    _fill(r.cells[1], v, 10.5)
t.left, t.top, t.width = Inches(0.6), Inches(0.75), Inches(12.1)
t.table.columns[0].width = Inches(1.7); t.table.columns[1].width = Inches(10.4)
HT = [0.36, 0.55, 1.05, 1.05, 1.15, 1.05, 0.45]
for r, h in zip(t.table.rows, HT):
    r.height = Inches(h)
for s in q.slides:
    if s.has_notes_slide:
        s.notes_slide.notes_text_frame.text = ''
renumber(q)
fa = OUT + f'/(에코)메리츠화재_간편건강DLPO_{NAME}_정규심의_첨부(기획의도·가이드·증빙)_{DATE}.pptx'
q.save(fa)
print(fa)
