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

    # [심의원안1] 준법심의 영역: 기존 페이지 그대로, 칩/제목만 표기
    s = S[3]
    chip(find(s, '직사각형 36'), '[심의원안1] 준법심의 영역', 3.0)
    s = S[4]
    set_text(find(s, 'TextBox 9'), '[심의원안1] 준법심의 영역 / 광고 제목, 긴 광고 제목, 설명')

    # [심의원안2] 협회심의 영역: 이미지 1개만
    s2 = dup_slide(p, S[3])
    keep = {'직사각형 35', '직사각형 36'}
    for sh in list(s2.shapes):
        if sh.name not in keep:
            remove(sh)
    chip(find(s2, '직사각형 36'), '[심의원안2] 협회심의 영역', 3.0)
    s2.shapes.add_picture(img, Inches(4.37), Inches(1.55), Inches(4.6), Inches(4.6))
    tb(s2, 4.37, 6.2, 4.6, 0.33, '1080 x 1080', size=12, bold=True, align='center')

    # [증빙 및 가이드] 증빙
    s = S[5]
    chip(find(s, 'Google Shape;982;g31935db2f39_1_1452'), f'{TAG_EV} 증빙자료', 3.6)
    chip(find(s, 'Google Shape;992;g31935db2f39_1_1505'), '6p')
    set_text(find(s, 'TextBox 20'), '심의원안2 ‘65세 이상 1인당 병원비 2.4배’ 문구 증빙')

    reorder(p, [S[0], S[1], S[2], S[3], S[4], s2, S[5]])
    compress(p)
    renumber(p)
    p.save(out)


if __name__ == '__main__':
    build(K + 'out2/심의안_구글PMAX_100세_이미지(놀란메리)_협회심의.pptx')
    print('ok')
