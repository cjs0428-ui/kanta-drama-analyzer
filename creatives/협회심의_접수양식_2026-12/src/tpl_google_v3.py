"""구글 협회심의 양식: 사용자 제공 구글PMAX 100세 협회심의안(google_user_base.pptx) 구조·디자인 그대로, 내용만 입력칸으로."""
import sys
sys.path.insert(0, '/tmp/claude-0/-home-user-kanta-drama-analyzer/841a2249-e19b-55c1-8188-ca8037a85c33/scratchpad/kyo')
from tpl_v2 import *

BASE = K + 'google_user_base.pptx'


def build(out):
    p = Presentation(BASE)
    S = list(p.slides)
    # 1 표지
    set_text(find(S[0], 'TextBox 6'), '상품명 입력')
    cover_clear(S[0], '')
    note_cover(S[0])
    # 4 기획의도: 내용 칸만 입력칸
    t = find(S[3], '표 3').table
    for row in list(t.rows)[1:]:
        lab = row.cells[0].text.strip()
        cell_text(row.cells[1], f'[{lab} 입력]')
    # 5 심의 원안: 문구 표 → 입력칸 (노출지면 목록·노출조합 예시·주석은 그대로)
    for sh in S[4].shapes:
        if sh.has_table:
            for k, row in enumerate(list(sh.table.rows)[1:], 1):
                cell_text(row.cells[1], f'[심의 문구 {k} 입력]')
    # 6 [심의원안2] 협회심의 영역: 이미지 1개 → 자리표시
    ph_pictures(p, {5}, lambda i, pic, r: ['[심의원안2] 이미지 삽입', '대표 사이즈 1종', '협회 심의필 포함'])
    set_text(find(S[5], 'Rectangle 38'), '[사이즈 입력] ex) 1080 x 1920')
    # 7 증빙
    s = S[6]
    ph_pictures(p, {6}, lambda i, pic, r: ['증빙 자료 캡처 삽입', '(출처 페이지 · 해당 문구 표시)'])
    set_text(find(s, 'TextBox 20'), '심의원안N ‘[증빙 대상 문구]’ 문구 증빙')
    set_text(find(s, 'Google Shape;992;g31935db2f39_1_1505'), 'np')
    set_text(find(s, 'TextBox 22'), ['-기관: [자료 발표 기관]', '-자료명: [보도자료/통계명] (발표일) 페이지',
                                     '-내용: [소재 내 문구와 대응되는 원문 수치]', '-URL: [출처 링크]'])
    set_text(find(s, 'TextBox 4'), '[출처 URL]')
    # 작성 가이드 (접수 시 삭제)
    guide_slide(p, S[2], {'직사각형 4'}, '직사각형 4', '[작성 가이드] 접수 시 삭제',
                GUIDE_ROWS + [('반응형 (구글)', '제목 · 긴 제목 · 설명 = 심의 원안 페이지 표 (준법심의 영역, 노출지면 목록·노출조합 예시 포함)\n협회심의 영역 페이지에는 이미지만 기재 (텍스트 표 없음) · 이미지 1장 = 1페이지 · 대표 사이즈 1종')])
    compress(p)
    renumber(p)
    p.save(out)


if __name__ == '__main__':
    build(O + '협회심의_접수양식_구글.pptx')
    print('ok')
