import copy, sys
from pptx import Presentation
from pptx.util import Pt
from pptx.oxml.ns import qn
from lxml import etree

HERE = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/ppt100/'
sys.path.insert(0, HERE)
from evidence import add_evidence

WHICH, OUT = sys.argv[1], sys.argv[2]
# reuse the scene data of the Meta build
src = open(HERE + 'build.py').read()
ns = {}
sys.argv = ['x', WHICH, '/dev/null']
exec(src[:src.index('cfg = D[WHICH]')], ns)
D, K, PROD = ns['D'], ns['K'], ns['PROD']
cfg = D[WHICH]
SC = [dict(x) for x in cfg['sc']]

# Google template has 10 scene slots: split one scene in each video
if WHICH == 'A':
    last = SC[8]
    SC[8:9] = [
        dict(img='a_31.5.png', txt=['메리츠화재에서 내 보험 현황 확인해 보고', '※ 비갱신형 80세·90세·100세 만기 중 선택 가능'],
             nar=['메리츠화재에서 내 보험 현황 확인해 보고'], mot=['빨간 100 풍선이 새벽 도시 하늘로 떠오름']),
        dict(img='kA_35.0.png', txt=['비갱신형 보험을 확인해 보세요', '[로고] meritz 메리츠화재', '[CTA 버튼] 내 보험료 확인하기 >',
                                     '※ 비갱신형 80세·90세·100세 만기 중 선택 가능'],
             nar=['비갱신형 보험을 확인해 보세요.'], mot=['메리츠화재 로고 등장 후', 'CTA 버튼 등장']),
    ]
else:
    FICTION = ns['FICTION']
    SC[3:4] = [
        dict(img='kB_13.5.png', txt=['[댓글 384] 갱신형은 원래 그럼ㅋㅋ / 나이 들수록 더 오른다던데', '댓글엔 갱신형은 원래 그렇다,',
                                     '나이 들수록 더 오른다는 반응이 이어졌는데', FICTION],
             nar=['댓글엔 갱신형은 원래 그렇다,', '나이 들수록 더 오른다는 반응이 이어졌는데'],
             mot=['댓글 화면이 아래로 스크롤되며', '해당 댓글마다 빨간 박스 강조']),
        dict(img='b_16.0.png', txt=['[댓글] 비갱신형 찾아봐 가입할 때 보험료 그대로임', '한 댓글이 비갱신형을 찾아보라고 함', FICTION],
             nar=['한 댓글이 비갱신형을 찾아보라고 함'], mot=['비갱신형을 추천하는 댓글에', '빨간 박스 강조']),
    ]
assert len(SC) == 10, len(SC)

GSRC = '/home/user/kanta-drama-analyzer/creatives/review_4401_allcare_cancer_shiba/2026-4401_(에코)메리츠화재_올케어암_구글_영상소재(시바견)_정규심의_9대16_261126_수정.pptx'
p = Presentation(GSRC)
S = p.slides


def set_text(sh, lines, size=None):
    tb = sh.text_frame._txBody
    ps = tb.findall(qn('a:p'))
    proto = ps[0]
    for x in ps:
        tb.remove(x)
    for ln in lines:
        np_ = copy.deepcopy(proto)
        rs = np_.findall(qn('a:r'))
        for r in rs[1:]:
            np_.remove(r)
        for br in np_.findall(qn('a:br')):
            np_.remove(br)
        if rs:
            rs[0].find(qn('a:t')).text = ln
        else:
            r = etree.SubElement(np_, qn('a:r'))
            t = etree.SubElement(r, qn('a:t'))
            t.text = ln
        tb.append(np_)
    if size:
        for para in sh.text_frame.paragraphs:
            for r in para.runs:
                r.font.size = Pt(size)


def shp(s, name, side=None):
    c = [x for x in s.shapes if x.name == name]
    if side is not None:
        c = [x for x in c if (x.left < 6000000) == (side == 'L')]
    return c[0]


def replace_pics(s, side, img):
    pics = [x for x in s.shapes if x.shape_type in (13, 6) and ((x.left < 6000000) == (side == 'L'))]
    for x in [x for x in s.shapes if x.has_text_frame and x.text_frame.text.strip() == '(']:
        x._element.getparent().remove(x._element)
    x0 = min(x.left for x in pics); y0 = min(x.top for x in pics)
    x1 = max(x.left + x.width for x in pics); y1 = max(x.top + x.height for x in pics)
    for x in pics:
        x._element.getparent().remove(x._element)
    y0 = max(y0, 1650000); y1 = min(y1, 6450000)
    h = y1 - y0; w = int(h * 1080 / 1920); left = x0 + ((x1 - x0) - w) // 2
    s.shapes.add_picture(K + img, left, y0, w, h)


def set_cell(cell, text):
    tf = cell.text_frame
    ps = tf.paragraphs
    if ps[0].runs:
        ps[0].runs[0].text = text
        for r in ps[0].runs[1:]:
            r.text = ''
    else:
        ps[0].add_run().text = text
    for extra in ps[1:]:
        extra._p.getparent().remove(extra._p)


def set_cell_lines(cell, lines):
    tf = cell.text_frame
    ps = tf.paragraphs
    set_cell(cell, lines[0])
    proto = tf.paragraphs[0]._p
    for ln in lines[1:]:
        np_ = copy.deepcopy(proto)
        np_.findall(qn('a:r'))[0].find(qn('a:t')).text = ln
        proto.getparent().append(np_)


# slide 1: cover
for sh in S[0].shapes:
    if sh.has_text_frame and sh.text_frame.text.strip() == '올케어 보장 꽉 채운 암보험':
        set_text(sh, [PROD])
    if sh.has_table:
        for r in sh.table.rows:
            k = r.cells[0].text
            if k == '문서번호':
                set_cell(r.cells[1], '')
            elif k == '부서장승인일':
                set_cell(r.cells[1], '(  2026.    .    )')
            elif k.startswith('준법감시인'):
                set_cell(r.cells[1], '')

# slide 5: planning table
PLAN = {
    'A': ['비갱신형 건강보험 가입을 고려하는 고객',
          '가입할 때 정한 보험료가 납입기간 동안 변동 없는 비갱신형, 20년만 내면 100세까지 보장(20년납, 100세 만기 가입 시)되는 올바른 100세 건강보험',
          cfg['concept']],
    'B': ['비갱신형 건강보험 가입을 고려하는 고객',
          '가입할 때 정한 보험료가 납입기간 동안 변동 없는 비갱신형, 20년만 내면 100세까지 보장(20년납, 100세 만기 가입 시)되는 올바른 100세 건강보험',
          cfg['concept']],
}[WHICH]
for sh in S[4].shapes:
    if sh.has_table:
        for r, v in zip(list(sh.table.rows)[1:], PLAN):
            set_cell(r.cells[1], v)

# slide 6: Google text assets
TITLES = ['메리츠 올바른 100세 건강보험', '내 보험료 확인하기 메리츠', '비갱신형 100세 건강보험', '100세 건강보험료 계산하기', '메리츠 비갱신형 건강보험']
LONG = ['갱신할 때마다 보험료가 오를까 걱정된다면? 메리츠 올바른 100세 건강보험',
        '가입할 때 정한 보험료가 납입기간 내내 그대로, 메리츠 비갱신형 건강보험',
        '20년만 내면 100세까지 보장(20년납, 100세 만기 가입 시) 올바른 100세 건강보험',
        '보험 갱신 문자 받고 고민이라면? 비갱신형 보험료부터 확인해 보세요',
        '암·뇌혈관·허혈성심장질환 진단비까지 담는 올바른 100세 건강보험(특약 가입 시)']
DESC = ['메리츠화재 올바른 100세 건강보험, 내 보험료 확인하기',
        '비갱신형은 납입기간 동안 보험료 변동 없음! 메리츠 올바른 100세 건강보험',
        '80세·90세·100세 만기 중 선택 가능한 비갱신형 건강보험, 내 보험료부터 확인해 보세요',
        '수술비는 수술코드당 연간 3회까지 보장(특약 가입 시), 메리츠 올바른 100세 건강보험',
        '초기 보험료가 부담된다면 해약환급금 미지급형도 있어요. 메리츠 올바른 100세 건강보험']
for sh in S[5].shapes:
    if not sh.has_table:
        continue
    head = sh.table.rows[0].cells[1].text
    vals = TITLES if head.startswith('제목') else LONG if head.startswith('긴 제목') else DESC if head.startswith('설명') else None
    if vals is None:
        continue
    for r, v in zip(list(sh.table.rows)[1:], vals):
        set_cell(r.cells[1], v)

# slide 7: SP / message / script
SP = {'A': ['보험료 고정 비갱신형 올바른 100세 건강보험', '3D 설명형 영상\n갱신형과 비갱신형의 차이를 3D 오브젝트 비유로 설명'],
      'B': ['보험료 고정 비갱신형 올바른 100세 건강보험', '썰형(커뮤니티 근황) 영상\n결국 보험료까지 고정한 직장인 근황']}[WHICH]
script = [' '.join(s['nar']) for s in SC if s['nar'] != ['(나레이션 없음)']] + [x for x in cfg['end_nar'] if x != '(나레이션 없음)']
for sh in S[6].shapes:
    if sh.has_table:
        row = sh.table.rows[1]
        set_cell(row.cells[0], SP[0])
        set_cell_lines(row.cells[1], SP[1].split('\n'))
        set_cell_lines(row.cells[2], script)
        for c in row.cells:
            for para in c.text_frame.paragraphs:
                for r in para.runs:
                    r.font.size = Pt(9)

# slides 8-12: scenes
GEO = {'L': dict(txt=('Google Shape;112;p4', 1925402, 1760000), narL=('Google Shape;117;p4', 3720000), nar=('Google Shape;116;p4', 4000000, 820000)),
       'R': dict(txt=('Google Shape;119;p4', 1925402, 1760000), narL=('Google Shape;124;p4', 3720000), nar=('Google Shape;123;p4', 4000000, 820000))}
n = 0
for si in range(7, 12):
    s = S[si]
    for side in ('L', 'R'):
        sc = SC[n]
        n += 1
        lab = shp(s, 'Google Shape;111;p4' if side == 'L' else 'Google Shape;118;p4')
        set_text(lab, ['S#%d' % n])
        g = GEO[side]
        t = shp(s, g['txt'][0])
        nch = sum(len(x) for x in sc['txt'])
        set_text(t, sc['txt'], size=8 if nch > 150 else None)
        t.top, t.height = g['txt'][1], g['txt'][2]
        shp(s, g['narL'][0]).top = g['narL'][1]
        nb = shp(s, g['nar'][0])
        set_text(nb, sc['nar'])
        nb.top, nb.height = g['nar'][1], g['nar'][2]
        set_text(shp(s, 'Google Shape;114;p4' if side == 'L' else 'Google Shape;121;p4'), sc['mot'])
        replace_pics(s, side, sc['img'])

# slide 13: end card
END = ns['src'] if False else None
s = S[12]
END_LINES = ['[보호금융상품 마크] 예금보험공사 보호금융상품 1인당 최고 1억원', '메리츠화재 / 올바른 100세건강보험',
             '해당 상품은 비갱신형 상품으로 80세, 90세, 100세 만기 중에서 선택할 수 있습니다.',
             '이 보험계약은 예금자보호법에 따라 해약환급금(또는 만기 시 보험금)에 기타지급금을 합한 금액이 1인당 "1억원까지" (본 보험회사의 여타 보호상품과 합산) 보호됩니다. 이와 별도로 본 보험회사 보호상품의 사고보험금을 합산한 금액이 1인당 "1억원까지" 보호됩니다. 다만, 보험계약자 및 보험료납부자가 법인인 보험계약의 경우에는 보호되지 않습니다.',
             '기존 보험계약을 해지하고 새로운 계약 체결 시 보험인수가 거절되거나 보험료가 인상되는 등 보장내용이 달라질 수 있습니다.',
             '지급한도, 면책사항 등에 따라 보험금 지급이 제한될 수 있습니다.',
             '보험계약 전, 자세한 상품내용과 제한사항은 약관 및 상품설명서를 참고하시기 바랍니다.',
             '메리츠화재는 해당 상품에 대해 충분히 설명할 의무가 있으며, 가입자는 가입하기 전 이에 대한 충분한 설명을 들으시기 바랍니다.',
             '본 게시물의 광고 유효기간은 심의필 발급 시점으로부터 1년입니다.',
             '손해보험협회 심의필 000000호(2026.00.00~2027.00.00)']
set_text(shp(s, 'Google Shape;111;p4'), ['S#11'])
set_text(shp(s, 'Google Shape;119;p4'), END_LINES, size=8)
set_text(shp(s, 'Google Shape;123;p4'), cfg['end_nar'])
set_text(shp(s, 'Google Shape;121;p4'), ['엔드카드 고정 화면, 텍스트 등장'])
replace_pics(s, 'L', cfg['end_img'])

if WHICH == 'A':
    add_evidence(p, 'S#3')

for i, sl in enumerate(p.slides):
    for x in sl.shapes:
        if x.has_text_frame:
            for k in ['올케어', '암보험', '시바', '지금 바로', '중입자', '2026-4401', '2956']:
                if k in x.text_frame.text:
                    print('LEFT', i + 1, x.name, k, x.text_frame.text[:60].replace('\n', '|'))
        if x.has_table:
            for r in x.table.rows:
                for c in r.cells:
                    for k in ['올케어', '암보험', '지금 바로', '2026-4401', '2956']:
                        if k in c.text:
                            print('LEFT-T', i + 1, k, c.text[:60])
p.save(OUT)
print('saved', OUT, 'scenes', n, 'slides', len(p.slides))
