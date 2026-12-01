import copy, sys
from pptx import Presentation
from lxml import etree
from pptx.oxml.ns import qn

SRC = '/home/user/kanta-drama-analyzer/creatives/meritz_simple_health_2026-11-24/2030_recheck_washing/심의안_메타_보험료확인_수정.pptx'
K = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/ppt100/'
WHICH, OUT = sys.argv[1], sys.argv[2]
PROD = '올바른 100세 건강보험'
TARGET = '메타(페이스북·인스타그램) 지면 광고에 노출되는 유저'
NOTE_NB = '※ 비갱신형: 납입기간 동안 보험료 변동 없음 (갱신형 대비 초기 보험료가 높을 수 있음)'
NOTE_20 = '*10/15/20/25/30년 납부 가능 / 20년납, 100세 만기, 비갱신형 가입 시'
FICTION = '[하단 고지] *본 영상은 이해를 돕기 위해 연출된 내용으로, 실제 사례가 아닙니다.'

D = {}
D['A'] = dict(
    preview='kA_3.5.png',
    copy=['보험 갱신 안내문 받을 때마다 보험료 걱정되셨나요?📮',
          '가입할 때 정한 보험료로 20년만 내면 100세까지 보장🙌',
          '(20년납, 100세 만기, 비갱신형 가입 시 / 갱신형 대비 초기 보험료가 높을 수 있음)',
          '⭐메리츠화재 올바른 100세 건강보험⭐'],
    cta='내 보험료 확인하기',
    msg='가입할 때 정한 보험료가 납입기간 동안 변동 없는 비갱신형으로 20년만 내면 100세까지 보장(20년납, 100세 만기 가입 시)되고, 암·뇌혈관질환·허혈성심장질환 진단비와 수술비를 담을 수 있는 올바른 100세 건강보험',
    concept='정해진 주기마다 날아오는 보험 갱신 안내문에서 시작해, 갱신형과 비갱신형의 차이를 우편함·컨베이어·프레스·철길·저울 같은 3D 오브젝트 비유로 설명하고, 메리츠화재에서 내 보험 현황과 비갱신형 보험을 확인하도록 유도하는 3D 설명형 영상',
    sc=[
        dict(img='kA_3.5.png',
             txt=['여기, 정해진 주기마다', '날아오는 우편이 있습니다', '보험 갱신 안내문이죠', '[상단 로고] meritz (전 장면 노출)'],
             nar=['여기, 정해진 주기마다 날아오는 우편이 있습니다.', '보험 갱신 안내문이죠.'],
             mot=['우편함 칸으로 흰 봉투가 하나씩 들어와 쌓임', '카메라 천천히 다가감, 하단 자막 순차 등장']),
        dict(img='kA_7.5.png',
             txt=['갱신형은 갱신할 때마다', '보험료를 다시 정합니다', '나이가 들수록 오를 수 있죠'],
             nar=['갱신형은 갱신할 때마다 보험료를 다시 정합니다.', '나이가 들수록 오를 수 있죠.'],
             mot=['공장 컨베이어 위 큐브가 지나갈수록 점점 커짐', '카메라 옆으로 이동']),
        dict(img='kA_9.5.png',
             txt=['문제는 그 시기가', '소득이 줄어드는 때라는 겁니다', '[그래프 라벨] 52.9세',
                  '*생애 주된 일자리를 그만둘 때 평균 나이 52.9세 (통계청, 경제활동인구조사 고령층 부가조사, 2025)'],
             nar=['문제는 그 시기가', '소득이 줄어드는 때라는 겁니다.'],
             mot=['빨간 선(보험료)은 오르고 파란 선(소득)은 내려가', '52.9세 지점에서 교차, 하단 출처 표기']),
        dict(img='kA_14.3.png',
             txt=['그래서 처음부터', '보험료를 고정하는 방식이 있습니다', '비갱신형이죠', '[상단 라벨] 처음부터 보험료 고정 / 비갱신형', '※ 비갱신형: 납입기간 동안 보험료 변동 없음'],
             nar=['그래서 처음부터 보험료를 고정하는 방식이 있습니다.', '비갱신형이죠.'],
             mot=['프레스가 빨간 큐브를 눌러 틀에 고정', '상단 라벨(비갱신형) 팝업 등장']),
        dict(img='kA_17.5.png',
             txt=['가입할 때 정한 보험료로', '20년만 내면,', '100세까지 보장이 이어집니다', '[상단 라벨] 납입기간 20년 → 보장기간 100세까지', NOTE_20],
             nar=['가입할 때 정한 보험료로 20년만 내면,', '100세까지 보장이 이어집니다.'],
             mot=['카메라가 철길을 따라 지평선 쪽으로 이동', '납입기간·보장기간 라벨 팝업 등장']),
        dict(img='kA_21.6.png',
             txt=['여기에 암, 뇌혈관질환,', '허혈성심장질환 진단비를', '담을 수 있고요',
                  '*암진단비(유사암제외)(특약): 최초 1회한, 소액암 1년 이내 20%·그 외 암 1년 이내 50% 지급, 암보장개시일은 가입일로부터 91일째부터',
                  '*뇌혈관질환진단비(특약)·허혈성심장질환진단비(특약): 계약일로부터 1년 경과시점 전일 이전 진단 시 가입금액의 50% 지급'],
             nar=['여기에 암, 뇌혈관질환, 허혈성심장질환 진단비를', '담을 수 있고요.'],
             mot=['심장·뇌·세포 오브젝트가 하나씩 내려와', '열린 흰 상자 안에 담김']),
        dict(img='kA_25.5.png',
             txt=['수술비는 수술코드당 연간 3번까지,', '가입 즉시 보장됩니다',
                  '*수술비(1~7종, 연간3회한)[질병](특약): 하나의 수술코드당 연간 3회 한도, 1회 입원·통원당 1회 수술에 한하여 보장'],
             nar=['수술비는 수술코드당 연간 3번까지,', '가입 즉시 보장됩니다.'],
             mot=['수술 도구 블록 3개가 트레이 홈에 하나씩 끼워짐', '카메라 천천히 다가감']),
        dict(img='kA_29.5.png',
             txt=['대신 초기 보험료는 높을 수 있죠', '부담된다면', '해약환급금 미지급형도 있습니다',
                  '*해약환급금 미지급형: 납입기간 중 해지 시 해약환급금이 없습니다 (갱신형 대비 초기 보험료가 높을 수 있음)'],
             nar=['대신 초기 보험료는 높을 수 있죠.', '부담된다면 해약환급금 미지급형도 있습니다.'],
             mot=['빨간 큐브와 투명 큐브를 올린 저울이 흔들리다', '거의 수평으로 멈춤']),
        dict(img='kA_35.0.png',
             txt=['메리츠화재에서 내 보험 현황 확인해 보고', '비갱신형 보험을 확인해 보세요', '[로고] meritz 메리츠화재',
                  '[CTA 버튼] 내 보험료 확인하기 >', '※ 비갱신형 80세·90세·100세 만기 중 선택 가능'],
             nar=['메리츠화재에서 내 보험 현황 확인해 보고', '비갱신형 보험을 확인해 보세요.'],
             mot=['빨간 100 풍선이 새벽 도시 하늘로 떠오름', '메리츠화재 로고 등장 후 CTA 버튼 등장']),
    ],
    end_img='kA_38.5.png', end_nar=['올바른 100세 건강보험'],
)
D['B'] = dict(
    preview='kB_5.5.png',
    copy=['보험 갱신 문자 받고 현타 온 직장인 A씨의 근황📱',
          '가입할 때 정한 보험료가 납입기간 내내 그대로인 비갱신형🙌',
          '(※ 비갱신형: 납입기간 동안 보험료 변동 없음, 갱신형 대비 초기 보험료가 높을 수 있음)',
          '⭐메리츠화재 올바른 100세 건강보험⭐'],
    cta='내 보험료 확인하기',
    msg='가입할 때 정한 보험료가 납입기간 동안 변동 없는 비갱신형으로 20년만 내면 100세까지 보장(20년납, 100세 만기 가입 시)받을 수 있는 올바른 100세 건강보험, 내 보험료 확인',
    concept='직장인 커뮤니티 게시글·문자·댓글 화면으로 보험 갱신 문자를 받은 30대 직장인 A씨의 근황을 전하는 썰형 영상(연출된 내용임을 화면에 고지). 비갱신형의 특징을 알게 된 A씨가 보험료를 확인하는 흐름으로 올바른 100세 건강보험을 소개',
    sc=[
        dict(img='kB_1.5.png',
             txt=['[상단 타이틀] 결국 보험료까지 고정한 직장인 근황 (전 장면 노출)', '[게시판] 직장인 라운지 / HOT 보험 갱신 문자 받고 현타옴...',
                  '요즘 직장인 커뮤니티에서 화제 된 글', FICTION],
             nar=['요즘 직장인 커뮤니티에서 화제 된 글'],
             mot=['직장인 커뮤니티 게시판 목록 화면', 'HOT 게시글 행이 강조됨']),
        dict(img='kB_5.5.png',
             txt=['[게시글] 보험 갱신 문자 받고 현타옴... / 아침에 출근하는데 문자 하나 옴 / 보장은 그대로라는데 보험료가 또 바뀐다고...',
                  '30대 직장인 A씨가', '아침에 보험 갱신 문자를 받았는데', FICTION],
             nar=['30대 직장인 A씨가', '아침에 보험 갱신 문자를 받았는데'],
             mot=['게시글 화면 등장', "'보험 갱신 문자'에 노란 형광펜 강조 효과"]),
        dict(img='kB_9.0.png',
             txt=['[문자] 보험 갱신 안내 / 고객님의 보험 계약이 곧 갱신됩니다. / 보장 내용: 변동 없음 / 갱신 후 보험료: 변경 예정',
                  '보장은 똑같은데', '보험료가 또 바뀐다는 내용이었음', FICTION],
             nar=['보장은 똑같은데', '보험료가 또 바뀐다는 내용이었음'],
             mot=['문자 메시지 부분 확대', '보장 내용·갱신 후 보험료 줄에 빨간 박스 강조']),
        dict(img='kB_13.5.png',
             txt=['[댓글 384] 갱신형은 원래 그럼ㅋㅋ / 나이 들수록 더 오른다던데 / 비갱신형 찾아봐 가입할 때 보험료 그대로임',
                  '댓글엔 갱신형은 원래 그렇다,', '나이 들수록 더 오른다는 반응이 이어졌는데', '한 댓글이 비갱신형을 찾아보라고 함', FICTION],
             nar=['댓글엔 갱신형은 원래 그렇다, 나이 들수록 더 오른다는', '반응이 이어졌는데 한 댓글이 비갱신형을 찾아보라고 함'],
             mot=['댓글 화면이 아래로 스크롤되며', '해당 댓글마다 빨간 박스 강조']),
        dict(img='kB_22.0.png',
             txt=['[보험 용어 알아보기] 갱신형 vs 비갱신형 / 보험료: 갱신 시 바뀔 수 있음 vs 납입기간 내내 그대로 / 초기 보험료: 상대적으로 낮을 수 있음 vs 높을 수 있음',
                  '찾아보니까 비갱신형은', '가입할 때 정한 보험료가', '납입기간 내내 그대로였던 것', NOTE_NB],
             nar=['찾아보니까 비갱신형은 가입할 때 정한 보험료가', '납입기간 내내 그대로였던 것'],
             mot=['갱신형 vs 비갱신형 비교표 등장', "'납입기간 내내 그대로' 칸이 화면 중앙으로 확대, 배경은 반투명 블랙"]),
        dict(img='kB_24.5.png',
             txt=['[게시글 추가] 댓글 보고 찾아봤는데 20년만 내면 100세까지 보장되는 비갱신형도 있음 / 보험료부터 확인해봄',
                  '20년만 내면 100세까지 보장받을 수 있었음', NOTE_20],
             nar=['20년만 내면 100세까지 보장받을 수 있었음'],
             mot=['게시글 추가 내용 등장', "'20년만 내면 100세까지 보장'에 빨간 박스 강조"]),
        dict(img='kB_28.0.png',
             txt=['결국 A씨는', '비갱신형 보험료부터 확인해봤다고 함', FICTION],
             nar=['결국 A씨는', '비갱신형 보험료부터 확인해봤다고 함'],
             mot=['메리 캐릭터가 휴대폰을 보며 웃는 장면', '카메라 천천히 다가감']),
        dict(img='kB_32.8.png',
             txt=['[상품 화면] 비갱신형 / 메리츠화재 올바른 100세 건강보험 / 가입할 때 정한 보험료, 납입기간 동안 그대로 / 만기 선택 80세·90세·100세 / 보험료 납입기간 동안 변동 없음 / 내 보험료 확인하기 >',
                  '궁금하면 메리츠화재에서', '올바른 100세 건강보험 비갱신형', '한번 확인해 봐', NOTE_NB],
             nar=['궁금하면 메리츠화재에서', '올바른 100세 건강보험 비갱신형 한번 확인해 봐'],
             mot=['메리츠화재 상품 화면 등장', '상품명·CTA 버튼에 빨간 박스 강조']),
        dict(img='kB_34.5.png',
             txt=['meritz 메리츠화재', '올바른 100세 건강보험', '[CTA 버튼] 내 보험료 확인하기 >', NOTE_NB],
             nar=['(나레이션 없음)'],
             mot=['흰 배경에 로고·상품명 등장', 'CTA 버튼 등장']),
    ],
    end_img='kB_37.8.png', end_nar=['(나레이션 없음)'],
)
cfg = D[WHICH]
p = Presentation(SRC)


def set_text(sh, lines):
    tf = sh.text_frame
    txBody = tf._txBody
    ps = txBody.findall(qn('a:p'))
    proto = ps[0]
    for x in ps:
        txBody.remove(x)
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
            end = np_.find(qn('a:endParaRPr'))
            if end is not None:
                np_.remove(end)
                np_.append(end)
        txBody.append(np_)


def set_pic(slide, pic, path):
    _, rId = slide.part.get_or_add_image_part(path)
    pic._element.blipFill.find(qn('a:blip')).set(qn('r:embed'), rId)


for sh in p.slides[0].shapes:
    if sh.has_text_frame and '간편보험' in sh.text_frame.text:
        set_text(sh, [PROD])

s = p.slides[4]
for sh in s.shapes:
    if not sh.has_text_frame:
        if sh.shape_type == 13:
            set_pic(s, sh, K + cfg['preview'])
        continue
    t = sh.text_frame.text
    if t.startswith('건강검진에서'):
        set_text(sh, cfg['copy'])
    elif t == '1분 간편 보험료 확인하기':
        set_text(sh, [cfg['cta']])

for sh in p.slides[5].shapes:
    if sh.has_table:
        rows = sh.table.rows
        for r, v in zip(list(rows)[1:], [TARGET, cfg['msg'], cfg['concept']]):
            c = r.cells[1]
            ps = c.text_frame.paragraphs
            ps[0].runs[0].text = v
            for rr in ps[0].runs[1:]:
                rr.text = ''
            for extra in ps[1:]:
                extra._p.getparent().remove(extra._p)

SC = cfg['sc']
MID = 6096000
L = dict(txt=(1905490, 1780089), narL=3769663, nar=(4050000, 800000), motL=4992213, mot=(5271488, 1001400))
slots = [(p.slides[6], (0, 1)), (p.slides[7], (0, 1)), (p.slides[8], (0, 1)), (p.slides[9], (0, 1)), (p.slides[10], (0,))]
n = 0
for slide, sides in slots:
    for side in sides:
        sc = SC[n]
        n += 1
        for sh in slide.shapes:
            if len(sides) == 2 and (sh.left < MID - 200000) != (side == 0):
                continue
            nm = sh.name
            if sh.shape_type == 13:
                set_pic(slide, sh, K + sc['img'])
                continue
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text
            if t.startswith('S#'):
                set_text(sh, ['S#%d' % n])
            elif '993' in nm:
                set_text(sh, sc['txt'])
                sh.top, sh.height = L['txt']
                nch = sum(len(x) for x in sc['txt'])
                if nch > 165 and any(k in "".join(sc["txt"]) for k in ("특약", "지급")):
                    from pptx.util import Pt
                    for para in sh.text_frame.paragraphs:
                        for r in para.runs:
                            r.font.size = Pt(8)
            elif '997' in nm:
                set_text(sh, sc['nar'])
                sh.top, sh.height = L['nar']
            elif '995' in nm:
                set_text(sh, sc['mot'])
                sh.top, sh.height = L['mot']
            elif t == '[영상 내 나레이션]':
                sh.top = L['narL']
            elif t == '[영상 내 모션 설명]':
                sh.top = L['motL']

END = ['[보호금융상품 마크] 예금보험공사 보호금융상품 1인당 최고 1억원', '메리츠화재 / 올바른 100세건강보험',
       '해당 상품은 비갱신형 상품으로 80세, 90세, 100세 만기 중에서 선택할 수 있습니다.',
       '이 보험계약은 예금자보호법에 따라 해약환급금(또는 만기 시 보험금)에 기타지급금을 합한 금액이 1인당 "1억원까지" (본 보험회사의 여타 보호상품과 합산) 보호됩니다. 이와 별도로 본 보험회사 보호상품의 사고보험금을 합산한 금액이 1인당 "1억원까지" 보호됩니다. 다만, 보험계약자 및 보험료납부자가 법인인 보험계약의 경우에는 보호되지 않습니다.',
       '기존 보험계약을 해지하고 새로운 계약 체결 시 보험인수가 거절되거나 보험료가 인상되는 등 보장내용이 달라질 수 있습니다.',
       '지급한도, 면책사항 등에 따라 보험금 지급이 제한될 수 있습니다.',
       '보험계약 전, 자세한 상품내용과 제한사항은 약관 및 상품설명서를 참고하시기 바랍니다.',
       '메리츠화재는 해당 상품에 대해 충분히 설명할 의무가 있으며, 가입자는 가입하기 전 이에 대한 충분한 설명을 들으시기 바랍니다.',
       '본 게시물의 광고 유효기간은 심의필 발급 시점으로부터 1년입니다.',
       '손해보험협회 심의필 000000호(2026.00.00~2027.00.00)']
s = p.slides[11]
for sh in s.shapes:
    if sh.shape_type == 13:
        set_pic(s, sh, K + cfg['end_img'])
        continue
    if not sh.has_text_frame:
        continue
    t = sh.text_frame.text
    if t.startswith('S#'):
        set_text(sh, ['S#%d' % (n + 1)])
    elif t.startswith('[보호금융상품'):
        set_text(sh, END)
    elif t == '(나레이션 없음)':
        set_text(sh, cfg['end_nar'])

for i, sl in enumerate(p.slides):
    for sh in sl.shapes:
        if sh.has_text_frame:
            for k in ['간편', '재검', '시바', '1분', '맞춤', '소견', '청약']:
                if k in sh.text_frame.text:
                    print('LEFT', i + 1, sh.name, k, sh.text_frame.text[:60].replace('\n', '|'))
if WHICH == 'A':
    import sys as _s
    _s.path.insert(0, K)
    from evidence import add_evidence
    add_evidence(p, 'S#3')
p.save(OUT)
print('saved', OUT, 'scenes', n)
