import copy, sys
from pptx import Presentation
from pptx.util import Emu, Pt
sys.path.insert(0, '.')
SRC = '../s/orig.pptx'; OUT = 'ppt7_raw.pptx'; CAP = 'capj'
A = '{http://schemas.openxmlformats.org/drawingml/2006/main}'
p = Presentation(SRC)

def set_para(para, text):
    runs = para.runs; rpr = copy.deepcopy(runs[0]._r.find(A + 'rPr')) if runs else None
    for r in list(para._p):
        if r.tag.split('}')[1] in ('r', 'br', 'fld'): para._p.remove(r)
    para.text = text
    if rpr is not None:
        for r in para.runs:
            old = r._r.find(A + 'rPr')
            if old is not None: r._r.remove(old)
            r._r.insert(0, copy.deepcopy(rpr))
def set_text(sh, text):
    ps = sh.text_frame.paragraphs; set_para(ps[0], text)
    for extra in ps[1:]: extra._p.getparent().remove(extra._p)
def col(sh): return 'L' if sh.left < Emu(914400 * 5) else 'R'
def find(slide, side, key):
    r = [s for s in slide.shapes if s.has_text_frame and col(s) == side and f';{key};' in s.name and s.shape_type != 17]
    return r[0] if r else None
def scene(slide, side, no, txt, nar, mot, pt=None):
    set_text(find(slide, side, '992') or find(slide, side, '999'), f'S#{no}')
    for k, v in (('993', txt), ('997', nar), ('995', mot)):
        sh = find(slide, side, k); set_text(sh, v)
        if pt and k == '993':
            for pp in sh.text_frame.paragraphs:
                for r in pp.runs: r.font.size = Pt(pt)
def cap(slide, side, n, top=Emu(1880000), h=Emu(3800000)):
    pics = [s for s in slide.shapes if s.shape_type == 13 and col(s) == side and s.width > Emu(1500000)]
    assert len(pics) == 1, (side, [s.name for s in pics])
    pic = pics[0]; _, rId = slide.part.get_or_add_image_part(f'{CAP}/s{n}.jpg')
    pic._element.blipFill.blip.rEmbed = rId
    sr = pic._element.blipFill.find(A + 'srcRect')
    if sr is not None: pic._element.blipFill.remove(sr)
    w = int(h * 1080 / 1920); x0 = 0 if side == 'L' else 6096000
    pic.left, pic.top, pic.width, pic.height = x0 + (2900000 - w) // 2, top, w, h
    return pic

def dup(src_idx, pos):
    src = p.slides[src_idx]; new = p.slides.add_slide(src.slide_layout)
    tree = new.shapes._spTree
    for el in list(tree):
        if el.tag.split('}')[1] in ('sp', 'pic', 'grpSp', 'graphicFrame', 'cxnSp'): tree.remove(el)
    for el in src.shapes._spTree:
        if el.tag.split('}')[1] in ('sp', 'pic', 'grpSp', 'graphicFrame', 'cxnSp'): tree.append(copy.deepcopy(el))
    lst = p.slides._sldIdLst; e = lst[-1]; lst.remove(e); lst.insert(pos, e)

# scene slides: idx 6 (S1,S2), 7 (S3,S4), new 8,9 (S5-S8), old 8 -> 10 (S9,S10), old 9 -> 11 (S11)
dup(7, 8); dup(7, 9)
S = p.slides

# 기획의도
tbl = [s for s in S[5].shapes if s.has_table][0].table
NAR = ['실비 청구했더니, 자기부담금은 내 몫이래요?', '수술비 부담이 이렇게 크다고?', '헉… 꿈이었네?', '진짜 큰 수술이면, 실비만으론 부족할 수 있잖아요',
       '그래서 나왔다! 메리츠 올케어 꽉 채운 수술비보험', '첫 번째, 전신마취 시간이 길수록, 더 크게 보장!',
       '두 번째, 전신마취·수술·상해사망 중 필요한 것만 골라서 기본계약으로', '세 번째, 종합병원 주요질환 수술은 매년 반복 보장!',
       '필요 없는 건 빼고, 수술비만 꽉 채웠어요!', '내 보험료는 얼마일까? 10초면 확인 끝!', '확인해 보세요!']
set_para(tbl.cell(1, 2).text_frame.paragraphs[0], '\v'.join(NAR))
for extra in tbl.cell(1, 2).text_frame.paragraphs[1:]: extra._p.getparent().remove(extra._p)
set_para(tbl.cell(1, 1).text_frame.paragraphs[0], '실비 있어도 수술비 보험\v필요함을 어필 및\v상품 주요 보장 3가지 소개')
for extra in tbl.cell(1, 1).text_frame.paragraphs[1:]: extra._p.getparent().remove(extra._p)

T = '실비 있어도, 수술비 따로 챙기는 이유'
scene(S[6], 'L', 1, f'{T}\n꿈속\n실비 청구했더니, 자기부담금은 내 몫이래요...', '실비 청구했더니, 자기부담금은 내 몫이래요?',
      '「꿈속」 라벨과 함께 병원 침대에 누운 깁스한 고양이가 식은땀을 흘리며 당황하는 표정')
scene(S[6], 'R', 2, f'{T}\n꿈속\n수술비 부담이 이렇게 크다고?!', '수술비 부담이 이렇게 크다고?',
      '긴 영수증을 든 고양이가 놀라는 표정(?! 효과), 영수증 와이드→미디엄→클로즈업 줌 / 영수증 내 금액·원화·달러 기호 미노출')
scene(S[7], 'L', 3, f'{T}\n헉... 꿈이었네?!', '헉… 꿈이었네?', '침대에서 깨어난 고양이가 놀란 표정(!! 효과)으로 꿈이었음을 표현')
scene(S[7], 'R', 4, f'{T}\n진짜 큰 수술이면, 실비만으론 부족할 수 있잖아요', '진짜 큰 수술이면, 실비만으론 부족할 수 있잖아요',
      '고양이 얼굴 클로즈업, 물음표 효과로 당황스러운 표정 묘사')
scene(S[8], 'L', 5, f'{T}\n그래서 나왔다-!\n메리츠 올케어 꽉 채운 수술비보험', '그래서 나왔다! 메리츠 올케어 꽉 채운 수술비보험',
      '체크리스트를 든 메리 캐릭터가 등장해 상품 소개')
scene(S[8], 'R', 6, f'{T}\n① 길수록 더 크게!\n[기본계약] 전신마취 시간이 길수록, 더 크게 보장!\n※ 지급한도, 면책사항 등에 따라 보험금 지급이 제한될 수 있습니다.',
      '첫 번째, 전신마취 시간이 길수록, 더 크게 보장!',
      '수술실 이미지 위로 「길수록 더 크게!」 스티커 등장 / 동전·지폐 등 돈 요소 및 보장금액 미노출 / 자막 상단 [기본계약] 표기, 하단 지급제한 고지 병기')
scene(S[9], 'L', 7, f'{T}\n② 골라 담기!\n전신마취 / 수술 / 상해사망\n전신마취·수술·상해사망 중 필요한 것만 골라 기본계약으로!',
      '두 번째, 전신마취·수술·상해사망 중 필요한 것만 골라서 기본계약으로', '체크 박스 3개(전신마취·수술·상해사망)가 차례로 체크되며 「골라 담기!」 스티커 등장')
scene(S[9], 'R', 8, f'{T}\n③ 매년 반복 보장!\n2026 / 2027 / 2028\n종합병원 주요질환 수술은 매년 반복 보장!\n※ 특약 가입 시, 각 연간 1회 한도 (종합병원 성인 주요질환 수술)',
      '세 번째, 종합병원 주요질환 수술은 매년 반복 보장!', '탁상 달력이 넘어가며 연도별 체크 표시로 매년 보장됨을 시각적 표현 / 하단 특약 한도 각주 50px 2줄로 노출')
scene(S[10], 'L', 9, f'{T}\n필요 없는 건 빼고, 수술비만 꽉 채웠어요!', '필요 없는 건 빼고, 수술비만 꽉 채웠어요!',
      '구급상자가 화면을 지나가며 전환, 고깔모자 쓴 이모지가 꽃가루와 함께 환호')
scene(S[10], 'R', 10, f'{T}\n내 보험료 확인해보세요!\n(휴대폰 화면) meritz 올케어 꽉 채운 수술비보험 / 수술비만 꽉 채운 맞춤형 / 내 보험료 확인하기 / 생년월일 8자리 / 성별 남자·여자 / 내 보험료 확인하기 >',
      '내 보험료는 얼마일까? 10초면 확인 끝!\n확인해 보세요!', '휴대폰을 든 메리가 윙크, 보험료 확인 화면 노출 및 하단 화살표 깜빡임')
for i, sl in [(1, 6), (2, 6), (3, 7), (4, 7), (5, 8), (6, 8), (7, 9), (8, 9), (9, 10), (10, 10)]:
    cap(S[sl], 'L' if i % 2 else 'R', i)
# end card
end = S[11]
pic = cap(end, 'L', 11)
badge = [s for s in end.shapes if s.shape_type == 13 and s.width < Emu(1500000)]
body = [s for s in end.shapes if s.has_text_frame and ';993;' in s.name][0]
ps = body.text_frame.paragraphs
set_para(ps[0], '[예금보험공사 보호금융상품 마크] 예금보험공사 보호금융상품 1인당 최고 1억원\nmeritz 메리츠화재 / 올케어 꽉 채운 수술비보험\n내 보험료는 얼마? 확인해 보세요! >')
END = ['이 보험계약은 예금자보호법에 따라 해약환급금(또는 만기 시 보험금)에 기타지급금을 합한 금액이 1인당 “1억원까지”(본 보험회사의 여타 보호상품과 합산) 보호됩니다. 이와 별도로 본 보험회사 보호상품의 사고보험금을 합산한 금액이 1인당 “1억원까지” 보호됩니다. 다만, 보험계약자 및 보험료납부자가 법인인 보험계약의 경우에는 보호되지 않습니다.',
       '※ 매년 반복 보장은 특약 가입 시 보장되며, 종합병원 성인 주요질환 수술에 한해 각 연간 1회 한도입니다.',
       '기존 보험계약을 해지하고 새로운 계약 체결 시 보험인수가 거절되거나 보험료가 인상되는 등 보장내용이 달라질 수 있습니다.',
       '*지급한도, 면책사항 등에 따라 보험금 지급이 제한될 수 있습니다.',
       '보험계약 전, 자세한 상품내용과 제한사항은 약관 및 상품설명서를 참고하시기 바랍니다.',
       '메리츠화재는 해당 상품에 대해 충분히 설명할 의무가 있으며, 가입자는 가입하기 전 이에 대한 충분한 설명을 받으시기 바랍니다.',
       '본 광고는 손해보험협회 광고 심의 기준을 준수하였으며 유효기간은 심의일로부터 1년입니다.',
       '손해보험협회 심의필 제OOOOO호(2026.00.00~2027.00.00)']
set_para(ps[2], '\v'.join(END))
for extra in ps[3:]: extra._p.getparent().remove(extra._p)
for pp in body.text_frame.paragraphs:
    for r in pp.runs: r.font.size = Pt(8)
set_text([s for s in end.shapes if s.has_text_frame and ';992;' in s.name][0], 'S#11')
for b in badge: b._element.getparent().remove(b._element)
print('badge', [(b.name, b.left, b.top) for b in badge], 'pic', pic.left, pic.top)
p.save(OUT)
