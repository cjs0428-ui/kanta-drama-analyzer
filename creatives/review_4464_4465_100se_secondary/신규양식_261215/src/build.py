"""4464(메타)/4465(틱톡) 보라초록세컨100세건강 → 협회심의 신규양식(12/08 가이드·12/09 메일) 심의안·첨부 분리
usage: python3 build.py  (소재·문구는 261113_수정_2 PPT 그대로, 양식만 이관)"""
import copy, io, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from orig import *
R = '/home/user/kanta-drama-analyzer/creatives/'
SRC = R + 'review_4464_4465_100se_secondary/'
TPL = R + '협회심의_접수양식_2026-12/협회심의_접수양식_%s_이미지.pptx'
OUT = SRC + '신규양식_261215/'; W = OUT + '_work/'; os.makedirs(W, exist_ok=True)
DATE = '261215'
NM = {'P': '보라 · 2056년까지 인상없는 비갱신형', 'G': '초록 · 비갱신형 100세 건강보험(특약)', 'D': '세컨보험 · 실비 말고 세컨보험도'}

def txb(src, dst, drop_first=False, relabel=None, size=None):
    new = copy.deepcopy(src._element.txBody); old = dst._element.txBody
    ps = new.findall(qn('a:p'))
    if drop_first: new.remove(ps[0])
    if relabel:
        for t in ps[0].iter(qn('a:t')):
            t.text = t.text.replace(relabel[0], relabel[1]); break
    if size:
        for r in new.iter():
            if r.tag in (qn('a:rPr'), qn('a:endParaRPr'), qn('a:defRPr')) and r.get('sz'): r.set('sz', str(int(size * 100)))
    old.getparent().replace(old, new)

def nm(s, pre):
    return [sh for sh in s.shapes if sh.name.startswith(pre)][0]

def hist(doc):
    return (f'<심의필 히스토리>\n문서번호 : {doc}\n접수 날짜 : 2026.11.13 (정규심의 접수) → 수정요청 반영 재접수 2026.12.15\n'
            '심의완료 여부 : 미완료 (수정요청 01~05 반영본)\n준법심의필 : \n준법심의 승인일자 : \n손해보험협회 심의필 : 미발급 (소재 내 OOOOOO 처리 예정)')

def mock_meta(s, src5, k, key, n):
    remove(find(s, '직사각형 11'))
    chip = find(s, '상단 박스'); set_text(chip, f'[심의원안{n}]')
    set_text(find(s, 'TextBox 15'), f'소재명: {NM[key]} (단일 이미지 · 대표 사이즈 1080x1080)')
    rights = [sh for sh in src5.shapes if sh.name.startswith('Google Shape;112') and sh.left > Inches(8)]
    rights.sort(key=lambda x: x.top); body = rights[k]
    left_src = [sh for sh in src5.shapes if sh.name.startswith('Google Shape;112') and sh.left < Inches(3)][0]
    g = sorted([sh for sh in s.shapes if sh.name.startswith('Google Shape;112')], key=lambda x: x.left)
    lsz = next((int(r.get('sz')) / 100 for r in left_src._element.txBody.iter(qn('a:rPr')) if r.get('sz')), 5.5)
    if k == 0: txb(left_src, g[0])
    else: txb(body, g[0], drop_first=True, size=lsz)
    txb(body, g[1], relabel=(f'{k+1})', '1)'))
    for sh in s.shapes:
        if sh.name.startswith('Google Shape;111'): set_text(sh, '메리츠화재, 100세 건강보험')
    # 우측 행동유도: 원본 3종(더 알아보기·지금 설치·다운로드) 그대로
    tctas = [sh for sh in s.shapes if sh.name.startswith('Google Shape;113') and sh.left > Inches(8)]
    for sh in tctas: remove(sh)
    for sh in src5.shapes:
        if sh.name.startswith('Google Shape;113') and sh.left > Inches(8):
            s.shapes._spTree.append(copy.deepcopy(sh._element))
    set_text(find(s, 'Rounded Rectangle 69'), [[('협회심의 대상', {'bold': True, 'size': 12})], [(f'{NM[key].split(" · ")[0]} 이미지 · 협회 심의필 포함', {'size': 9.5})]])

def mock_tt(s, src4, k, key, n):
    remove(find(s, '직사각형 11'))
    set_text(find(s, '상단 박스'), f'[심의원안{n}]')
    set_text(find(s, 'TextBox 15'), f'소재명: {NM[key]} (단일 이미지 · 대표 사이즈 1080x1920)')
    rights = sorted([sh for sh in src4.shapes if sh.name.startswith('Google Shape;112') and sh.left > Inches(8)], key=lambda x: x.top)
    body = rights[k]
    left_src = [sh for sh in src4.shapes if sh.name.startswith('Google Shape;112') and abs(sh.top - Inches(5.36)) < Inches(0.05)][0]
    lsz = next((int(r.get('sz')) / 100 for r in left_src._element.txBody.iter(qn('a:rPr')) if r.get('sz')), 6)
    if k == 0: txb(left_src, find(s, 'Rectangle 77'))
    else: txb(body, find(s, 'Rectangle 77'), drop_first=True, size=lsz)
    txb(body, nm(s, 'Google Shape;112'), relabel=(f'{k+1})', '1)'))
    set_text(find(s, 'Rectangle 78'), '자세히 알아보기')
    set_text(nm(s, 'Google Shape;113'), '자세히 알아보기')
    # 원본에 표시 이름 문구 없음 → ② 표시 이름 행 삭제, 행동유도를 ②로
    remove(nm(s, 'Google Shape;111')); remove(find(s, '타원 51'))
    set_text(find(s, '타원 56'), '2')
    set_text(find(s, 'Rectangle 73'), [[('준법심의 대상 문구  ', {'bold': True, 'color': BLUE}), ('① 광고 텍스트 ② 행동유도', {'size': 9, 'color': GRAY})]])
    set_text(find(s, 'Rounded Rectangle 69'), [[('협회심의 대상', {'bold': True, 'size': 12})], [(f'{NM[key].split(" · ")[0]} 이미지 · 협회 심의필 포함', {'size': 9.5})]])

def enl(s, key, n, img, size):
    set_text(find(s, '상단 박스'), f'[심의원안{n}] 확대 버전')
    pic = [sh for sh in s.shapes if sh.shape_type == 13][0]; set_blob(s, pic, img)
    lab = [sh for sh in s.shapes if sh.name.startswith('Rounded Rectangle')][0]
    set_text(lab, [[('협회심의 대상', {'bold': True})], [(f'{NM[key]} · 이미지 내 협회 심의필 기재', {})]])
    cap = [sh for sh in s.shapes if sh.has_text_frame and '대표 사이즈' in sh.text_frame.text][0]
    set_text(cap, f'{NM[key].split(" · ")[0]} · {size} (대표 사이즈)')

def build(doc, media, tplk, srcf, mock_idx, ads, mockfn, size, guide_fix, label):
    src = Presentation(SRC + srcf); S = list(src.slides)
    p = Presentation(TPL % tplk); T = list(p.slides)
    order = []
    pairs = [(T[5], T[6])] + [(dup_slide(p, T[5]), dup_slide(p, T[6])) for _ in ads[1:]]
    for n, ((key, k, img), (m, e)) in enumerate(zip(ads, pairs), 1):
        mockfn(m, S[mock_idx], k, key, n); set_blob(m, find(m, '그림 5'), img); enl(e, key, n, img, size)
        order += [m, e]
    rest = [s for s in p.slides if all(s is not o for o in order)]
    reorder(p, order + rest)
    for s in rest: delete_slide(p, s)
    for i, s in enumerate(p.slides):
        if i == 0: s.notes_slide.notes_text_frame.text = hist(doc)
        elif s.has_notes_slide: s.notes_slide.notes_text_frame.text = ''
    renumber(p)
    fn = OUT + f'{doc}_(에코)메리츠화재_{media}_정규심의_보라초록세컨100세건강_심의안_{DATE}.pptx'
    p.save(fn); print(fn, len(p.slides))
    # 첨부: 기획의도(+부가설명) · 매체가이드 · 노출지면 예시
    q = Presentation(TPL % tplk); Q = list(q.slides)
    plan, guide, expo = Q[4], Q[2], Q[3]
    reorder(q, [plan, guide, expo] + [s for s in Q if s not in (plan, guide, expo)])
    for s in list(q.slides)[3:]: delete_slide(q, s)
    srct = [sh for sh in S[mock_idx + 1].shapes if sh.has_table][0].table
    vals = {r.cells[0].text.strip(): r.cells[1].text for r in srct.rows}
    add = [sh for sh in S[mock_idx].shapes if sh.name == '직사각형 11'][0].text_frame.text
    t = [sh for sh in plan.shapes if sh.has_table][0]
    rows = [('타겟', vals['타겟']), ('소구점', vals['소구점']), ('기획 의도', vals['기획 의도']),
            ('소재 구성', label), ('부가 설명', add)]
    table_rows(t, len(rows) + 1)
    for r, (h, v) in zip(list(t.table.rows)[1:], rows):
        set_cell(r.cells[0], h, size=11, bold=True); set_cell(r.cells[1], v, size=10.5)
    t.left, t.top, t.width = Inches(0.6), Inches(0.9), Inches(12.1)
    t.table.columns[0].width = Inches(2.2); t.table.columns[1].width = Inches(9.9)
    for r, hh in zip(t.table.rows, [0.4, 0.55, 0.55, 0.6, 0.7, 0.9]):
        r.height = Inches(hh)
    guide_fix(q, S)
    for s in q.slides:
        if s.has_notes_slide: s.notes_slide.notes_text_frame.text = ''
    renumber(q)
    fa = OUT + f'{doc}_(에코)메리츠화재_{media}_정규심의_보라초록세컨100세건강_첨부(기획의도·가이드·증빙)_{DATE}.pptx'
    q.save(fa); print(fa)

def blobfile(sh, name):
    f = W + name; open(f, 'wb').write(sh.image.blob); return f

def gfix_meta(q, S):
    sl = list(q.slides)
    for i, (dst, srcs) in enumerate([(sl[1], S[2]), (sl[2], S[3])]):
        for sh in srcs.shapes:
            if sh.shape_type == 13:
                d = find(dst, sh.name)
                if d is not None: set_blob(dst, d, blobfile(sh, f'm{i}_{sh.name}.png'))

def gfix_tt(q, S):
    exp = list(q.slides)[2]
    sh = [x for x in S[2].shapes if x.shape_type == 13][0]
    set_blob(exp, find(exp, 'Picture 49'), blobfile(sh, 'tt_expo.png'))

I = SRC + '이미지_261215/'
build('2026-4464', '메타', '메타', '2026-4464_에코메리츠화재_메타_정규심의_보라초록세컨100세건강_261113_수정_2.pptx', 4,
      [('P', 0, I + 'P1_sq.png'), ('G', 0, I + 'G1_sq.png'), ('D', 1, I + 'D1_sq.png')], mock_meta, '1080 x 1080', gfix_meta,
      '심의원안1(1~2p) 보라 / 심의원안2(3~4p) 초록 / 심의원안3(5~6p) 세컨보험 — 각 소재 = 광고 문구 + 이미지 1장 (대표 1080x1080, 1080x1920 등 사이즈 vari는 변경심의)')
s65 = Presentation(SRC + '2026-4465_에코메리츠화재_틱톡_정규심의_보라초록세컨100세건강_261113_수정_2.pptx')
tD = [sh for sh in list(s65.slides)[3].shapes if sh.name == '그림 5'][0]
build('2026-4465', '틱톡', '틱톡', '2026-4465_에코메리츠화재_틱톡_정규심의_보라초록세컨100세건강_261113_수정_2.pptx', 3,
      [('P', 0, I + 'P2_tall.png'), ('G', 0, I + 'G2_tall.png'), ('D', 1, blobfile(tD, 'tt_D_tall.png'))], mock_tt, '1080 x 1920', gfix_tt,
      '심의원안1(1~2p) 보라 / 심의원안2(3~4p) 초록 / 심의원안3(5~6p) 세컨보험 — 각 소재 = 광고 텍스트 + 이미지 1장 (대표 1080x1920)')
