"""Higgsfield nano_banana_3 무문자 배경판(hf_raw/*) → 원본 기하에 정합(ECC affine) · 저주파 색보정 · 문자/오브젝트 영역 외에는 원본 픽셀 사용 → plate/<key>.png, plate/<key>_mask.png
usage: python3 make_plate.py"""
import cv2, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__)); I = H + '/../../이미지_261215/'
for k, f in [('P1', 'P1_sq'), ('P2', 'P2_tall'), ('G1', 'G1_sq'), ('G2', 'G2_tall'), ('D1', 'D1_sq'), ('D2', 'D2_tall')]:
    o = cv2.imread(I + f + '.png'); h, w = o.shape[:2]
    ai = cv2.resize(cv2.imread(f'{H}/hf_raw/{k}.png'), (w, h), interpolation=cv2.INTER_AREA)
    g1 = cv2.GaussianBlur(cv2.cvtColor(o, cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(np.float32)
    g2 = cv2.GaussianBlur(cv2.cvtColor(ai, cv2.COLOR_BGR2GRAY), (0, 0), 3).astype(np.float32)
    M = np.eye(2, 3, dtype=np.float32)
    if k[0] != 'D': pass  # 무늬 없는 그라데이션: 정합 대상 특징 없음 → 동일 기하(리사이즈만)
    else:
     try:
         _, M = cv2.findTransformECC(g1, g2, M, cv2.MOTION_AFFINE, (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
     except cv2.error as e: print(k, 'ECC fail', e)
    ai = cv2.warpAffine(ai, M, (w, h), flags=cv2.INTER_LINEAR + cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)
    m = np.zeros((h, w), np.uint8)
    for it in range(3):
        keep = cv2.dilate(m, np.ones((61, 61), np.uint8)) == 0
        diff = o.astype(np.float32) - ai
        corr = np.zeros_like(diff); s = 41 if k[0] == 'D' else 160
        num = cv2.GaussianBlur(diff * keep[..., None], (0, 0), s); den = cv2.GaussianBlur(keep.astype(np.float32), (0, 0), s)[..., None]
        corr = num / np.maximum(den, 1e-3)
        aic = np.clip(ai + corr, 0, 255)
        d = np.abs(o.astype(np.float32) - aic).sum(2)
        m = cv2.dilate((d > 36).astype(np.uint8), np.ones((9, 9), np.uint8))
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((15, 15), np.uint8))
    fm = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2)[..., None]; fm = np.maximum(fm, m[..., None])
    pl = (o * (1 - fm) + aic * fm + .5).astype(np.uint8)
    cv2.imwrite(f'{H}/plate/{k}.png', pl); cv2.imwrite(f'{H}/plate/{k}_mask.png', m * 255)
    print(k, M.round(4).tolist(), m.mean())
