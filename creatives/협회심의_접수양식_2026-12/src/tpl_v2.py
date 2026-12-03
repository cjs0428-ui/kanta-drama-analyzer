import sys, glob
sys.path.insert(0, '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo')
from orig import *
import meta_v2, google_v2

O = K + 'out2/'
BODY1 = '나이 들수록 늘어나는 병원비, 보험료까지 오를까 걱정되셨나요?'
GEN = [('메인 이미지 4컷 만화', '메인 이미지'), ('올바른 100세 건강보험', '상품명 입력'), ('놀란메리', '[소재명]'), ('컬렉션 메인 · 4컷 만화', '[컬렉션 메인 소재명]'),
       ('컬렉션 카드1 · 5대 질환 관혈수술비', '[카드1 소재명]'), ('65세 이상 1인당 병원비 2.4배', '[증빙 대상 문구]'),
       ('내 예상 보험료 확인하기', '[제목 입력]')]


def clear_body(prs, slides, keys, new):
    for i, s in enumerate(prs.slides):
        if i not in slides:
            continue
        for sh in s.shapes:
            if sh.has_text_frame and any(k in sh.text_frame.text for k in keys):
                t = sh.text_frame.text
                pre = '1)\n' if t.startswith('1)') else ''
                set_text(sh, (pre + new))


def cell_text(c, v, size=None, color=None):
    ps = c.text_frame.paragraphs
    for pp in ps[1:]:
        pp._p.getparent().remove(pp._p)
    rr = ps[0].runs
    if rr:
        rr[0].text = v
        for x in rr[1:]: x.text = ''
        r = rr[0]
    else:
        r = ps[0].add_run(); r.text = v
    if size: r.font.size = Pt(size)
    if color is not None: r.font.color.rgb = color


def cover_clear(s, product):
    for sh in s.shapes:
        if sh.has_table:
            for row in sh.table.rows:
                lab = row.cells[0].text
                v = KYO_PH if '협회' in lab else ('(  2026.    .    )' if '승인' in lab else '')
                cell_text(row.cells[1], v, size=9 if '협회' in lab else None, color=RED if '협회' in lab else None)


def note_cover(s):
    tb(s, 2.0, 6.75, 9.33, 0.4, '※ 양식 파일입니다. [  ] 표시 부분을 실제 내용으로 교체하고, 마지막 [작성 가이드] 페이지는 접수 시 삭제해 주세요.',
       size=11, bold=True, color=RED, align='center')


# ======================================================================== META
def tpl_meta():
    tmp = O + '_tmp_meta.pptx'
    meta_v2.build(tmp)
    p = Presentation(tmp)
    S = list(p.slides)
    # drop 카드2·3 pages (index 10, 11) – 카드 수만큼 복제해서 사용
    for s in (S[10], S[11]):
        delete_slide(p, s)
    S = list(p.slides)
    replace_all(p, GEN)
    # copy texts
    clear_body(p, range(len(S)), ['나이 들수록 늘어나는', '아침부터 날아온'], '[기본문구 입력] 준법심의 확정 문구 (줄바꿈 포함 실제 노출 문구 그대로)')
    # 기획의도 table
    for sh in S[4].shapes:
        if sh.has_table:
            for r, v in zip(list(sh.table.rows)[1:], ['[타겟 입력]', '[소구점 입력]', '[기획 의도 입력]']):
                cell_text(r.cells[1], v)
    # placeholders
    def lines(i, pic, r):
        if i == 3:
            return ['메타 광고 관리자 노출 미리보기 캡처 삽입 (실제 소재)']
        if i in (5, 6):
            return ['[심의원안1] 이미지 삽입', '대표 사이즈 1종', '협회 심의필 포함']
        if i == 7:
            return ['메인 이미지'] if r > 0.9 and pic.width > Inches(2) else ['카드']
        if i in (8, 9):
            return ['이미지 삽입', '대표 사이즈 1종', '협회 심의필 포함']
        if i == 10:
            return ['컬렉션 / 캐러셀', '최종 노출 화면 캡처']
        return ['증빙 자료 캡처 삽입', '(출처 페이지 · 해당 문구 표시)']
    ph_pictures(p, {3, 5, 6, 7, 8, 9, 10, 11}, lines)
    # card page note: 카드 수만큼 복제
    for sh in S[9].shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith('※ 컬렉션 하단 카드'):
            set_text(sh, '※ 캐러셀·컬렉션 카드는 1장 = 1페이지 · 카드 수만큼 이 페이지를 복제해 [심의원안N] 순번 기재 / 조합 화면은 [증빙 및 가이드]')
    # evidence text
    for sh in S[11].shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith('-기관'):
            set_text(sh, ['-기관: [자료 발표 기관]', '', '-자료명: [보도자료/통계명] (발표일) 페이지', '', '-내용: [소재 내 문구와 대응되는 원문 수치]', '', '-URL: [출처 링크]'])
    replace_all(p, [('심의원안1 (6~7p)', '심의원안N (np)')])
    note_cover(S[0])
    cover_clear(S[0], '')
    guide_slide(p, S[4], {'직사각형 3'}, '직사각형 3', '[작성 가이드] 접수 시 삭제',
                GUIDE_ROWS + [('메타 영역', '상단 기본문구 · 하단 제목 · 행동유도 = 준법심의 대상 / 중간 이미지·영상 = 협회심의 대상')])
    compress(p)
    renumber(p)
    p.save(O + '협회심의_접수양식_메타.pptx')


# ======================================================================== GOOGLE
def tpl_google():
    tmp = O + '_tmp_google.pptx'
    ph = placeholder_img(K + 'ph_g1080.png', 1080, 1080, ['[심의원안2] 이미지 삽입', '대표 사이즈 1종', '협회 심의필 포함'])
    google_v2.build(tmp, img=ph, name='[소재명]')
    p = Presentation(tmp)
    S = list(p.slides)
    replace_all(p, GEN)
    # 텍스트 표 → 입력칸
    for sh in S[4].shapes:
        if sh.has_table:
            for k, row in enumerate(list(sh.table.rows)[1:], 1):
                c = row.cells[1]
                if c.text_frame.paragraphs[0].runs:
                    rr = c.text_frame.paragraphs[0].runs; rr[0].text = f'[심의 문구 {k} 입력]'
                    for x in rr[1:]: x.text = ''
    clear_body(p, [3, 4], ['나이 들수록 늘어나는'], '[기본문구 / 설명 입력]')
    ph_pictures(p, {3, 4}, lambda i, pic, r: ['이미지'])
    ph_pictures(p, {6}, lambda i, pic, r: ['증빙 자료 캡처 삽입', '(출처 페이지 · 해당 문구 표시)'])
    for sh in S[6].shapes:
        if sh.has_text_frame and sh.text_frame.text.startswith('-기관'):
            set_text(sh, ['-기관: [자료 발표 기관]', '-자료명: [보도자료/통계명] (발표일) 페이지', '-내용: [소재 내 문구와 대응되는 원문 수치]', '-URL: [출처 링크]'])
        if sh.has_text_frame and sh.text_frame.text.startswith('https://'):
            set_text(sh, '[출처 URL]')
    replace_all(p, [('6p', 'np'), ('심의원안2 ‘[증빙 대상 문구]’', '심의원안N ‘[증빙 대상 문구]’')], slides={6})
    note_cover(S[0])
    cover_clear(S[0], '')
    guide_slide(p, S[2], {'직사각형 4'}, '직사각형 4', '[작성 가이드] 접수 시 삭제',
                GUIDE_ROWS + [('반응형 (구글)', '광고 제목 · 긴 광고 제목 · 설명 = [심의원안1] 준법심의 영역 페이지에 표로 정리\n협회심의 영역 페이지에는 이미지만 기재 (텍스트 표 삭제) · 이미지 1장 = 1페이지')])
    compress(p)
    renumber(p)
    p.save(O + '협회심의_접수양식_구글.pptx')


# ======================================================================== TIKTOK
def tpl_tiktok():
    f = glob.glob('/home/user/kanta-drama-analyzer/creatives/review_4715_bojang_unconfirmed_purple/*틱톡*261202_수정.pptx')[0]
    p = Presentation(f)
    S = list(p.slides)
    # cover
    set_text(find(S[0], 'Google Shape;92;p1'), '상품명 입력')
    cover_clear(S[0], '')
    note_cover(S[0])
    # 매체가이드
    set_text(find(S[2], 'TextBox 3'), f'{TAG_EV} 매체가이드'); geom(find(S[2], 'TextBox 3'), w=5.5)
    # [심의원안1] overview
    s = S[3]
    set_text(find(s, '직사각형 36'), '[심의원안1]')
    for sh in list(s.shapes):
        if sh.has_text_frame and sh.text_frame.text.strip() == '다운로드':
            remove(sh)
    for sh in s.shapes:
        if sh.has_text_frame and '보험체크' in sh.text_frame.text:
            set_text(sh, '[광고문구 입력] 준법심의 확정 문구')
        if sh.has_text_frame and sh.text_frame.text.strip() == '자세히 알아보기':
            set_text(sh, '[CTA 입력]')
    for n in ('직사각형 45', '직사각형 39'):
        line_style(find(s, n), BLUE, 2.5, dash=True)
    frame(s, 1.0, 2.17, 2.43, 4.36, 'kyo', pad=0.03)
    label(s, 4.4, 2.9, 3.4, 'kyo', '협회심의 대상', '영상 (1편 = 1광고) · 엔드카드 협회 심의필')
    arrow(s, 4.4, 3.21, 3.5, 3.21, 'kyo')
    label(s, 8.75, 5.4, 3.6, 'jun', '준법심의 대상', '① 광고문구 · 협회심의 비대상')
    label(s, 8.75, 6.42, 3.6, 'jun', '준법심의 대상', '② CTA 버튼 · 협회심의 비대상')
    tb(s, 4.4, 4.75, 4.3, 0.34, [[('준법심의 대상 문구', {'bold': True, 'color': BLUE}), ('  ① 광고문구 ② CTA', {'size': 9.5, 'color': GRAY})]], size=11.5)
    tb(s, 1.85, 0.97, 6.5, 0.32, '소재명: [영상 소재명] (1080x1920 · 00초)', size=11, bold=True)
    legend(s, 8.85, 0.98)
    # 기획의도
    s = S[4]
    set_text(find(s, 'Google Shape;982;g31935db2f39_1_1452'), f'{TAG_EV} 기획의도')
    for sh in s.shapes:
        if sh.has_table:
            for c, v in zip(sh.table.rows[1].cells, ['[소구점 입력]', '[메시지 입력]', '[스크립트 / 나레이션 입력]']):
                cell_text(c, v)
    # scenes
    for k, s in enumerate(S[5:8]):
        set_text(find(s, 'Google Shape;990;g31935db2f39_1_1505'), '[심의원안1]'); geom(find(s, 'Google Shape;990;g31935db2f39_1_1505'), w=1.35)
        for sh in s.shapes:
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text
            if sh.name.startswith('Google Shape;993'):
                if k == 2 and sh.left > Inches(9):
                    set_text(sh, ['[엔드카드 텍스트 입력]', '', '[고지문구 입력] 주장 문구와 같은 화면 · 유사 크기', '', KYO_PH], size=9)
                else:
                    set_text(sh, '[영상 내 텍스트 입력]')
            elif sh.name.startswith('Google Shape;997'):
                set_text(sh, '[나레이션 입력]')
            elif sh.name.startswith('Google Shape;995'):
                set_text(sh, '[모션 설명 입력]')
        for pic in [x for x in s.shapes if x.shape_type == 13]:
            x, y, w, h = (Emu(v).inches for v in (pic.left, pic.top, pic.width, pic.height))
            frame(s, x, y, w, h, 'kyo', pad=0.03)
        tb(s, 0.85, 1.5, 2.3, 0.3, '협회심의 대상 (영상)', size=10, bold=True, color=RED)
        tb(s, 7.5, 1.5, 2.3, 0.3, '협회심의 대상 (영상)', size=10, bold=True, color=RED)
        if k == 2:
            pics = [x for x in s.shapes if x.shape_type == 13]
            last = max(pics, key=lambda x: x.left)
            x, y, w, h = (Emu(v).inches for v in (last.left, last.top, last.width, last.height))
            label(s, x + 0.1, y + h - 0.55, w - 0.2, 'kyo', '엔드카드', '협회 심의필 기재 위치', h=0.5)
    ph_pictures(p, {3, 5, 6, 7}, lambda i, pic, r: ['씬 캡처', '삽입'] if i != 3 else ['영상 대표', '캡처 삽입'])
    # 증빙 page (기획의도 복제)
    ev = dup_slide(p, S[4])
    set_text(find(ev, 'Google Shape;982;g31935db2f39_1_1452'), f'{TAG_EV} 증빙자료')
    for sh in ev.shapes:
        if sh.has_table:
            for c, v in zip(sh.table.rows[0].cells, ['증빙 대상', '출처 (기관 · 자료명 · 발표일 · 페이지)', '내용 / URL']):
                cell_text(c, v)
            for c, v in zip(sh.table.rows[1].cells, ['심의원안N 「소재 내 문구」', '[기관 · 자료명 · 발표일 · 페이지]', '[원문 수치] / [출처 URL]']):
                cell_text(c, v)
            geom(sh, y=1.2)
            sh.table.rows[0].height = Inches(0.45)
            sh.table.rows[1].height = Inches(1.1)
            sh.height = Inches(1.55)
    tb(ev, 1.66, 3.3, 10.02, 3.6, ['증빙 자료 캡처 삽입', '(출처 페이지 스크린샷 · 해당 문구 영역 표시)'], size=14, color=GRAY,
       fill=RGBColor(0xF2, 0xF2, 0xF2), line=RGBColor(0xBF, 0xBF, 0xBF), dash=True, align='center', anchor='middle')
    guide_slide(p, S[4], {'Google Shape;982;g31935db2f39_1_1452'}, 'Google Shape;982;g31935db2f39_1_1452', '[작성 가이드] 접수 시 삭제',
                GUIDE_ROWS[:5] + [('틱톡 영역', '브랜드명 · 광고문구 · CTA 버튼 = 준법심의 대상 / 영상 = 협회심의 대상\n영상 1편 = 1광고 · 개요 1p + 씬 구성 np는 동일 [심의원안N]으로 표기 · 앱 CTA는 보장분석 소재만')])
    compress(p)
    renumber(p)
    p.save(O + '협회심의_접수양식_틱톡.pptx')


if __name__ == '__main__':
    tpl_meta(); tpl_google(); tpl_tiktok()
    import os
    for f in glob.glob(O + '_tmp_*'):
        os.remove(f)
    print('ok')
