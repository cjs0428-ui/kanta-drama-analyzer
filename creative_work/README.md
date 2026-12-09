# Ohouse creative work (backup)

Working files for the Ohouse JP creatives, kept here so they survive cloud-container resets.

## Contents
- `table12/` — Ohouse table category popular TOP12 motion video
  - `top12.json`, `raw/t_popular.json`: product data (2026-12-09, order=popular, category 1122)
  - `img/`, `opt/`: product images
  - `out/prev_*.mp4`: preview videos with audio (9:16 / 1:1 / 16:9); `_v_*.mp4`: video only; `bgm.wav`, `sfx.wav`, `_mix.wav`: audio stems
  - The logo is still a placeholder (`logo_dl/logo_placeholder.png`).
- `storage/` — storage category year-end cleaning creative plan
  - `picks.json`, `raw/`: product data (categories 1140, 1140xx, 1125)
  - `plan/board_01_concept.png`, `plan/board_02_storyboard.png`, `plan/frames_9x16/`
- `scripts/` — generators: `t12_layers.py`, `t12_anim.py`, `t12_audio.py`, `st_plan.py`, `st_board.py`
- `nr/batch.js` — Playwright SVG→PNG renderer

## Restore in a new container
Scripts use the base path in their `B=` line. Copy this folder's contents there (or edit `B=`), then:
1. `pip install budoux`
2. Fonts (not committed, ~10 MB each) into `<base>/fonts/` and `~/.fonts/`, then `fc-cache -f`:
   - https://raw.githubusercontent.com/google/fonts/main/ofl/notosansjp/NotoSansJP%5Bwght%5D.ttf → `NotoSansJP-VF.ttf`
   - https://raw.githubusercontent.com/google/fonts/main/ofl/notosanskr/NotoSansKR%5Bwght%5D.ttf → `NotoSansKR-VF.ttf`
3. Table video: `python3 scripts/t12_layers.py 916|11|169`, `python3 scripts/t12_audio.py out/_mix.wav out/bgm.wav out/sfx.wav`, `python3 scripts/t12_anim.py <fmt> out.mp4`, then mux audio with ffmpeg.
4. Storage plan: `python3 scripts/st_plan.py && python3 scripts/st_board.py`
