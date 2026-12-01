from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

EV = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/ev/evidence_2025_crop.png'
SCENE = '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/ppt100/kA_9.5.png'
FONT = '맑은 고딕'


def _text(slide, x, y, w, h, paras, size=11, bold_first=False, color=(0x11, 0x11, 0x11)):
    tb = slide.shapes.add_textbox(Emu(x), Emu(y), Emu(w), Emu(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, t in enumerate(paras):
        para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = para.add_run()
        r.text = t
        r.font.size = Pt(size)
        r.font.name = FONT
        r.font.color.rgb = RGBColor(*color)
        if bold_first and i == 0:
            r.font.bold = True
        para.space_after = Pt(4)
    return tb


def add_evidence(prs, scene_label):
    layout = prs.slides[-1].slide_layout
    s = prs.slides.add_slide(layout)
    for ph in list(s.placeholders):
        ph._element.getparent().remove(ph._element)
    W = prs.slide_width
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, Emu(150000), Emu(2400000), Emu(380000))
    bar.fill.solid()
    bar.fill.fore_color.rgb = RGBColor(0xC0, 0x00, 0x00)
    bar.line.fill.background()
    tf = bar.text_frame
    tf.text = '증빙자료'
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    p.runs[0].font.size = Pt(16)
    p.runs[0].font.bold = True
    p.runs[0].font.name = FONT
    p.runs[0].font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    _text(s, 300000, 680000, int(W) - 600000, 700000, [
        f'{scene_label} 영상 내 고지 문구의 출처 증빙',
        "'*생애 주된 일자리를 그만둘 때 평균 나이 52.9세 (통계청, 경제활동인구조사 고령층 부가조사, 2025)'",
    ], size=13, bold_first=True)

    # scene thumbnail (left) + source screenshot (right)
    top = 1500000
    th_h = 4300000
    th_w = int(th_h * 1080 / 1920)
    s.shapes.add_picture(SCENE, Emu(300000), Emu(top), Emu(th_w), Emu(th_h))
    _text(s, 300000, top + th_h + 30000, th_w, 300000, [f'▲ {scene_label} 장면'], size=9, color=(0x55, 0x55, 0x55))

    im = Image.open(EV)
    ev_x = 300000 + th_w + 300000
    ev_w = int(W) - ev_x - 300000
    ev_h = int(ev_w * im.height / im.width)
    if ev_h > 3500000:
        ev_h = 3500000
        ev_w = int(ev_h * im.width / im.height)
    pic = s.shapes.add_picture(EV, Emu(ev_x), Emu(top), Emu(ev_w), Emu(ev_h))
    pic.line.color.rgb = RGBColor(0xBB, 0xBB, 0xBB)
    pic.line.width = Pt(0.75)
    _text(s, ev_x, top + ev_h + 80000, ev_w, 1600000, [
        '▲ 국가데이터처(구 통계청) 보도자료 「2025년 5월 경제활동인구조사 고령층 부가조사 결과」 (게시일 2025-08-06)',
        '해당 문장: 가장 오래 근무한 일자리를 그만둔 사람의 비율은 69.9%이며, 그만둘 당시 평균 연령은 52.9세로 전년동월대비 0.1세 증가',
        '출처 URL: https://mods.go.kr/board.es?mid=a10301010000&bid=210&list_no=437914&act=view&mainXml=Y',
        '화면 캡처일: 2026.12.01',
    ], size=10)
    return s
