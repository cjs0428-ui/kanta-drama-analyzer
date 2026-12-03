import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo')
from orig import *

D = '/home/user/kanta-drama-analyzer/creatives/meritz_100se_nonrenew_2026-11-23/review_image_meta_google/'
SRC = D + '소재_수정본/'
CARDS = [('컬렉션_카드1_5대질환관혈수술비.png', '컬렉션 카드1 · 5대 질환 관혈수술비'),
         ('컬렉션_카드2_가입할때보험료그대로.png', '컬렉션 카드2 · 가입할 때 보험료 그대로'),
         ('컬렉션_카드3_80·90·100세만기.png', '컬렉션 카드3 · 80·90·100세 만기')]


def chip(sh, txt, w=None):
    set_text(sh, txt)
    if w: geom(sh, w=w)


def add_kyo_row(prs_slide):
    t = [sh for sh in prs_slide.shapes if sh.has_table][0]
    n = len(t.table.rows)
    labels = [r.cells[0].text for r in t.table.rows]
    if any('협회' in l for l in labels):
        return t
    table_rows(t, n + 1)
    last = t.table.rows[n]
    set_text_shape_like(last.cells[0], '협회 심의필 번호', None, None, None)
    for c in list(last.cells)[1:]:
        c.text_frame.paragraphs[0]._p.getparent()  # keep structure
        for r in c.text_frame.paragraphs[0].runs:
            r.text = ''
    t.height = Emu(int(t.height * (n + 1) / n))
    return t


def mark_mockup(s, body_box, img_box, bar_boxes, img_sub, cards=None):
    """recolor 기존 번호 박스 → 파란 점선(준법), 이미지 → 빨간 실선(협회), 라벨+화살표."""
    for b in [body_box] + bar_boxes:
        line_style(b, BLUE, 2.5, dash=True)
    x, y, w, h = img_box
    frame(s, x, y, w, h, 'kyo', pad=0.03)
    LX, LW = 3.6, 3.35
    by = Emu(body_box.top).inches + Emu(body_box.height).inches / 2
    label(s, LX, by - 0.31, LW, 'jun', '준법심의 대상', '① 기본문구 · 협회심의 비대상')
    arrow(s, LX, by, Emu(body_box.left + body_box.width).inches + 0.03, by, 'jun')
    iy = y + h / 2
    label(s, LX, iy - 0.31, LW, 'kyo', '협회심의 대상', img_sub)
    arrow(s, LX, iy, x + w + 0.06, iy, 'kyo')
    if cards:
        cx, cy, cw, ch = cards
        frame(s, cx, cy, cw, ch, 'ref', pad=0.03)
        yy = cy + ch / 2
        label(s, LX, yy - 0.31, LW, 'ref', '카드 이미지 3종 (별도 페이지)', '협회심의 대상 → 심의원안3~5')
        arrow(s, LX, yy, cx + cw + 0.06, yy, 'ref')
    right = max(Emu(b.left + b.width).inches for b in bar_boxes)
    ty = max(Emu(b.top).inches + Emu(b.height).inches / 2 for b in bar_boxes)
    label(s, LX, ty - 0.31, LW, 'jun', '준법심의 대상', '② 제목 · ③ 행동유도 · 협회심의 비대상')
    arrow(s, LX, ty, right + 0.03, ty, 'jun')
    tb(s, 8.85, 1.36, 4.3, 0.34, [[('준법심의 대상 문구', {'bold': True, 'color': BLUE}), ('  ① 기본문구 ② 제목 ③ 행동유도', {'size': 9.5, 'color': GRAY})]],
       size=11.5, anchor='middle')
    legend(s, 8.85, 0.98)


def build(out, template=False, keep_expo=False):
    p = Presentation(D + '심의안_메타_100세_이미지(놀란메리·컬렉션)_정규심의.pptx')
    S = list(p.slides)
    # 1 cover: 협회 심의필 번호 행 추가
    add_kyo_row(S[0])
    # 3~5 증빙 및 가이드
    chip(find(S[2], '직사각형 7'), f'{TAG_EV} 매체 가이드', 3.9)
    EXP = K + 'expo/'
    for n, f in (() if keep_expo else (('그림 2', 'r1.png'), ('그림 5', 'r2.png'))):
        pc = find(S[3], n)
        set_blob(S[3], pc, EXP + f)
        pc.height = Emu(int(pc.width * 846 / 2700))
    chip(find(S[3], '직사각형 4'), f'{TAG_EV} 노출 지면 예시_메타' + ('(인스타그램)' if keep_expo else '(페이스북·인스타그램)'), 10.0)

    # 6 [심의원안1] 놀란메리 mockup
    s = S[5]
    for n in ('직사각형 13', '직사각형 20'):
        remove(find(s, n))
    chip(find(s, '직사각형 36'), '[심의원안1]')
    set_text(find(s, 'TextBox 15'), '소재명: 놀란메리 (단일 이미지 · 대표 사이즈 1080x1080)', size=11, color=BLACK)
    set_text(find(s, 'TextBox 21'), '※ 텍스트 vari, 이미지 내 색상·배경 변경, 사이즈 vari(1200x628·1080x1920 등)는 변경심의로 진행')
    pic = find(s, '그림 5')
    mark_mockup(s, find(s, '직사각형 45'), (0.5, 3.14, 2.45, 2.45), [find(s, '직사각형 26'), find(s, '직사각형 39')],
                '심의원안1 이미지 · 협회 심의필 포함')

    # 7 [심의원안1] 확대 버전 (대표 사이즈 1종)
    s = S[6]
    for n in ('Picture 39', 'TextBox 40', 'Picture 41', 'TextBox 42'):
        remove(find(s, n))
    chip(find(s, '직사각형 36'), '[심의원안1] 확대 버전', 2.6)
    pz = find(s, 'Picture 37')
    geom(pz, 4.2, 1.55, 4.6, 4.6)
    cap = find(s, 'TextBox 38')
    geom(cap, 4.2, 6.2, 4.6, 0.33)
    set_text(cap, '1080 x 1080 (대표 사이즈)')
    frame(s, 4.2, 1.55, 4.6, 4.6, 'kyo', pad=0.04)
    lab = label(s, 9.35, 3.54, 3.4, 'kyo', '협회심의 대상', '놀란메리 · 이미지 내 협회 심의필 기재')
    arrow(s, 9.35, 3.85, 8.88, 3.85, 'kyo')
    note = tb(s, 0.35, 6.72, 9.5, 0.34, '※ 1200x628 · 1080x1920 등 단순 사이즈 vari는 정규심의 제외 → 변경심의로 별도 접수', size=11, bold=True, color=RED)
    legend(s, 8.85, 0.98)
    enl = s

    # 8 [심의원안2] 컬렉션 메인 mockup
    s = S[7]
    for n in ('직사각형 20', '그림 4', '그룹 5', 'TextBox 12'):
        remove(find(s, n))
    chip(find(s, '직사각형 36'), '[심의원안2]')
    set_text(find(s, 'TextBox 15'), '소재명: 컬렉션 메인 · 4컷 만화 (대표 사이즈 1080x1080)', size=11, color=BLACK)
    set_text(find(s, 'TextBox 21'), '※ 컬렉션 하단 카드 3종은 이미지 1장 = 1페이지로 심의원안3~5에 별도 기재 / 조합 화면은 [증빙 및 가이드]')
    b45 = find(s, '직사각형 45'); geom(b45, h=0.74)
    mark_mockup(s, b45, (0.57, 2.79, 2.33, 2.33), [find(s, '직사각형 26'), find(s, '직사각형 39')],
                '심의원안2 · 컬렉션 메인 이미지', cards=(0.57, 5.18, 2.31, 0.75))

    # 9~12 확대 버전: 컬렉션 메인 + 카드 3종 (1장 = 1페이지)
    pages = [('컬렉션_메인_4컷만화.png', '[심의원안2] 확대 버전', '컬렉션 메인 · 4컷 만화')]
    pages += [(f, f'[심의원안{i + 3}]', n) for i, (f, n) in enumerate(CARDS)]
    new = []
    for f, tag, name in pages:
        ns = dup_slide(p, enl)
        chip(find(ns, '직사각형 36'), tag, 2.6 if '확대' in tag else 1.74)
        set_blob(ns, find(ns, 'Picture 37'), SRC + f)
        set_text(find(ns, 'TextBox 38'), f'{name} · 1080 x 1080')
        lb = [sh for sh in ns.shapes if sh.has_text_frame and sh.text_frame.text.startswith('협회심의 대상')][0]
        sub = name
        set_text(lb, [[('협회심의 대상', {'bold': True, 'size': 12})], [(sub, {'size': 9.5})]])
        nt = [sh for sh in ns.shapes if sh.has_text_frame and sh.text_frame.text.startswith('※ 1200x628')][0]
        if '카드' in name:
            k = name[6]
            set_text(nt, f'※ 컬렉션 하단 카드 {k}/3 · 기본문구·제목·행동유도(준법심의 대상)는 심의원안2와 동일 / 조합 화면은 [증빙 및 가이드]')
        else:
            set_text(nt, '※ 컬렉션 메인 이미지 확대 · 사이즈 vari는 정규심의 제외 → 변경심의로 별도 접수')
        new.append(ns)

    # 13 [증빙 및 가이드] 컬렉션 조합 노출 예시
    s = S[9]
    chip(find(s, '직사각형 4'), f'{TAG_EV} 컬렉션 조합 노출 예시 · 심의 대상 아님', 8.2)
    tb(s, 7.0, 2.4, 5.6, 2.6, [[('컬렉션 조합 노출 예시', {'bold': True, 'size': 14})], [('', {})],
                               [('· 상단 기본문구 → 준법심의 대상 (심의원안2)', {'color': BLUE})],
                               [('· 메인 이미지 4컷 만화 → 협회심의 대상 (심의원안2)', {'color': RED})],
                               [('· 하단 카드 3종 → 협회심의 대상 (심의원안3~5)', {'color': RED})],
                               [('· 제목 · 행동유도 → 준법심의 대상 (심의원안2)', {'color': BLUE})], [('', {})],
                               [('※ 최종 노출 화면 예시로 심의 대상이 아닙니다.', {'bold': True, 'color': GRAY})]], size=12)
    # 14 [증빙 및 가이드] 증빙
    s = S[10]
    c1 = find(s, 'Google Shape;991;g31935db2f39_1_1505', nth=0)
    chip(c1, f'{TAG_EV} 증빙자료', 2.6)
    c2 = find(s, 'Google Shape;991;g31935db2f39_1_1505', nth=1)
    chip(c2, '심의원안1 (6~7p) ‘65세 이상 1인당 병원비 2.4배’ 문구 증빙', 6.4)

    order = S[:7] + [S[7]] + new + [S[9], S[10]]
    reorder(p, order + [S[8]])
    delete_slide(p, S[8])
    compress(p)
    renumber(p)
    p.save(out)
    return p


if __name__ == '__main__':
    build(K + 'out2/심의안_메타_100세_이미지(놀란메리·컬렉션)_협회심의.pptx')
    print('ok')
