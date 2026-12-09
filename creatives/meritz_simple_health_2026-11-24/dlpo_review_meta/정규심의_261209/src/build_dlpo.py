"""간편건강 DLPO(정방형 A/B + 상세페이지 A/B) 메타 정규심의 심의안·첨부 생성
- 12/08 협회심의 가이드(준법/협회 영역 구분) + 12/09 박영빈 대리 메일 기준:
  기획의도·부가설명은 첨부 PPT에만(슬라이드 노트 중복 X), 심의필 히스토리는 1페이지 노트에만
usage: python3 build_dlpo.py <base_img_pptx> <out_dir>
"""
import sys, os, copy
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from orig import *

BASE, OUT = sys.argv[1], sys.argv[2]
R = '/home/user/kanta-drama-analyzer/creatives/meritz_simple_health_2026-11-24/'
W = OUT + '/_work/'; os.makedirs(W, exist_ok=True)
DATE = '261209'
NAME = '메타(인스타그램·페이스북)'

AD = {
    'A': dict(sq=R + 'dlpo_square/DLPO_간편건강_A_메리_정방형.png', lp=R + 'dlpo_longform/DLPO_간편건강_A_롱폼(916)_v2.png',
              nm='DLPO A · 메리',
              body=['아파도 가입이 될까? 고민되셨나요?🤔',
                    '혈압이 높아도, 병력이 있어도 간편심사로 가입을 검토할 수 있어요.',
                    '간편심사 기준으로 내 보험료부터 확인해 보세요!',
                    '(인수지침에 따라 가입이 제한될 수 있음)'],
              title='간편심사 보험료 확인하기'),
    'B': dict(sq=R + 'dlpo_square/DLPO_간편건강_B_메리가족_정방형.png', lp=R + 'dlpo_longform/DLPO_간편건강_B_롱폼(917)_v3.png',
              nm='DLPO B · 메리가족',
              body=['병력 있는데 건강체 될까?🤔',
                    '일반심사? 간편심사? 3가지 질문으로 간편하게 확인해요.',
                    '보험료부터 확인하고, 일반심사도 가능한지 전문 상담사와 함께 확인해 보세요🙌',
                    '(간편심사 통과 시 가입 가능 · 인수 거절 가능)'],
              title='3가지 질문으로 내 보험료 확인'),
}
CTA = '더 알아보기'
SEG = 6  # 상세페이지 분할 수 (페이지당 3컬럼 × 2페이지)

HIST = ('<심의필 히스토리>\n'
        '문서번호 / 접수 날짜 / 심의완료 여부 / 준법심의필 / 준법심의 승인일자\n'
        '손해보험협회 심의필\n\n'
        '(신규 정규심의 건 · 기존 심의필 없음)')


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
    chip(find(s, '상단 박스'), f'[심의원안{n}] 확대 버전', 2.6)
    set_blob(s, find(s, 'Picture 37'), sq1080(k))
    set_text(find(s, 'TextBox 38'), f'{a["nm"].split(" · ")[0]} 정방형 · 1080 x 1080 (대표 사이즈)')
    lb = find(s, startswith='협회심의 대상')
    set_text(lb, [[('협회심의 대상', {'bold': True, 'size': 12})], [(f'{a["nm"].split(" · ")[0]} · 이미지 내 협회 심의필 기재', {'size': 9.5})]])


def lp_pages(n, k):
    pages = []
    sg, (W0, H0) = segs(k)
    per = 3
    for pg in range(SEG // per):
        s = dup_slide(p, ENL)
        for nm in ('Picture 37', 'TextBox 38', 'Rectangle 39'):
            remove(find(s, nm))
        for sh in list(s.shapes):
            if sh.has_text_frame and sh.text_frame.text.startswith('협회심의 대상') and sh.name != 'Rectangle 44':
                if not sh.text_frame.text.startswith('■'):
                    remove(sh)
            if sh.shape_type == 9:
                remove(sh)
        chip(find(s, '상단 박스'), f'[심의원안{n}] 상세페이지 ({pg + 1}/{SEG // per})', 3.6)
        tb(s, 0.15, 0.97, 8.6, 0.3, f'소재명: {AD[k]["nm"].split(" · ")[0]} 상세페이지(랜딩) · 롱폼 단일 이미지 {W0} x {H0} · 위→아래 순서로 {SEG}분할 기재',
           size=11, bold=True)
        top, hmax = 1.62, 5.55
        cw = hmax * sg[0][1] / sg[0][2]
        gap = 0.32
        x0 = (13.333 - (3 * cw + 2 * gap)) / 2
        for j in range(per):
            i = pg * per + j
            f, w, h = sg[i]
            x = x0 + j * (cw + gap)
            ch = cw * h / w
            s.shapes.add_picture(f, Inches(x), Inches(top), Inches(cw), Inches(ch))
            frame(s, x, top, cw, ch, 'kyo', pad=0.03, lw=2.25)
            tb(s, x, top - 0.3, cw, 0.26, f'{i + 1} / {SEG}', size=10, bold=True, color=RED, align='center')
        tb(s, 0.35, 7.2, 12.6, 0.28,
           [[('협회심의 대상', {'bold': True, 'color': RED}),
             (f'  상세페이지 {k} 이미지 전체 · 하단 유의사항 내 협회 심의필 기재 (마지막 {SEG}/{SEG} 컷)' if pg == SEG // per - 1 else f'  상세페이지 {k} 이미지 전체 · 다음 장 이어짐', {'color': GRAY})]],
           size=10.5)
        pages.append(s)
    return pages


MOCK_B = dup_slide(p, MOCK); ENL_B = dup_slide(p, ENL)
fill_mock(MOCK, 1, 'A'); fill_enl(ENL, 1, 'A')
fill_mock(MOCK_B, 2, 'B'); fill_enl(ENL_B, 2, 'B')
LA = lp_pages(1, 'A'); LB = lp_pages(2, 'B')
order = [MOCK, ENL] + LA + [MOCK_B, ENL_B] + LB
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
npA = 2 + len(LA)

# ---------- 첨부(기획의도·가이드·증빙)
q = Presentation(BASE)
Q = list(q.slides)
plan, guide, expo = Q[4], Q[2], Q[3]
reorder(q, [plan, guide, expo] + [s for s in Q if s not in (plan, guide, expo)])
for s in list(q.slides)[3:]:
    delete_slide(q, s)
t = [sh for sh in plan.shapes if sh.has_table][0]
table_rows(t, 5)
rows = [
    ('타겟', '메타 지면(인스타그램·페이스북)에서 고혈압·당뇨 등 병력이나 나이 때문에 보험 가입을 고민하는 유병자·고령자'),
    ('소구점', '병력이 있어도 3가지 질문(간편심사)으로 가입을 검토할 수 있고, 보험료부터 확인한 뒤 일반심사 가능 여부도 상담사와 함께 확인'),
    ('기획 의도', '· [심의원안1] DLPO A: "아파도 가입이 될까?" 고민과 오해(혈압 높으면 가입 불가 / 증상 없으면 안 알려도 됨)를 메리 캐릭터로 바로잡고, '
                 '간편심사 기준 보험료 확인으로 유도 → 상세페이지 A에서 3가지 질문·보장 내용(특약)·가입 절차 안내\n'
                 '· [심의원안2] DLPO B: "병력 있는데 건강체 될까?" 질문에 3가지 질문으로 간편하게 확인하고 일반심사 가능 여부도 상담사와 함께 확인하도록 유도 '
                 '→ 상세페이지 B에서 일반심사·간편심사 비교, 보장 내용(특약)·가입 절차 안내'),
    ('해당 장표', f'심의안 1~{npA}p [심의원안1] DLPO A (광고 문구·정방형 이미지·상세페이지) · {npA + 1}~{2 * npA}p [심의원안2] DLPO B'),
]
for r, (h, v) in zip(list(t.table.rows)[1:], rows):
    set_cell(r.cells[0], h)
    set_cell(r.cells[1], v, size=9)
t.height = Inches(4.6)
for s in q.slides:
    if s.has_notes_slide:
        s.notes_slide.notes_text_frame.text = ''
renumber(q)
fa = OUT + f'/(에코)메리츠화재_간편건강DLPO_{NAME}_정규심의_첨부(기획의도·가이드·증빙)_{DATE}.pptx'
q.save(fa)
print(fa)
