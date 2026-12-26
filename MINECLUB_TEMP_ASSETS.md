# TEMPORARY Mineclub assets — REMOVE BEFORE RELEASE

Used with permission from the Mineclub administration for development only.
Condition: must be removed/replaced before public release.

Files (prefixed tmp_mc_ in the standard texture folders):
- assets/clubtopia/textures/titles/tmp_mc_ttt_banner.png  (from tabletop/banner.png, bottom banner)

Referenced by:
- assets/minecraft/font/default.json        (provider for  — remove on removal)

The Tic Tac Toe and Connect Four block textures were replaced with our own on 2026-12-26
(`.github/tools/blocks.py`).
- `assets/minecraft/textures/clubtopia/ui/games_menu.png` — composed from Mineclub `ui/menu_titles/menu_titles.png` (GAMES MENU title), `games/tabletop/banner.png` (TTT + Connect 4 banners), and the 4slotuis panel chrome
- `assets/minecraft/textures/clubtopia/ui/phone_{settings,games,party}.png` — composed from Mineclub `font/ascii.png` (pixel font) + `ui/mobile_phone/games.png` tiles + 4slotuis list-panel chrome
