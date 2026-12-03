"""협회심의 접수 양식 v4: 매체별 이미지/영상 심의안 6종
- 메타 이미지 : tpl_v3.meta 결과 (사용자 확정 메타 양식 + 상단 박스 통일)
- 메타 영상   : 메타 이미지 양식 → 영상 (매체 가이드·노출 예시 영상용, 장면 구성 2장면/페이지)
- 구글 이미지 : tpl_v3.google 결과
- 구글 영상   : 구글 이미지 양식 → [심의원안2] 협회심의 영역을 영상 장면 구성으로
- 틱톡 영상   : 사용자 수정 틱톡 양식(tiktok_user_tpl.pptx) 기준, 장면 2개/페이지
- 틱톡 이미지 : 틱톡 영상 양식 → 이미지 (장면 구성 대신 확대 버전 1페이지)
"""
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo')
from tpl_v3 import *
import tpl_v3

TT_BASE = K + 'tiktok_user_tpl.pptx'
VA = K + 'vidassets/'
N_SCENES = 6


def section(p, media, kind):
    s = list(p.slides)[1]
    t = find(s, 'TextBox 1')
    set_text(t, [media, f'({kind} 심의안)'])
    geom(t, 2.92, 2.96, 7.49, 1.58)


def clear_shapes(s, keep):
    for sh in list(s.shapes):
        if sh.name not in keep:
            remove(sh)


def scene_col(s, x0, n, end=False):
    y0 = 1.45
    tb(s, x0, y0, 0.6, 0.38, f'S#{n}', size=11, bold=True, color=WHITE, fill=BLACK, align='center', anchor='middle',
       shape=MSO_SHAPE.OVAL, margin=0.0)
    tb(s, x0 + 0.7, y0 + 0.03, 3.0, 0.32, '협회심의 대상 (영상)', size=11, bold=True, color=RED, anchor='middle')
    ph = K + f'ph_scene_{n}_{int(end)}.png'
    placeholder_img(ph, 1080, 1920, ['엔드카드', '캡처 삽입'] if end else ['장면 캡처', '삽입'])
    cx, cy, cw, ch = x0, y0 + 0.5, 2.3, 4.09
    s.shapes.add_picture(ph, Inches(cx), Inches(cy), Inches(cw), Inches(ch))
    frame(s, cx, cy, cw, ch, 'kyo', pad=0.02)
    if end:
        tb(s, cx + 0.1, cy + ch - 0.55, cw - 0.2, 0.46, [[('엔드카드', {'bold': True, 'size': 11})], [('협회 심의필 기재 위치', {'size': 9})]],
           color=WHITE, fill=RED, align='center', anchor='middle', shape=MSO_SHAPE.ROUNDED_RECTANGLE, margin=0.02)
    tx, tw = x0 + 2.5, 3.6
    secs = [('[영상 내 텍스트]', '[엔드카드 텍스트 입력]\n' + KYO_PH if end else '[영상 내 텍스트 입력]'),
            ('[영상 내 나레이션]', '[나레이션 입력]'), ('[영상 내 모션 설명]', '[모션 설명 입력]')]
    y = cy
    for head, body in secs:
        tb(s, tx, y, tw, 0.28, head, size=11, bold=True)
        tb(s, tx, y + 0.3, tw, 0.98, body, size=10, color=GRAY, fill=RGBColor(0xF2, 0xF2, 0xF2))
        y += 1.37


def scene_pages(p, base, title):
    """base(본문 박스·범례만 남긴 슬라이드)로 2장면/페이지 장면 구성 페이지 생성. 반환: 페이지 리스트."""
    npg = (N_SCENES + 1) // 2
    pages = [base] + [dup_slide(p, base) for _ in range(npg - 1)]
    for k, sl in enumerate(pages):
        for j in range(2):
            n = k * 2 + j + 1
            if n <= N_SCENES:
                scene_col(sl, 0.35 + j * 6.5, n, end=(n == N_SCENES))
        tb(sl, 0.35, 6.95, 12.6, 0.32, '※ 장면 수에 맞게 페이지·장면을 추가/삭제해 주세요 (한 페이지 2장면) · 마지막 엔드카드에 손해보험협회 심의필 필수',
           size=11, bold=True, color=RED)
        header(sl, f'{title} ({k + 1}/{npg})')
    return pages


def guide_table(p):
    for s in p.slides:
        for sh in s.shapes:
            if sh.has_table and sh.table.rows[0].cells[0].text.strip() == '항목':
                return sh.table
    raise KeyError('guide')


def guide_row(p, old_label, new_label, text):
    t = guide_table(p)
    for row in t.rows:
        if row.cells[0].text.strip() == old_label:
            cell_set(row.cells[0], new_label)
            set_text_shape_like(row.cells[1], text.split('\n'), None, None, None)
            return
    raise KeyError(old_label)


# ======================================================================== META
def meta_image(out):
    tmp = O + '_tmp_meta_img.pptx'
    tpl_v3.meta(tmp)
    p = Presentation(tmp)
    section(p, '메타', '이미지')
    renumber(p)
    p.save(out)


def meta_video(out):
    tmp = O + '_tmp_meta_img.pptx'
    tpl_v3.meta(tmp)
    p = Presentation(tmp)
    S = list(p.slides)
    section(p, '메타', '영상')
    # 3 매체 가이드 (영상)
    s = S[2]
    set_blob(s, find(s, '그림 3'), VA + 'meta_s3_그림2.jpg'); geom(find(s, '그림 3'), 0.58, 1.68, 4.96, 4.84)
    set_blob(s, find(s, '그림 5'), VA + 'meta_s3_그림8.jpg'); geom(find(s, '그림 5'), 6.23, 1.05, 5.54, 5.6)
    replace_in_shape(find(s, 'TextBox 6'), 'update/image/instagram-story', 'update/video')
    # 4 노출 지면 예시 (영상)
    s = S[3]
    remove(find(s, '그림 5'))
    pc = find(s, '그림 2')
    set_blob(s, pc, VA + 'meta_s4_그림2.jpg'); geom(pc, 0.43, 1.99, 12.16, 3.82)
    set_text(find(s, '직사각형 48'), ['등록한 영상소재가 게재 지면에 맞게 자동으로 최적화되어 노출됩니다.',
                                    '소재 내 문구와 심의 번호가 잘리지 않도록 사이즈에 맞게 베리하여 사용할 예정입니다.'])
    # 6 [심의원안1] 목업 (영상)
    s = S[5]
    replace_in_shape(find(s, '직사각형 11'), '이미지소재', '영상소재')
    set_text(find(s, 'TextBox 15'), '소재명: [소재명] (영상 1편 · 대표 사이즈 1080x1920 · 00초)')
    set_text(find(s, 'TextBox 21'), '※ 영상 1편 = 1광고 · 텍스트 vari, 사이즈 vari 등은 변경심의로 진행')
    set_blob(s, find(s, '그림 5'), placeholder_img(K + 'ph_meta_vid.png', 1080, 1080, ['[심의원안1] 영상', '대표 장면 캡처 삽입', '엔드카드 협회 심의필']))
    set_text(find(s, 'Rounded Rectangle 69'), [[('협회심의 대상', {'bold': True, 'size': 12})],
                                              [('심의원안1 영상 · 엔드카드 협회 심의필 포함', {'size': 9.5, 'bold': False})]])
    # 7 확대 버전 → 영상 장면 구성
    s = S[6]
    clear_shapes(s, {'상단 띠 가림', '직사각형 35', 'Rectangle 43', 'Rectangle 44'})
    pages = scene_pages(p, s, '[심의원안1] 영상 장면 구성')
    # 8 증빙
    header(S[7], f'{TAG_EV} 증빙자료')
    guide_row(p, '캐러셀·컬렉션', '영상', '영상 1편 = 1광고 · 장면 캡처는 [심의원안N] 영상 장면 구성 페이지에 기재 (한 페이지 2장면)\n엔드카드에 협회 심의필 기재 · 대표 사이즈 외 사이즈 vari는 변경심의로 접수')
    guide_row(p, '메타 영역', '메타 영역', '상단 기본문구 · 하단 제목 · 행동유도 = 준법심의 대상 / 중간 영상 = 협회심의 대상')
    reorder(p, S[:6] + pages + S[7:])
    compress(p)
    renumber(p)
    p.save(out)


# ======================================================================== GOOGLE
def google_image(out):
    tmp = O + '_tmp_google_img.pptx'
    tpl_v3.google(tmp)
    p = Presentation(tmp)
    section(p, '구글 (Pmax)', '이미지')
    renumber(p)
    p.save(out)


def google_video(out):
    tmp = O + '_tmp_google_img.pptx'
    tpl_v3.google(tmp)
    p = Presentation(tmp)
    S = list(p.slides)
    section(p, '구글 (Pmax)', '영상')
    s = S[5]  # [심의원안2] 협회심의 영역
    clear_shapes(s, {'직사각형 35'})
    pages = scene_pages(p, s, '[심의원안2] 협회심의 영역 · 영상 장면 구성')
    guide_row(p, '반응형 (구글)', '반응형 (구글)',
              '제목 · 긴 제목 · 설명 = [심의원안1] 준법심의 영역 페이지 표 (노출지면 목록·노출조합 예시 포함)\n'
              '[심의원안2] 협회심의 영역 = 영상 장면 구성만 기재 (텍스트 표 없음) · 영상 1편 = 1광고 · 한 페이지 2장면')
    reorder(p, S[:5] + pages + S[6:])
    compress(p)
    renumber(p)
    p.save(out)


# ======================================================================== TIKTOK
def tt_fix_mockup(s):
    """사용자 수정본(표시 이름 삭제)에 맞춰 오른쪽 문구 목록도 ① 광고 텍스트 ② 행동유도로 정리."""
    for sh in list(s.shapes):
        if sh.name == 'Google Shape;111;g10803ec2c78_3_1' or sh.name == '타원 56':
            remove(sh)
    cta = find(s, 'Google Shape;113;g10803ec2c78_3_1')
    geom(cta, 9.47, 4.5)
    set_text(find(s, 'Rectangle 73'), [[('준법심의 대상 문구', {'bold': True, 'color': BLUE, 'size': 11}),
                                        ('  ① 광고 텍스트 ② 행동유도', {'size': 9, 'color': GRAY, 'bold': False})]])


def tiktok_video(out):
    p = Presentation(TT_BASE)
    S = list(p.slides)
    section(p, '틱톡', '영상')
    tt_fix_mockup(S[5])
    s = S[6]
    clear_shapes(s, {'상단 띠 가림', '직사각형 35', 'Rectangle 43', 'Rectangle 44'})
    pages = scene_pages(p, s, '[심의원안1] 영상 장면 구성')
    guide_row(p, '영상', '영상', '영상 1편 = 1광고 · 장면 캡처는 [심의원안N] 영상 장면 구성 페이지에 기재 (한 페이지 2장면)\n엔드카드에 협회 심의필 기재 · 9:16 외 사이즈 vari는 변경심의로 접수')
    guide_row(p, '틱톡 영역', '틱톡 영역', '① 광고 텍스트 · ② 행동유도(CTA) = 준법심의 대상 / 영상 = 협회심의 대상')
    reorder(p, S[:6] + pages + [S[8], S[9]] + [S[7]])
    delete_slide(p, S[7])
    compress(p)
    renumber(p)
    p.save(out)


def tiktok_image(out):
    p = Presentation(TT_BASE)
    S = list(p.slides)
    section(p, '틱톡', '이미지')
    # 매체 가이드
    set_text(find(S[2], 'TextBox 6'), ['틱톡 광고 가이드', 'https://ads.tiktok.com/help/', '',
                                       '- 게재 지면: TikTok 추천(For You) 피드 인피드 광고 (이미지 · 캐러셀)',
                                       '- 대표 사이즈 1종 정규심의 (예: 세로 9:16 1080×1920)',
                                       '- 화면 하단·우측에 표시 이름(계정명), 광고 텍스트, CTA 버튼, 아이콘 UI가 겹쳐 노출됨',
                                       '  → 주요 문구·고지·협회 심의필은 UI와 겹치지 않도록 배치 검토'])
    replace_in_shape(find(S[3], '직사각형 48'), '영상소재', '이미지소재')
    # [심의원안1] 목업 (이미지)
    s = S[5]
    tt_fix_mockup(s)
    replace_in_shape(find(s, '직사각형 11'), '영상소재', '이미지소재')
    set_text(find(s, 'TextBox 15'), '소재명: [소재명] (단일 이미지 · 대표 사이즈 1080x1920)')
    set_text(find(s, 'TextBox 21'), '※ 텍스트 vari, 이미지 내 색상·배경 변경, 사이즈 vari 등은 변경심의로 진행')
    set_blob(s, find(s, '그림 5'), placeholder_img(K + 'ph_tt_img.png', 1080, 1920, ['[심의원안1] 이미지 삽입', '대표 사이즈 1종', '협회 심의필 포함']))
    set_text(find(s, 'Rounded Rectangle 69'), [[('협회심의 대상', {'bold': True, 'size': 12})],
                                              [('심의원안1 이미지 · 협회 심의필 포함', {'size': 9.5, 'bold': False})]])
    # 장면 구성 → 확대 버전 1페이지
    s = S[6]
    clear_shapes(s, {'상단 띠 가림', '직사각형 35', 'Rectangle 43', 'Rectangle 44'})
    x, y, w, h = 5.37, 1.45, 2.6, 4.62
    s.shapes.add_picture(placeholder_img(K + 'ph_tt_img_big.png', 1080, 1920, ['[심의원안1] 이미지 삽입', '대표 사이즈 1종', '협회 심의필 포함']),
                         Inches(x), Inches(y), Inches(w), Inches(h))
    frame(s, x, y, w, h, 'kyo', pad=0.04)
    tb(s, x - 0.5, y + h + 0.08, w + 1.0, 0.33, '1080 x 1920 (대표 사이즈)', size=12, bold=True, align='center')
    label(s, 8.55, y + h / 2 - 0.31, 3.4, 'kyo', '협회심의 대상', '[소재명] · 이미지 내 협회 심의필 기재')
    arrow(s, 8.55, y + h / 2, x + w + 0.08, y + h / 2, 'kyo')
    header(s, '[심의원안1] 확대 버전')
    guide_row(p, '영상', '이미지', '이미지 1장 = 1페이지 · 대표 사이즈 1종만 정규심의 (확대 버전 1페이지)\n단순 사이즈 vari는 정규심의 제외 → 변경심의로 접수')
    guide_row(p, '틱톡 영역', '틱톡 영역', '① 광고 텍스트 · ② 행동유도(CTA) = 준법심의 대상 / 이미지 = 협회심의 대상')
    reorder(p, S[:7] + [S[8], S[9], S[7]])
    delete_slide(p, S[7])
    compress(p)
    renumber(p)
    p.save(out)


if __name__ == '__main__':
    meta_image(O + '협회심의_접수양식_메타_이미지.pptx')
    meta_video(O + '협회심의_접수양식_메타_영상.pptx')
    google_image(O + '협회심의_접수양식_구글_이미지.pptx')
    google_video(O + '협회심의_접수양식_구글_영상.pptx')
    tiktok_video(O + '협회심의_접수양식_틱톡_영상.pptx')
    tiktok_image(O + '협회심의_접수양식_틱톡_이미지.pptx')
    print('ok')
