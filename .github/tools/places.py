"""Where a block or item picture and its model live in the pack. block('ttt_x_tl') gives 'block/games/tictactoe/ttt_x_tl'.
The names of items, fonts and blocks in the game do not depend on this. A new kind of thing gets its own line here."""
import re, os
ITEMS = (('hat_|wumpus_hat', 'cosmetics/hats'), ('wumpus_plushie', 'cosmetics/plushies'), ('badges$|banner_frame|title_ico_model', 'cosmetics/badges'), ('coin', 'currency'), ('saber_', 'collectibles/sabers'),
         ('giftbox_|premium_token', 'collectibles'), ('color_palette|paintbrush', 'games/place'), ('laser_', 'games/lasertag'), ('corner_|games_wall|plant_wall_', 'lobby/walls'), ('sign_', 'lobby/signs'),
         ('npc_shopkeeper', 'lobby/shopkeeper'), ('leave_|link_|mobile_phone|heads_|trade_accept_|head_2d', 'interface'))
BLOCKS = (('ttt_', 'games/tictactoe'), ('c4_', 'games/connectfour'), ('stars_', 'stars'), ('glass_', 'glass'), ('teleport_pad_', 'teleport_pad'), (r'\w+_slab(_top)?$', 'slabs'), (r'\w+_stairs(_inner|_outer)?$', 'stairs'),
          ('carpet_|trapdoor_', 'trapdoors'), (r'lava|music_bars|speaker_|arrows_|\w+_lines_|neon_pillar|equalizer|lightbars|bubbles|line_|06', 'lights'), ('', 'panels'))
def place(kind, rules, name):
    if '/' in name: return f'{kind}/{name}'   # already says its folder
    for start, folder in rules:
        if re.match(start, name): return f'{kind}/{folder}/{name}'
    raise SystemExit(f'places.py has no folder for the {kind} "{name}" yet')
item, block = (lambda name: place('item', ITEMS, name)), (lambda name: place('block', BLOCKS, name))
def ready(path): os.makedirs(os.path.dirname(path), exist_ok=True); return path
