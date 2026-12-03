"""100세 이미지 소재 협회심의안 4종 (확정 양식으로 작성): 메타/구글 × 놀란메리/캐러셀"""
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo')
from tpl_v4 import *
import tpl_v4

D = '/home/user/kanta-drama-analyzer/creatives/meritz_100se_nonrenew_2026-11-23/review_image_meta_google/'
SRC = D + '소재_수정본/'
ORIG_META = D + '심의안_메타_100세_이미지(놀란메리·컬렉션)_정규심의.pptx'
GOOGLE_USER = K + 'google_user_base.pptx'
PRODUCT = '올바른 100세 건강보험'
BODY_MERI = ['나이 들수록 늘어나는 병원비, 보험료까지 오를까 걱정되셨나요?', '가입할 때 정한 보험료가 납입기간 동안 그대로인',
             '메리츠 올바른 100세 건강보험으로 미리미리 대비하세요! (비갱신형)']
BODY_COL = ['아침부터 날아온 보험 갱신 알림, 보험료가 또 올랐다고요?', '가입할 때 정한 보험료가 납입기간 동안 그대로인',
            '메리츠 올바른 100세 건강보험으로 미리미리 대비하세요! (비갱신형)']
TITLE = '내 예상 보험료 확인하기'
INTENT_MERI = '・ 나이 들수록 늘어나는 병원비와 비갱신형 보험료를 대비시켜 놀란 메리 캐릭터로 공감 유발'
INTENT_COL = ('・ 갱신 알림에 놀라는 4컷 만화 + 보장 카드 3종(5대 질환 관혈수술비 · 가입할 때 보험료 그대로 · 80·90·100세 만기 선택)을 '
              '컬렉션 형태로 구성해 올바른 100세 건강보험의 핵심 보장을 한눈에 전달')
CAROUSEL = [('컬렉션_메인_4컷만화.png', '컬렉션 메인 · 4컷 만화'),
            ('컬렉션_카드1_5대질환관혈수술비.png', '컬렉션 카드1 · 5대 질환 관혈수술비'),
            ('컬렉션_카드2_가입할때보험료그대로.png', '컬렉션 카드2 · 가입할 때 보험료 그대로'),
            ('컬렉션_카드3_80·90·100세만기.png', '컬렉션 카드3 · 80·90·100세 만기')]


def orig_assets():
    p = Presentation(ORIG_META)
    S = list(p.slides)
    ev_pic = find(S[10], 'Picture 8').image.blob
    ev_txt = find(S[10], '직사각형 5').text_frame.text
    combo = find(S[9], 'Picture 5').image.blob
    open(K + 'ev_100se.png', 'wb').write(ev_pic)
    open(K + 'combo_100se.png', 'wb').write(combo)
    return K + 'ev_100se.png', ev_txt, K + 'combo_100se.png'


def fill_cover(s):
    set_text(find(s, 'TextBox 6'), PRODUCT)
    for sh in list(s.shapes):
        if sh.has_text_frame and sh.text_frame.text.startswith('※ 양식 파일'):
            remove(sh)
        if sh.has_table:
            for row in sh.table.rows:
                if '협회' in row.cells[0].text or '승인' in row.cells[0].text:
                    cell_set(row.cells[1], '( 2026.    .    )' if '승인' in row.cells[0].text else '')


def fill_intent(s, intent, target=None):
    t = [sh for sh in s.shapes if sh.has_table][0].table
    for row in t.rows:
        lab = row.cells[0].text.strip()
        if lab == '타겟' and target:
            cell_set(row.cells[1], target)
        if lab == '소구점':
            cell_set(row.cells[1], '공감 + 비갱신형(가입할 때 정한 보험료 그대로) 소구')
        if lab == '기획 의도':
            cell_set(row.cells[1], intent)


def drop_guide(p):
    for s in list(p.slides):
        if any(sh.has_text_frame and sh.text_frame.text.strip() == '[작성 가이드] 접수 시 삭제' for sh in s.shapes):
            delete_slide(p, s)


def meta_mockup(s, body, img, name):
    set_text(pick(s, 'Google Shape;112;g10803ec2c78_3_1', left_lt=3), body)
    set_text(pick(s, 'Google Shape;112;g10803ec2c78_3_1', left_gt=3), ['1)'] + body)
    for sh in s.shapes:
        if sh.name == 'Google Shape;111;g10803ec2c78_3_1':
            set_text(sh, TITLE)
    set_text(find(s, 'TextBox 15'), f'소재명: {name} (단일 이미지 · 대표 사이즈 1080x1080)')
    set_blob(s, find(s, '그림 5'), img)


def meta_enlarge(s, img, name, hdr, short=None):
    set_blob(s, find(s, 'Picture 37'), img)
    set_text(find(s, 'TextBox 38'), f'{name} · 1080 x 1080 (대표 사이즈)')
    set_text(find(s, 'Rounded Rectangle 40'), [[('협회심의 대상', {'bold': True, 'size': 12})],
                                              [(f'{short or name} · 이미지 내 협회 심의필 기재', {'size': 9.5, 'bold': False})]])
    header(s, hdr)


def meta_meri(out, ev):
    tmp = O + '_f_meta.pptx'
    tpl_v4.meta_image(tmp)
    p = Presentation(tmp)
    S = list(p.slides)
    fill_cover(S[0])
    fill_intent(S[4], INTENT_MERI[2:], target='메타 지면 광고에 노출되는 유저')
    meta_mockup(S[5], BODY_MERI, SRC + '놀란메리_1080x1080.png', '놀란메리')
    meta_enlarge(S[6], SRC + '놀란메리_1080x1080.png', '놀란메리', '[심의원안1] 확대 버전')
    s = S[7]
    ev_pic, ev_txt, _ = ev
    set_blob(s, find(s, 'Picture 8'), ev_pic)
    set_text(find(s, '직사각형 5'), ev_txt.split('\n'))
    tb(s, 0.35, 0.58, 9.0, 0.4, '심의원안1 (6~7p) ‘65세 이상 1인당 병원비 2.4배’ 문구 증빙', size=14, bold=True)
    header(s, f'{TAG_EV} 증빙자료')
    drop_guide(p)
    compress(p); renumber(p); p.save(out)


def meta_carousel(out, ev):
    tmp = O + '_f_meta.pptx'
    tpl_v4.meta_image(tmp)
    p = Presentation(tmp)
    S = list(p.slides)
    fill_cover(S[0])
    fill_intent(S[4], INTENT_COL[2:], target='메타 지면 광고에 노출되는 유저')
    f0, n0 = CAROUSEL[0]
    meta_mockup(S[5], BODY_COL, SRC + f0, n0)
    set_text(find(S[5], 'TextBox 21'), '※ 컬렉션 하단 카드 3종은 이미지 1장 = 1페이지로 심의원안2~4에 기재 / 조합 노출 화면은 [증빙 및 가이드]')
    enl = S[6]
    dups = [dup_slide(p, enl) for _ in CAROUSEL[1:]]
    meta_enlarge(enl, SRC + f0, n0, '[심의원안1] 확대 버전', '컬렉션 메인')
    for k, (ns, (f, n)) in enumerate(zip(dups, CAROUSEL[1:]), 2):
        meta_enlarge(ns, SRC + f, n, f'[심의원안{k}]', f'컬렉션 카드{k - 1}')
    s = S[7]  # 컬렉션 조합 노출 예시 (상단 박스 문구 양식 그대로)
    _, _, combo = ev
    pc = find(s, 'Picture 8')
    set_blob(s, pc, combo)
    geom(pc, 3.95, 1.06, 3.47, 5.99)
    set_text(find(s, '직사각형 5'), ['컬렉션 조합 노출 예시', '',
                                    '- 상단 기본문구 · 하단 제목 · 행동유도: 준법심의 대상 (심의원안1 문구)', '',
                                    '- 메인 이미지 4컷 만화: 심의원안1', '',
                                    '- 하단 카드 3종: 심의원안2~4', '',
                                    '※ 최종 노출 화면 예시로 심의 대상 아님'])
    drop_guide(p)
    reorder(p, S[:7] + dups + S[7:8])
    compress(p); renumber(p); p.save(out)


GOOGLE_HDR = {2: f'{TAG_EV} 노출 지면 예시_구글 퍼포먼스맥스', 3: '기획의도', 4: '[심의원안1] 준법심의 영역',
              5: '[심의원안2] 협회심의 영역', 6: f'{TAG_EV} 증빙자료'}


def google_base():
    p = Presentation(GOOGLE_USER)
    S = list(p.slides)
    for i, t in GOOGLE_HDR.items():
        header(S[i], t)
    section(p, '구글 (Pmax)', '이미지')
    return p, S


def google_meri(out):
    p, S = google_base()
    compress(p); renumber(p); p.save(out)


def google_carousel(out):
    p, S = google_base()
    fill_intent(S[3], INTENT_COL)
    base = S[5]
    dups = [dup_slide(p, base) for _ in CAROUSEL[1:]]
    for k, (sl, (f, n)) in enumerate(zip([base] + dups, CAROUSEL), 2):
        pc = find(sl, '그림 2')
        set_blob(sl, pc, SRC + f)
        geom(pc, 4.37, 1.6, 4.6, 4.6)
        cap = find(sl, 'Rectangle 38')
        set_text(cap, '1080 x 1080')
        geom(cap, y=6.3)
        header(sl, f'[심의원안{k}] 협회심의 영역')
    delete_slide(p, S[6])  # 2.4배 문구 증빙: 캐러셀 소재에는 해당 문구 없음
    reorder(p, S[:6] + dups)
    compress(p); renumber(p); p.save(out)


if __name__ == '__main__':
    ev = orig_assets()
    OUT = O + '100se/'
    import os; os.makedirs(OUT, exist_ok=True)
    meta_meri(OUT + '심의안_메타_100세_이미지(놀란메리)_협회심의.pptx', ev)
    meta_carousel(OUT + '심의안_메타_100세_이미지(캐러셀)_협회심의.pptx', ev)
    google_meri(OUT + '심의안_구글PMAX_100세_이미지(놀란메리)_협회심의.pptx')
    google_carousel(OUT + '심의안_구글PMAX_100세_이미지(캐러셀)_협회심의.pptx')
    print('ok')


def meta_combined(out, ev):
    """메타 놀란메리 + 캐러셀 1개 파일: [심의원안1] 놀란메리, [심의원안2~5] 캐러셀 메인·카드1~3"""
    tmp = O + '_f_meta.pptx'
    tpl_v4.meta_image(tmp)
    p = Presentation(tmp)
    S = list(p.slides)
    mock, enl, ev_pg = S[5], S[6], S[7]
    col_mock = dup_slide(p, mock)
    col_enl = [dup_slide(p, enl) for _ in CAROUSEL]
    combo = dup_slide(p, ev_pg)
    fill_cover(S[0])
    t = [sh for sh in S[4].shapes if sh.has_table][0].table
    for row in t.rows:
        lab = row.cells[0].text.strip()
        if lab == '타겟':
            cell_set(row.cells[1], '메타 지면 광고에 노출되는 유저')
        if lab == '소구점':
            cell_set(row.cells[1], '공감 + 비갱신형(가입할 때 정한 보험료 그대로) 소구')
        if lab == '기획 의도':
            set_text_shape_like(row.cells[1], ['[심의원안1] 놀란메리: ' + INTENT_MERI[2:],
                                               '[심의원안2~5] 캐러셀: ' + INTENT_COL[2:]], None, None, None)
    # [심의원안1] 놀란메리
    meta_mockup(mock, BODY_MERI, SRC + '놀란메리_1080x1080.png', '놀란메리')
    meta_enlarge(enl, SRC + '놀란메리_1080x1080.png', '놀란메리', '[심의원안1] 확대 버전')
    # [심의원안2~5] 캐러셀
    f0, n0 = CAROUSEL[0]
    meta_mockup(col_mock, BODY_COL, SRC + f0, n0)
    set_text(find(col_mock, 'TextBox 21'), '※ 캐러셀 하단 카드 3종은 이미지 1장 = 1페이지로 심의원안3~5에 기재 / 조합 노출 화면은 [증빙 및 가이드]')
    replace_in_shape(find(col_mock, 'Rounded Rectangle 69'), '심의원안1', '심의원안2')
    header(col_mock, '[심의원안2]')
    for k, (ns, (f, n)) in enumerate(zip(col_enl, CAROUSEL), 2):
        meta_enlarge(ns, SRC + f, n, '[심의원안2] 확대 버전' if k == 2 else f'[심의원안{k}]',
                     '컬렉션 메인' if k == 2 else f'컬렉션 카드{k - 2}')
    # [증빙 및 가이드] 캐러셀 조합 노출 예시
    _, _, combo_img = ev
    pc = find(combo, 'Picture 8')
    set_blob(combo, pc, combo_img)
    geom(pc, 3.95, 1.06, 3.47, 5.99)
    set_text(find(combo, '직사각형 5'), ['캐러셀 조합 노출 예시', '',
                                       '- 상단 기본문구 · 하단 제목 · 행동유도: 준법심의 대상 (심의원안2 문구)', '',
                                       '- 메인 이미지 4컷 만화: 심의원안2', '',
                                       '- 하단 카드 3종: 심의원안3~5', '',
                                       '※ 최종 노출 화면 예시로 심의 대상 아님'])
    header(combo, f'{TAG_EV} 캐러셀 조합 노출 예시 · 심의 대상 아님')
    # [증빙 및 가이드] 증빙자료 (심의원안1)
    ev_pic, ev_txt, _ = ev
    set_blob(ev_pg, find(ev_pg, 'Picture 8'), ev_pic)
    set_text(find(ev_pg, '직사각형 5'), ev_txt.split('\n'))
    tb(ev_pg, 0.35, 0.58, 9.0, 0.4, '심의원안1 (6~7p) ‘65세 이상 1인당 병원비 2.4배’ 문구 증빙', size=14, bold=True)
    header(ev_pg, f'{TAG_EV} 증빙자료')
    drop_guide(p)
    reorder(p, S[:7] + [col_mock] + col_enl + [combo, ev_pg])
    compress(p); renumber(p); p.save(out)
