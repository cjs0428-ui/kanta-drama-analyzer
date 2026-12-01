import copy, sys
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from lxml import etree
from PIL import Image

W = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/img100/'
FX = W + 'fixed/'
EV = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/ev2/evidence_65_24x.png'
PROD = '올바른 100세 건강보험'
COPY_MERI = ['나이 들수록 늘어나는 병원비, 보험료까지 오를까 걱정되셨나요?',
             '가입할 때 정한 보험료가 납입기간 동안 그대로인',
             '메리츠 올바른 100세 건강보험으로 미리미리 대비하세요! (비갱신형)']
COPY_CAR = ['아침부터 날아온 보험 갱신 알림, 보험료가 또 올랐다고요?',
            '가입할 때 정한 보험료가 납입기간 동안 그대로인',
            '메리츠 올바른 100세 건강보험으로 미리미리 대비하세요! (비갱신형)']
TITLE = '내 예상 보험료 확인하기'
EV_TEXT = ['-기관: 질병관리청 (원자료: 국민건강보험공단·건강보험심사평가원, 2024년 건강보험통계(2025))', '',
           '-자료명: 보도자료 「2025 만성질환 현황과 이슈 발간」 (2025.12.29) 4p', '',
           '-내용: 2024년 65세 이상 고령자의 1인당 연평균 진료비는 551만 원으로 전체 인구의 1인당 연평균 진료비 226만 원보다 2.4배 높음', '',
           '-URL: https://www.kdca.go.kr/bbs/kdca/42/304172/download.do']


def set_text(sh, lines):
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
            end = np_.find(qn('a:endParaRPr'))
            if end is not None:
                np_.remove(end)
                np_.append(end)
        tb.append(np_)


def swap(slide, pic, path):
    _, rId = slide.part.get_or_add_image_part(path)
    pic._element.blipFill.find(qn('a:blip')).set(qn('r:embed'), rId)


def fit_pic(slide, path, box, label=None):
    x, y, w, h = box
    im = Image.open(path)
    r = im.width / im.height
    if w / h > r:
        pw, ph = int(h * r), h
    else:
        pw, ph = w, int(w / r)
    px, py = x + (w - pw) // 2, y + (h - ph) // 2
    pic = slide.shapes.add_picture(path, Emu(px), Emu(py), Emu(pw), Emu(ph))
    pic.line.color.rgb = RGBColor(0xCC, 0xCC, 0xCC)
    pic.line.width = Pt(0.5)
    if label:
        tb = slide.shapes.add_textbox(Emu(x), Emu(py + ph + 40000), Emu(w), Emu(300000))
        p = tb.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        rr = p.add_run()
        rr.text = label
        rr.font.size = Pt(11)
        rr.font.bold = True
    return pic


def pics_in(sh):
    if sh.shape_type == 6:
        out = []
        for c in sh.shapes:
            out += pics_in(c)
        return out
    return [sh] if sh.shape_type == 13 else []


def drop_slides(p, idxs):
    lst = p.slides._sldIdLst
    ids = list(lst)
    for i in sorted(idxs, reverse=True):
        rid = ids[i].get(qn('r:id'))
        p.part.drop_rel(rid)
        lst.remove(ids[i])


def rep_runs(sh, a, b):
    for para in sh.text_frame.paragraphs:
        for r in para.runs:
            if a in r.text:
                r.text = r.text.replace(a, b)


def clear_cell(cell, text=''):
    ps = cell.text_frame.paragraphs
    if ps[0].runs:
        ps[0].runs[0].text = text
        for r in ps[0].runs[1:]:
            r.text = ''
    else:
        ps[0].add_run().text = text
    for e in ps[1:]:
        e._p.getparent().remove(e._p)


def copy_block(slide, lines):
    """fill the two copy shapes: the preview one and the numbered '1)' list one"""
    for sh in slide.shapes:
        if not sh.has_text_frame:
            continue
        t = sh.text_frame.text
        if 'Google Shape;112' in sh.name:
            if t.strip().startswith('1)'):
                set_text(sh, ['1)'] + lines)
            else:
                set_text(sh, lines)
        elif 'Google Shape;111' in sh.name and ('보험료' in t):
            set_text(sh, [TITLE])


def build_meta(out):
    p = Presentation(W + 'ref_meta.pptx')
    S = p.slides
    for sh in S[0].shapes:
        if sh.has_text_frame and '치아보험' in sh.text_frame.text:
            set_text(sh, [PROD])
    for sh in S[4].shapes:
        if sh.has_table:
            rows = list(sh.table.rows)
            clear_cell(rows[2].cells[1], '공감 + 비갱신형(가입할 때 정한 보험료 그대로) 소구')
            clear_cell(rows[3].cells[1], '・ 나이 들수록 늘어나는 병원비와 비갱신형 보험료를 대비시켜 놀란 메리 캐릭터로 공감 유발 / '
                                         '・ 갱신 알림에 놀라는 4컷 만화 + 보장 카드 3종(5대 질환 관혈수술비 · 가입할 때 보험료 그대로 · 80·90·100세 만기 선택)을 '
                                         '컬렉션 형태 1개 소재로 구성해 올바른 100세 건강보험의 핵심 보장을 한눈에 전달')
    # slide 6: 놀란메리 single creative
    s = S[5]
    copy_block(s, COPY_MERI)
    for sh in s.shapes:
        if sh.shape_type == 13:
            swap(s, sh, FX + 'meri_1x1.png')
    # slide 7: enlarged — show the 3 sizes
    s = S[6]
    g = [sh for sh in s.shapes if sh.shape_type == 6][0]
    box = (g.left, g.top, g.width, g.height)
    g._element.getparent().remove(g._element)
    x, y, w, h = box
    x = 400000
    w = int(p.slide_width) - 800000
    cw = w // 3 - 120000
    fit_pic(s, FX + 'meri_1x1.png', (x, y, cw, h - 350000), '1080 x 1080')
    fit_pic(s, FX + 'meri_1200x628.png', (x + cw + 180000, y, cw, h - 350000), '1200 x 628')
    fit_pic(s, FX + 'meri_9x16.png', (x + 2 * (cw + 180000), y - 600000, cw, h + 600000 - 350000), '1080 x 1920')
    # slide 10: carousel / collection
    s = S[9]
    copy_block(s, COPY_CAR)
    cards = [FX + 'frame_2603.png', FX + 'frame_2604.png', FX + 'frame_2605.png']
    for sh in s.shapes:
        if sh.shape_type == 13:
            swap(s, sh, FX + 'frame_2602.png')
        elif sh.shape_type == 6:
            ps = sorted(pics_in(sh), key=lambda q: q.left)
            for q, c in zip(ps, cards):
                swap(s, q, c)
    # slide 11: enlarged collection
    s = S[10]
    for sh in s.shapes:
        if sh.shape_type == 6:
            ps = sorted(pics_in(sh), key=lambda q: q.left)
            for q, c in zip(ps, [FX + 'frame_2602.png'] + cards):
                swap(s, q, c)
    # slide 12: collection exposure mock
    s = S[11]
    for sh in s.shapes:
        if sh.has_text_frame and '컬렉션 소재 노출 예시' in sh.text_frame.text:
            rep_runs(sh, '11p', '9p')
        if sh.shape_type == 13:
            box = (sh.left, sh.top, sh.width, sh.height)
            sh._element.getparent().remove(sh._element)
            fit_pic(s, W + 'collection_mock.png', (box[0] - 600000, box[1], box[2] + 1200000, box[3]))
    # slide 13: evidence
    s = S[12]
    for sh in list(s.shapes):
        if sh.has_text_frame and sh.text_frame.text.startswith('-기관'):
            set_text(sh, EV_TEXT)
        elif sh.has_text_frame and '문구 증빙' in sh.text_frame.text:
            set_text(sh, ['6~7p ‘65세 이상 1인당 병원비 2.4배’ 문구 증빙'])
        elif sh.shape_type == 13:
            box = (sh.left, sh.top, sh.width, sh.height)
            sh._element.getparent().remove(sh._element)
            fit_pic(s, EV, box)
    drop_slides(p, [7, 8])
    leftovers(p)
    p.save(out)


def build_google(out):
    p = Presentation(W + 'ref_google.pptx')
    S = p.slides
    s = S[0]
    for sh in list(s.shapes):
        if sh.has_text_frame:
            t = sh.text_frame.text
            if '변경심의 접수' in t:
                rep_runs(sh, '변경심의', '정규심의')
            elif t.strip() == '올바른 100세건강보험':
                set_text(sh, [PROD])
            elif '이미 심의 완료된' in t:
                sh._element.getparent().remove(sh._element)
        if sh.has_table:
            for r in sh.table.rows:
                k = r.cells[0].text
                if k == '부서장승인일':
                    clear_cell(r.cells[1], '(  2026.    .    )')
                else:
                    clear_cell(r.cells[1], '')
    def strip_group_text(sl):
        for sh in sl.shapes:
            if sh.shape_type == 6:
                for c in list(sh.shapes):
                    if c.has_text_frame and c.text_frame.text.strip():
                        c._element.getparent().remove(c._element)
    strip_group_text(S[3]); strip_group_text(S[4])
    s = S[3]
    copy_block(s, COPY_MERI)
    for sh in s.shapes:
        if sh.has_text_frame and '등록한 영상소재' in sh.text_frame.text:
            rep_runs(sh, '영상소재', '이미지소재')
        for q in pics_in(sh):
            swap(s, q, FX + 'meri_9x16.png')
    tb = s.shapes.add_textbox(Emu(6300000), Emu(6250000), Emu(5500000), Emu(300000))
    r = tb.text_frame.paragraphs[0].add_run()
    r.text = '*소재 사이즈: 1080x1920 / 1080x1080 / 1200x628 (사이즈별 동일 문구·이미지)'
    r.font.size = Pt(10)
    r.font.color.rgb = RGBColor(0xE5, 0x32, 0x2B)
    s = S[4]
    TITLES = ['메리츠 올바른 100세 건강보험', '내 보험료 확인하기 메리츠', '비갱신형 100세 건강보험', '100세 건강보험료 계산하기', '메리츠 비갱신형 건강보험']
    LONG = ['갱신할 때마다 보험료가 오를까 걱정된다면? 메리츠 올바른 100세 건강보험',
            '가입할 때 정한 보험료가 납입기간 내내 그대로, 메리츠 비갱신형 건강보험',
            '20년만 내면 100세까지 보장(20년납, 100세 만기 가입 시) 올바른 100세 건강보험',
            '나이 들수록 늘어나는 병원비, 보험료는 그대로인 비갱신형 건강보험',
            '암·뇌혈관·허혈성심장질환 진단비까지 담는 올바른 100세 건강보험(특약 가입 시)']
    DESC = ['메리츠화재 올바른 100세 건강보험, 내 보험료 확인하기',
            '비갱신형은 납입기간 동안 보험료 변동 없음! 메리츠 올바른 100세 건강보험',
            '80세·90세·100세 만기 중 선택 가능한 비갱신형 건강보험, 내 보험료부터 확인해 보세요',
            '수술비는 수술코드당 연간 3회까지 보장(특약 가입 시), 메리츠 올바른 100세 건강보험',
            '초기 보험료가 부담된다면 해약환급금 미지급형도 있어요. 메리츠 올바른 100세 건강보험']
    tabs = [sh for sh in s.shapes if sh.has_table]
    tabs.sort(key=lambda t: (t.top, t.left))
    labels = {sh.name: sh.text_frame.text.strip() for sh in s.shapes if sh.has_text_frame}
    # map tables to their headings by nearest label above
    heads = [(sh.top, sh.left, sh.text_frame.text.strip()) for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip() in ('광고 제목', '긴 광고 제목', '설명')]
    for t in tabs:
        cand = [h for h in heads if h[0] < t.top and abs(h[1] - t.left) < 900000]
        name = max(cand, key=lambda h: h[0])[2] if cand else None
        vals = {'광고 제목': TITLES, '긴 광고 제목': LONG, '설명': DESC}.get(name)
        if not vals:
            continue
        for r, v in zip(list(t.table.rows)[1:], vals):
            clear_cell(r.cells[1], v)
    for sh in s.shapes:
        if sh.has_text_frame:
            t = sh.text_frame.text
            if t.startswith('변경 심의안_구글'):
                set_text(sh, ['심의안_구글(PMAX)_이미지 / 광고 제목, 긴 광고 제목, 설명'])
            elif '변경 심의' in t:
                set_text(sh, ['구글 PMAX 정규 심의 (이미지 소재: 놀란 메리)'])
        for q in pics_in(sh):
            swap(s, q, FX + 'meri_9x16.png')
    s = S[11]
    for sh in list(s.shapes):
        if sh.has_text_frame:
            t = sh.text_frame.text.strip()
            if t == '그때가 소득은 줄어드는 시기잖아요':
                set_text(sh, ['‘65세 이상 1인당 병원비 2.4배’ 문구 증빙'])
                sh.width = Emu(7000000)
            elif t == 'S#5':
                set_text(sh, ['4p'])
            elif t.startswith('https://'):
                set_text(sh, ['https://www.kdca.go.kr/bbs/kdca/42/304172/download.do'])
        if sh.shape_type == 13:
            box = (sh.left, sh.top, sh.width, sh.height)
            sh._element.getparent().remove(sh._element)
            fit_pic(s, EV, box)
            tb = s.shapes.add_textbox(Emu(box[0] + box[2] + 400000), Emu(box[1]), Emu(5600000), Emu(3000000))
            tf = tb.text_frame; tf.word_wrap = True
            for i, ln in enumerate([x for x in EV_TEXT if x]):
                para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                r = para.add_run(); r.text = ln; r.font.size = Pt(12)
                para.space_after = Pt(8)
    drop_slides(p, list(range(5, 11)))
    leftovers(p)
    p.save(out)


def leftovers(p):
    for i, sl in enumerate(p.slides):
        for sh in sl.shapes:
            txt = sh.text_frame.text if sh.has_text_frame else ''
            if sh.has_table:
                txt = ' '.join(c.text for r in sh.table.rows for c in r.cells)
            for k in ['치아', '치과', '잇몸', '임플란트', '실비', '세컨', '지금', '소나무', '3195', '2095', '변경심의', '영상 내']:
                if k in txt:
                    print('LEFT', i + 1, sh.name, k, txt[:70].replace('\n', '|'))


if __name__ == '__main__':
    build_meta(W + 'out_meta.pptx')
    build_google(W + 'out_google.pptx')
    print('saved')
