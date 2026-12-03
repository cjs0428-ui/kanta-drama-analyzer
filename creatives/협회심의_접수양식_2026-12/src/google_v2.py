import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo')
from orig import *

D = '/home/user/kanta-drama-analyzer/creatives/meritz_100se_nonrenew_2026-11-23/review_image_meta_google/'
IMG = D + '소재_수정본/놀란메리_1080x1080.png'


def chip(sh, txt, w=None):
    set_text(sh, txt)
    if w: geom(sh, w=w)


def build(out, img=IMG, name='놀란메리'):
    p = Presentation(D + '심의안_구글PMAX_100세_이미지(놀란메리)_정규심의.pptx')
    S = list(p.slides)
    chip(find(S[2], '직사각형 4'), f'{TAG_EV} 노출 지면 예시_구글 퍼포먼스맥스', 7.6)

    # [심의원안1] 준법심의 영역 (텍스트 표)
    s = S[4]
    set_text(find(s, 'TextBox 9'), '[심의원안1] 준법심의 영역 · 광고 제목 / 긴 광고 제목 / 설명')
    set_text(find(s, '직사각형 2'), '준법심의 대상 (협회심의 비대상) · 이미지는 [심의원안2] 협회심의 영역에 별도 기재')
    geom(find(s, '직사각형 2'), w=9.0)
    remove(find(s, '그룹 1'))
    set_text(find(s, 'TextBox 5'), '구분')
    tb(s, 0.5, 3.4, 2.65, 1.8, [[('텍스트 전용 페이지', {'bold': True, 'size': 13, 'color': BLUE})], [('', {})],
                               [('협회심의 대상 이미지는', {'size': 10.5})], [('[심의원안2] 페이지에', {'size': 10.5, 'bold': True})],
                               [('이미지만 별도 기재', {'size': 10.5})]], align='center')
    frame(s, 3.45, 1.78, 9.25, 4.82, 'jun', pad=0.0)
    legend(s, 8.85, 0.68)

    # [심의원안2] 협회심의 영역 (이미지만)
    s2 = dup_slide(p, S[3])
    keep = {'직사각형 35', '직사각형 36', '직사각형 11'}
    for sh in list(s2.shapes):
        if sh.name not in keep:
            remove(sh)
    chip(find(s2, '직사각형 36'), '[심의원안2]')
    set_text(find(s2, '직사각형 11'), [
        '협회심의 영역: 이미지만 기재 (광고 제목·긴 광고 제목·설명 텍스트는 [심의원안1] 준법심의 영역)',
        '정규심의 대표 사이즈 1080x1080 1종 · 1200x628 / 1080x1920 등 사이즈 vari는 변경심의로 별도 접수'])
    s2.shapes.add_picture(img, Inches(4.37), Inches(1.6), Inches(4.6), Inches(4.6))
    frame(s2, 4.37, 1.6, 4.6, 4.6, 'kyo', pad=0.04)
    tb(s2, 4.37, 6.25, 4.6, 0.33, f'{name} · 1080 x 1080 (대표 사이즈)', size=11, bold=True, align='center')
    label(s2, 9.45, 3.59, 3.4, 'kyo', '협회심의 대상', f'{name} · 이미지 내 협회 심의필 기재')
    arrow(s2, 9.45, 3.9, 9.03, 3.9, 'kyo')
    tb(s2, 1.85, 0.97, 6.0, 0.32, f'소재명: {name} (PMAX 이미지 애셋)', size=11, bold=True)
    legend(s2, 8.85, 0.98)

    # [증빙 및 가이드] 조합 노출 예시 (기존 목업)
    s = S[3]
    chip(find(s, '직사각형 36'), f'{TAG_EV} 조합 노출 예시 · 심의 대상 아님', 5.2)
    set_text(find(s, 'TextBox 66'), '*이미지(협회 · 심의원안2)와 텍스트(준법 · 심의원안1)의 자동 조합 노출 예시입니다.')
    geom(find(s, 'TextBox 66'), x=5.6, w=7.4)

    # [증빙 및 가이드] 증빙
    s = S[5]
    chip(find(s, 'Google Shape;982;g31935db2f39_1_1452'), f'{TAG_EV} 증빙자료', 3.6)
    chip(find(s, 'Google Shape;992;g31935db2f39_1_1505'), '5p')
    set_text(find(s, 'TextBox 20'), '심의원안2 ‘65세 이상 1인당 병원비 2.4배’ 문구 증빙')

    reorder(p, [S[0], S[1], S[2], S[4], s2, S[3], S[5]])
    compress(p)
    renumber(p)
    p.save(out)


if __name__ == '__main__':
    build(K + 'out2/심의안_구글PMAX_100세_이미지(놀란메리)_협회심의.pptx')
    print('ok')
