"""메리웹툰 심의안 → 협회심의 파일 작성 가이드(2026.12.08 박영빈 대리 최종 기준) 적용
매체별 준법심의/협회심의 각각 [심의안] + [첨부(기획의도·가이드·증빙)] 생성
"""
import copy, sys, os
from pptx import Presentation
from pptx.util import Inches

K = '/tmp/claude-0/s/942863869570/scratchpad/kt/'
T = '/tmp/claude-0/s/942863869570/scratchpad/toon/'
OUT = K + 'guide_out2/'
os.makedirs(OUT, exist_ok=True)
DATE = '261209'
MEDIA = {
    'meta': dict(src=T + '심의안_메타_메리웹툰_v2_6컷_보험료확인.pptx', att=K + 'meta_kyo.pptx', name='메타(인스타그램·페이스북)'),
    'tt': dict(src=T + '심의안_틱톡_메리웹툰_보험료확인.pptx', att=K + 'tt_kyo.pptx', name='틱톡(추천피드)'),
}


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
    # order
    cur = {i: els[i] for i in idx}
    for el in list(lst):
        lst.remove(el)
    for i in idx:
        lst.append(cur[i])


def notes(s, text):
    s.notes_slide.notes_text_frame.text = text


def info(kind):
    return (f'<심의 정보>\n{kind} 접수 / 간편건강(올바른맞춤간편보험)\n\n'
            '- 문서 번호 : \n- 접수 날짜 : \n- 심의완료 여부 : \n- 준법심의필 : \n- 준법심의 승인일자 : \n'
            '- 손해보험협회 심의필 : ' + ('' if kind in ('협회심의', '정규심의') else '(협회심의 건만 기재)') + '\n')


PLAN = ('당뇨 등 병력이 있으면 무조건 간편보험뿐이라고 생각하는 오해를 메리 캐릭터 웹툰 스토리로 보여주고, '
        '병력·투약 이력에 따라 일반심사 가능 여부가 달라질 수 있음을 안내해 상담으로 유도')


def strip_scene_title(s):
    for sh in list(s.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip() == '심의안_영상':
            remove(sh)
    for sh in list(s.shapes):
        if sh.top < Inches(0.05) and sh.height < Inches(0.7) and sh.width > Inches(13) and not (sh.has_text_frame and sh.text_frame.text.strip()):
            remove(sh)


def scene_range(s):
    ns = sorted(sh.text_frame.text for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.startswith('S#'))
    return ns


def build_review(tag, kind):
    m = MEDIA[tag]
    p = Presentation(m['src'])
    S = list(p.slides)
    idx = ([4] if kind in ('준법심의', '정규심의') else []) + [6, 7, 8, 9]
    pages = [S[i] for i in idx]
    keep_slides(p, idx)
    npg = len(pages)
    for k, s in enumerate(pages):
        if s is S[4]:
            for sh in list(s.shapes):
                if sh.has_text_frame and sh.text_frame.text.strip() == '심의 원안':
                    remove(sh)
                elif sh.has_text_frame and sh.text_frame.text.startswith('등록한 영상소재가'):
                    remove(sh)
            area = '① 기본문구 ② 제목 ③ 행동유도' if tag == 'meta' else '① 광고 텍스트 ② 표시 이름 ③ 행동유도'
            notes(s, info(kind) + f'\n<기획 의도>\n{PLAN}\n(해당 장표: {k + 1}p 광고 문구)\n\n<부가 설명>\n'
                  '*등록한 영상소재가 게재 지면에 맞게 사이즈 최적화되어 노출됩니다.\n'
                  '*심의 받은 문구가 게재 지면에 맞게 사이즈 최적화되어 노출될 예정입니다.\n'
                  f'*{area} 영역에 심의 받은 문구를 조합하여 사용 예정입니다.\n'
                  '*소재 게재 지면은 별도 첨부파일(기획의도·가이드·증빙) 내 가이드에 포함')
        else:
            strip_scene_title(s)
            ns = scene_range(s)
            rng = ns[0] if len(ns) == 1 else f'{ns[0]}~{ns[-1]}'
            end = 'S#7' in ns
            notes(s, info(kind) + f'\n<기획 의도>\n{PLAN}\n(해당 장표: {k + 1}p 영상 {rng})\n\n<부가 설명>\n'
                  '*영상 1편 = 광고 1개 (9:16 1080x1920, 총 7장면 S#1~S#7)\n'
                  '*장면별 영상 내 텍스트·나레이션·모션 설명은 장표 내 기재\n'
                  + ('*마지막 엔드카드(S#7)에 손해보험협회 심의필 기재\n' if end else '')
                  + '*등록한 영상소재가 게재 지면에 맞게 자동으로 최적화되어 노출되며, 소재 내 문구와 심의 번호가 잘리지 않도록 사이즈에 맞게 베리하여 사용할 예정입니다.\n'
                  '*소재 게재 지면은 별도 첨부파일(기획의도·가이드·증빙) 내 가이드에 포함')
    fn = OUT + f'(에코)메리츠화재_간편건강_{m["name"]}_{kind}_심의안_{DATE}.pptx'
    p.save(fn)
    return fn, npg


def build_attach(tag, kind, npg):
    m = MEDIA[tag]
    p = Presentation(m['att'])
    S = list(p.slides)
    keep_slides(p, [4, 2, 3])  # 기획의도, 매체 가이드, 노출 지면 예시
    s = S[4]
    tbl = [sh for sh in s.shapes if sh.has_table][0]
    t = tbl.table
    tr = copy.deepcopy(t._tbl.tr_lst[-1])
    t._tbl.append(tr)
    row = t.rows[len(t.rows) - 1]
    rng = (f'심의안 1p 광고 문구 · 2~{npg}p 영상 장면 구성(S#1~S#7)' if kind in ('준법심의', '정규심의')
           else f'심의안 1~{npg}p 영상 장면 구성(S#1~S#7)')
    for c, v in ((row.cells[0], '해당 장표'), (row.cells[1], rng)):
        tf = c.text_frame
        p0 = tf.paragraphs[0]
        for extra in list(tf.paragraphs)[1:]:
            extra._p.getparent().remove(extra._p)
        runs = p0.runs
        runs[0].text = v
        for r in runs[1:]:
            r._r.getparent().remove(r._r)
    tbl.height = tbl.height + Inches(0.6)
    fn = OUT + f'(에코)메리츠화재_간편건강_{m["name"]}_{kind}_첨부(기획의도·가이드·증빙)_{DATE}.pptx'
    p.save(fn)
    return fn


for tag in MEDIA:
    for kind in ('정규심의',):
        fn, npg = build_review(tag, kind)
        fa = build_attach(tag, kind, npg)
        print(fn, npg); print(fa)
