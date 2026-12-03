"""협회심의 접수 양식 v3
- 메타: 사용자 확정 양식(meta_user_tpl.pptx) 기준
- 구글: 사용자 확정 100세 PMAX 기반 양식(tpl_google_v3 결과) 기준
- 틱톡: 메타 확정 양식 구조·디자인 그대로 틱톡(영상)으로 변환
- 공통: 모든 내용 슬라이드 상단 박스를 동일 디자인(빨간 박스 · 흰색 굵은 16pt · 높이 0.49")으로 통일
"""
import sys, copy
sys.path.insert(0, '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo')
from orig import *
from pptx.util import Pt
from PIL import ImageFont
import tpl_google_v3

O = K + 'out2/'
META_BASE = K + 'meta_user_tpl.pptx'
TT_PIC = K + 'tt_expo.png'

HDR_XML = ('<p:sp xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" '
           'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">'
           '<p:nvSpPr><p:cNvPr id="9000" name="상단 박스"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
           '<p:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="3838575" cy="445770"/></a:xfrm>'
           '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:solidFill><a:srgbClr val="C00000"/></a:solidFill>'
           '<a:ln><a:noFill/></a:ln></p:spPr>'
           '<p:txBody><a:bodyPr wrap="none" lIns="91440" rIns="91440" rtlCol="0" anchor="ctr"/><a:lstStyle/>'
           '<a:p><a:pPr algn="ctr"/><a:r><a:rPr lang="ko-KR" altLang="en-US" sz="1600" b="1">'
           '<a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></a:rPr><a:t>x</a:t></a:r></a:p></p:txBody></p:sp>')
HFONT = ImageFont.truetype(FP % 'Bold', 160)
HDR_H = 445770
HDR_MIN_W = 4.2


def hdr_width(text):
    x0, _, x1, _ = HFONT.getbbox(text)
    return max(HDR_MIN_W, (x1 - x0) / 160 * 16 / 72 * 1.08 + 0.8)


def is_old_header(sh):
    t, l, h = Emu(sh.top).inches, Emu(sh.left).inches, Emu(sh.height).inches
    if sh.name == '상단 띠 가림':
        return False
    if sh.name == '상단 박스':
        return True
    if t < 0.12 and l < 0.4 and h < 0.9:
        return True
    if sh.name == '직사각형 36' and 0.9 < t < 1.0:  # 본문 안 심의원안 칩
        return True
    return False


def cover_band(slide):
    """레이아웃 상단 회색 띠(일부 레이아웃에만 존재)를 흰 박스로 덮어 모든 슬라이드 상단을 동일하게."""
    band = [sh for sh in slide.slide_layout.shapes
            if sh.shape_type == 1 and Emu(sh.top).inches < 0.05 and Emu(sh.width).inches > 13 and Emu(sh.height).inches < 1.2]
    if not band or any(sh.name == '상단 띠 가림' for sh in slide.shapes):
        return
    b = band[0]
    r = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, b.width, b.height + Inches(0.02))
    r.name = '상단 띠 가림'
    r.fill.solid(); r.fill.fore_color.rgb = WHITE; r.line.fill.background(); r.shadow.inherit = False
    tree = slide.shapes._spTree
    tree.remove(r._element); tree.insert(2, r._element)


def header(slide, text):
    cover_band(slide)
    for sh in list(slide.shapes):
        if is_old_header(sh):
            remove(sh)
    el = etree.fromstring(HDR_XML)
    el.find('.//' + qn('a:t')).text = text
    ids = [int(x.get('id')) for x in slide.shapes._spTree.iter(qn('p:cNvPr'))]
    el.find('.//' + qn('p:cNvPr')).set('id', str(max(ids + [1]) + 1))
    el.find('.//' + qn('a:ext')).set('cx', str(int(Inches(hdr_width(text)))))
    slide.shapes._spTree.append(el)


def cell_set(c, v):
    ps = c.text_frame.paragraphs
    for pp in ps[1:]:
        pp._p.getparent().remove(pp._p)
    rr = ps[0].runs
    rr[0].text = v
    for x in rr[1:]:
        x.text = ''


def to_front(slide, shapes):
    tree = slide.shapes._spTree
    for sh in shapes:
        tree.remove(sh._element); tree.append(sh._element)


def pick(slide, name, left_lt=None, left_gt=None):
    for sh in slide.shapes:
        if sh.name != name:
            continue
        l = Emu(sh.left).inches
        if left_lt is not None and l >= left_lt:
            continue
        if left_gt is not None and l <= left_gt:
            continue
        return sh
    raise KeyError(name)


def conn(c, x1, y1, x2, y2):
    c.begin_x, c.begin_y, c.end_x, c.end_y = Inches(x1), Inches(y1), Inches(x2), Inches(y2)


# ======================================================================== META
META_HDR = {2: f'{TAG_EV} 매체 가이드', 3: f'{TAG_EV} 노출 지면 예시_메타(인스타그램)', 4: '기획의도',
            5: '[심의원안1]', 6: '[심의원안1] 확대 버전', 7: None, 8: '[작성 가이드] 접수 시 삭제'}


def shift_notes(s):
    """심의원안 페이지 상단 빨간 안내문을 상단 박스 아래로."""
    for sh in s.shapes:
        if sh.name == '직사각형 11' and Emu(sh.top).inches < 0.4:
            geom(sh, x=HDR_MIN_W + 0.25, y=0.2, w=8.6, h=0.6)


def meta(out):
    p = Presentation(META_BASE)
    S = list(p.slides)
    for i, t in META_HDR.items():
        if t is None:  # 기존 문구 그대로
            t = [sh for sh in S[i].shapes if is_old_header(sh) and sh.has_text_frame][0].text_frame.text.strip()
        header(S[i], t)
    for i in (5, 6):
        shift_notes(S[i])
    geom(find(S[5], 'TextBox 15'), x=0.15); geom(find(S[5], 'TextBox 21'), x=0.15)
    renumber(p)
    p.save(out)


# ======================================================================== GOOGLE
GOOGLE_HDR = {2: f'{TAG_EV} 노출 지면 예시_구글 퍼포먼스맥스', 3: '기획의도', 4: '[심의원안1] 준법심의 영역',
              5: '[심의원안2] 협회심의 영역', 6: f'{TAG_EV} 증빙자료', 7: '[작성 가이드] 접수 시 삭제'}


def google(out):
    tmp = O + '_tmp_g3.pptx'
    tpl_google_v3.build(tmp)
    p = Presentation(tmp)
    S = list(p.slides)
    # 증빙 페이지 상단 박스는 Google Shape;982 (y=0), 페이지 번호 원(992)은 본문용이라 유지
    for i, t in GOOGLE_HDR.items():
        header(S[i], t)
    renumber(p)
    p.save(out)


# ======================================================================== TIKTOK
TT_GUIDE = ['틱톡 광고 가이드', 'https://ads.tiktok.com/help/article/video-ads-specifications?lang=ko', '',
            '- 게재 지면: TikTok 추천(For You) 피드 인피드 광고',
            '- 권장 비율: 세로 9:16 (최소 540×960px, 1080×1920px 제작)',
            '- 파일 형식: .mp4 / .mov 등',
            '- 화면 하단·우측에 표시 이름(계정명), 광고 텍스트, CTA 버튼, 아이콘 UI가 겹쳐 노출됨',
            '  → 주요 문구·고지는 UI와 겹치지 않도록 배치 검토']


def scene_col(s, x0, n, end=False):
    y0 = 1.5
    tb(s, x0, y0, 0.55, 0.36, f'S#{n}', size=10, bold=True, color=WHITE, fill=BLACK, align='center', anchor='middle',
       shape=MSO_SHAPE.OVAL, margin=0.0)
    tb(s, x0 + 0.62, y0 + 0.02, 2.6, 0.32, '협회심의 대상 (영상)', size=10.5, bold=True, color=RED, anchor='middle')
    ph = K + f'ph_tt_scene_{n}.png'
    placeholder_img(ph, 1080, 1920, ['장면 캡처', '삽입'] if not end else ['엔드카드', '캡처 삽입'])
    s.shapes.add_picture(ph, Inches(x0), Inches(y0 + 0.5), Inches(1.95), Inches(3.47))
    frame(s, x0, y0 + 0.5, 1.95, 3.47, 'kyo', pad=0.02)
    if end:
        tb(s, x0 + 0.08, y0 + 3.45, 1.79, 0.42, [[('엔드카드', {'bold': True, 'size': 10})], [('협회 심의필 기재 위치', {'size': 8})]],
           color=WHITE, fill=RED, align='center', anchor='middle', shape=MSO_SHAPE.ROUNDED_RECTANGLE, margin=0.02)
    tx = x0 + 2.05
    secs = [('[영상 내 텍스트]', '[엔드카드 텍스트 입력]\n' + KYO_PH if end else '[영상 내 텍스트 입력]'),
            ('[영상 내 나레이션]', '[나레이션 입력]'), ('[영상 내 모션 설명]', '[모션 설명 입력]')]
    y = y0 + 0.5
    for head, body in secs:
        tb(s, tx, y, 2.1, 0.26, head, size=10, bold=True)
        tb(s, tx, y + 0.27, 2.1, 0.82, body, size=9, color=GRAY, fill=RGBColor(0xF2, 0xF2, 0xF2))
        y += 1.19


def tiktok(out):
    p = Presentation(META_BASE)
    S = list(p.slides)
    # 2 구역 머리글
    set_text(find(S[1], 'TextBox 1'), '틱톡')
    # 3 매체 가이드
    s = S[2]
    for n in ('그림 3', '그림 5'):
        remove(find(s, n))
    g = find(s, 'TextBox 6')
    set_text(g, TT_GUIDE)
    geom(g, 0.58, 1.05, 11.5, 3.9)
    # 4 노출 지면 예시
    s = S[3]
    for n in ('그림 2', '그림 5'):
        remove(find(s, n))
    set_text(find(s, '직사각형 48'), ['등록한 영상소재가 게재 지면에 맞게 자동으로 최적화되어 노출됩니다.',
                                    '소재 내 문구와 심의 번호가 잘리지 않도록 사이즈에 맞게 베리하여 사용할 예정입니다.'])
    s.shapes.add_picture(TT_PIC, Inches(3.95), Inches(1.15), Inches(5.43), Inches(5.4))
    # 6 [심의원안1] 틱톡 목업
    s = S[5]
    set_text(find(s, '직사각형 11'), ['등록한 영상소재가 게재 지면에 맞게 사이즈 최적화되어 노출됩니다.',
                                    '심의 받은 문구가 게재 지면에 맞게 사이즈 최적화되어 노출될 예정입니다.',
                                    '1,2,3 영역에 심의 받은 문구가 적절하게 조합되어 사용될 예정입니다.'])
    set_text(find(s, 'TextBox 15'), '소재명: [소재명] (영상 1편 · 9:16 1080x1920 · 00초)')
    set_text(find(s, 'TextBox 21'), '※ 영상 1편 = 1광고 · 광고 텍스트 vari, 사이즈 vari 등은 변경심의로 진행')
    for sh in [find(s, '직사각형 16'), pick(s, 'Google Shape;112;g10803ec2c78_3_1', left_lt=3),
               find(s, 'Google Shape;110;g10803ec2c78_3_1'), pick(s, 'Google Shape;111;g10803ec2c78_3_1', left_lt=3),
               pick(s, 'Google Shape;113;g10803ec2c78_3_1', left_lt=3),
               find(s, '직사각형 63'), find(s, '직사각형 64'), find(s, '직사각형 65')]:
        remove(sh)
    vx, vy, vw, vh = 0.85, 1.75, 2.6, 4.62
    pic = find(s, '그림 5')
    set_blob(s, pic, placeholder_img(K + 'ph_tt_main.png', 1080, 1920, ['[심의원안1] 영상', '대표 장면 캡처 삽입', '9:16 · 1080x1920']))
    geom(pic, vx, vy, vw, vh)
    geom(find(s, 'Rectangle 66'), vx - 0.03, vy - 0.03, vw + 0.06, vh + 0.06)
    over = [tb(s, vx + 0.1, 4.95, 1.6, 0.26, '[표시 이름]', size=9, bold=True),
            tb(s, vx + 0.1, 5.29, 2.35, 0.52, '[광고 텍스트 입력]', size=9),
            tb(s, vx + 0.1, 5.9, 2.35, 0.32, '[CTA 입력]', size=9, bold=True, color=WHITE, fill=RGBColor(0x59, 0x59, 0x59),
               align='center', anchor='middle')]
    b2, b1, b3 = find(s, '직사각형 26'), find(s, '직사각형 45'), find(s, '직사각형 39')
    geom(b2, vx + 0.05, 4.93, 1.7, 0.3)
    geom(b1, vx + 0.05, 5.27, 2.45, 0.56)
    geom(b3, vx + 0.05, 5.87, 2.45, 0.38)
    c1, c2, c3 = find(s, '타원 47'), find(s, '타원 48'), find(s, '타원 49')
    geom(c2, 0.42, 4.89); geom(c1, 0.42, 5.36); geom(c3, 0.42, 5.87)
    to_front(s, [b1, b2, b3, c1, c2, c3])
    LX = 3.95
    l69, l67, l71 = find(s, 'Rounded Rectangle 69'), find(s, 'Rounded Rectangle 67'), find(s, 'Rounded Rectangle 71')
    geom(l69, x=LX, y=2.6); geom(l67, x=LX, y=4.25); geom(l71, x=LX, y=5.75)
    set_text(l69, [[('협회심의 대상', {'bold': True, 'size': 12})], [('심의원안1 영상 · 엔드카드 협회 심의필 포함', {'size': 9.5, 'bold': False})]])
    set_text(l67, [[('준법심의 대상', {'bold': True, 'size': 12})], [('① 광고 텍스트 · 협회심의 비대상', {'size': 9.5, 'bold': False})]])
    set_text(l71, [[('준법심의 대상', {'bold': True, 'size': 12})], [('② 표시 이름 · ③ 행동유도 · 협회심의 비대상', {'size': 9.5, 'bold': False})]])
    conn(find(s, 'Connector 70'), LX, 2.91, vx + vw + 0.06, 2.91)
    conn(find(s, 'Connector 68'), LX, 4.56, vx + 2.53, 5.55)
    conn(find(s, 'Connector 72'), LX, 6.06, vx + 2.53, 6.06)
    r112 = pick(s, 'Google Shape;112;g10803ec2c78_3_1', left_gt=3)
    replace_in_shape(r112, '[기본문구 입력]', '[광고 텍스트 입력]')
    set_text(pick(s, 'Google Shape;111;g10803ec2c78_3_1', left_gt=3), '[표시 이름 입력] ex) 메리츠화재')
    geom(pick(s, 'Google Shape;111;g10803ec2c78_3_1', left_gt=3), w=3.2)
    r113 = pick(s, 'Google Shape;113;g10803ec2c78_3_1', left_gt=3)
    set_text(r113, '[CTA 입력]'); geom(r113, w=1.3)
    r73 = find(s, 'Rectangle 73')
    set_text(r73, [[('준법심의 대상 문구', {'bold': True, 'color': BLUE, 'size': 11}),
                    ('  ① 광고 텍스트 ② 표시 이름 ③ 행동유도', {'size': 9, 'color': GRAY, 'bold': False})]])
    geom(r73, w=4.45)
    # 7 → 영상 장면 구성 (3장면 × 2페이지)
    s = S[6]
    for n in ('Picture 37', 'TextBox 38', 'Rectangle 39', 'Rounded Rectangle 40', 'Connector 41', '직사각형 11'):
        remove(find(s, n))
    s2 = dup_slide(p, s)
    for k, sl in enumerate((s, s2)):
        for j in range(3):
            n = k * 3 + j + 1
            scene_col(sl, 0.35 + j * 4.3, n, end=(n == 6))
        tb(sl, 0.35, 6.95, 12.6, 0.32, '※ 장면 수에 맞게 페이지·장면을 추가/삭제해 주세요 · 마지막 엔드카드에 손해보험협회 심의필 필수',
           size=11, bold=True, color=RED)
    # 8 증빙
    # 9 작성 가이드: 틱톡 행
    t = [sh for sh in S[8].shapes if sh.has_table][0].table
    for row in t.rows:
        lab = row.cells[0].text.strip()
        if lab == '캐러셀·컬렉션':
            cell_set(row.cells[0], '영상')
            set_text_shape_like(row.cells[1], ['영상 1편 = 1광고 · 장면 캡처는 [심의원안N] 영상 장면 구성 페이지에 기재',
                                               '엔드카드에 협회 심의필 기재 · 9:16 외 사이즈 vari는 변경심의로 접수'], None, None, None)
        if lab == '메타 영역':
            cell_set(row.cells[0], '틱톡 영역')
            cell_set(row.cells[1], '① 광고 텍스트 · ② 표시 이름 · ③ 행동유도(CTA) = 준법심의 대상 / 영상 = 협회심의 대상')
    hdrs = {2: f'{TAG_EV} 매체 가이드', 3: f'{TAG_EV} 노출 지면 예시_틱톡(추천 피드)', 4: '기획의도',
            5: '[심의원안1]', 6: '[심의원안1] 영상 장면 구성 (1/2)', 7: f'{TAG_EV} 증빙자료', 8: '[작성 가이드] 접수 시 삭제'}
    for i, txt in hdrs.items():
        header(S[i], txt)
    header(s2, '[심의원안1] 영상 장면 구성 (2/2)')
    shift_notes(S[5])
    geom(find(S[5], 'TextBox 15'), x=0.15); geom(find(S[5], 'TextBox 21'), x=0.15)
    reorder(p, S[:7] + [s2] + S[7:])
    compress(p)
    renumber(p)
    p.save(out)


if __name__ == '__main__':
    meta(O + '협회심의_접수양식_메타.pptx')
    google(O + '협회심의_접수양식_구글.pptx')
    tiktok(O + '협회심의_접수양식_틱톡.pptx')
    print('ok')
