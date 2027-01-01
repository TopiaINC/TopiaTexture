#!/usr/bin/env python3
"""Blocks of our own for the looks that used to replace Minecraft's blocks: note blocks for whole cubes, waxed copper for slabs,
stairs, carpet and trapdoors (waxed looks like unwaxed, so builders lose nothing), item models for glass. Textures are in
assets/clubtopia/textures/block (see places.py). Writes models, block states, items and names here, and prints the entries for blocks.yml."""
from places import block
from star_blocks import names as star_names
import json, os
A = 'assets/'; C = A + 'clubtopia/'; V = A + 'minecraft/'
CUBES = [('navy_panel', 'Navy Panel'), ('glow_panel', 'Glow Panel'), ('carbon', 'Carbon'), ('night_floor', 'Night Floor'), ('light_stripes', 'Light Stripes'),
         ('dark_weave', 'Dark Weave'), ('dark_speckle', 'Dark Speckle'), ('white_panel', 'White Panel'), ('pink_patches', 'Pink Patches'), ('purple_cracks', 'Purple Cracks'),
         ('grey_panel', 'Grey Panel'), ('dark_panel', 'Dark Panel'), ('warning', 'Warning'), ('purple_plain', 'Plain Purple'), ('grey_rock', 'Grey Rock'), ('dark_rock', 'Dark Rock')]
TURN = {'north': 180, 'east': 270, 'south': 0, 'west': 90}   # as glazed terracotta
STARS = {'cyan': TURN, 'light_gray': TURN, 'orange': TURN, 'light_blue': TURN, 'yellow': TURN, 'brown': ['south'], 'lime': ['south'], 'magenta': ['south'], 'purple': ['south']}
GLASS = {'glass_glow': 0, 'glass_cyan': 0, 'glass_purple': 1, 'glass_black': 1, 'glass_stripes': 1, 'glass_waves': 1}   # 1: has a border or a pattern
LOOK = {'night_floor': 'Night Floor', 'carbon': 'Carbon', 'light_stripes': 'Light Stripes', 'black': 'Black', 'navy_panel': 'Navy Panel'}
SLABS = {'': 'night_floor', 'exposed_': 'carbon', 'weathered_': 'light_stripes', 'oxidized_': 'black'}
STAIRS = {'': 'night_floor', 'exposed_': 'navy_panel', 'weathered_': 'light_stripes', 'oxidized_': 'black'}
TRAPS = {'': ('dark_speckle', 'Dark Speckle Carpet'), 'exposed_': ('black', 'Black Trapdoor'), 'weathered_': ('pink_patches', 'Pink Trapdoor'), 'oxidized_': ('white_panel', 'White Trapdoor')}
tex = lambda n: 'minecraft:block/black_concrete' if n == 'black' else 'clubtopia:' + block(n)
def put(path, d):
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path, 'w').write(json.dumps(d, indent=2) + '\n')
def item(path, model): put(path, {'model': {'type': 'minecraft:model', 'model': model}})
def turned(model, x=0, y=0, lock=False):
    d = {'model': 'clubtopia:' + (model if '/' in model else block(model))}
    if x: d['x'] = x
    if y % 360: d['y'] = y % 360
    if lock and len(d) > 1: d['uvlock'] = True
    return d
states, yml, names, n = {}, [], {}, 0
def note(id, name, model, y=0, light=False):
    global n
    ins, k = ('xylophone', 'chime')[n // 25], n % 25; n += 1
    states[f'instrument={ins},note={k},powered=true'] = turned(model, y=y)
    yml.append(f'  {id}:\n    name: "<white><bold>{name}"\n    instrument: {ins.upper()}\n    note: {k}\n    powered: true\n' + ('    light: true\n' if light else ''))
    item(f'{C}items/{id}.json', 'clubtopia:' + block(model))
def cube(id, name):
    m = {'parent': 'minecraft:block/cube_all', 'textures': {'all': tex(id)}}
    if 'glow_panel' in id: m['elements'] = [{'from': [0, 0, 0], 'to': [16, 16, 16], 'light_emission': 15, 'faces': {f: {'texture': '#all', 'cullface': f} for f in ('down', 'up', 'north', 'south', 'west', 'east')}}]
    put(f'{C}models/{block(id)}.json', m); note(id, name, id, light='glow_panel' in id)
for id, name in CUBES: cube(id, name)
for c, ways in STARS.items():
    id = 'stars_' + c   # pictures and models: star_blocks.py
    for w in ways:
        note(id + ('_' + w if len(ways) > 1 else ''), f"Stars {c.replace('_', ' ').title()}" + (f' ({w.title()})' if len(ways) > 1 else ''), id, TURN[w])
        k = list(states)[-1]; states[k] = [{**turned(name, y=TURN[w]), 'weight': weight} for weight, name in star_names(c)]   # the game picks one by place
put(f'{C}models/block/panels/smithing_top.json', {'parent': 'minecraft:block/cube_all', 'textures': {'all': 'minecraft:block/smithing_table_top'}}); note('smithing_top', 'Smithing Top', 'smithing_top')
for shade in ('purple', 'violet', 'magenta'): cube('glow_panel_' + shade, f'Glow Panel ({shade.title()})')   # last: a new block takes the next free state, the others keep theirs
for g, border in GLASS.items():   # shown by displays over barriers: only top and bottom where sheets lie in the floor, all sides for single blocks
    f = {s: {'uv': [0, 0, 16, 16], 'texture': '#all'} for s in (('down', 'up', 'north', 'south', 'west', 'east') if border else ('down', 'up'))}
    put(f'{C}models/{block(g)}.json', {'parent': 'minecraft:block/block', 'textures': {'all': tex(g), 'particle': tex(g)}, 'elements': [{'from': [0, 0, 0], 'to': [16, 16, 16], 'faces': f}]}); item(f'{C}items/{g}.json', 'clubtopia:' + block(g))
for g, border in GLASS.items():   # sheets of n x m blocks as one picture facing south; the plugin stretches and turns them
    for n_ in (1, 2, 4, 8, 16) if border else (1,):
        for m_ in (1, 2, 4, 8, 16) if border else (1,):
            u, v = 16 / n_, 16 / m_; id = f'{g}_{n_}x{m_}'
            put(f'{C}models/block/glass/{id}.json', {'parent': 'minecraft:block/block', 'textures': {'all': tex(g), 'particle': tex(g)}, 'elements': [
                {'from': [a * u, b * v, 8], 'to': [(a + 1) * u, (b + 1) * v, 8], 'faces': {'south': {'uv': [0, 0, 16, 16], 'texture': '#all'}}} for a in range(n_) for b in range(m_)]})
            item(f'{C}items/{id}.json', 'clubtopia:block/glass/' + id)
put(f'{C}models/block/glass/glass_cyan_cube.json', {'parent': 'minecraft:block/cube_all', 'textures': {'all': tex('glass_cyan')}}); item(f'{C}items/glass_cyan_cube.json', 'clubtopia:block/glass/glass_cyan_cube')
put(f'{C}models/block/glass/glass_waves_pane.json', {'parent': 'minecraft:item/generated', 'textures': {'layer0': tex('glass_waves')}}); item(f'{C}items/glass_waves_pane.json', 'clubtopia:block/glass/glass_waves_pane')
for l in set(SLABS.values()) | set(STAIRS.values()):
    t = {'bottom': tex(l), 'top': tex(l), 'side': tex(l)}
    for part, p in (('slab', 'slab'), ('slab_top', 'slab_top'), ('stairs', 'stairs'), ('stairs_inner', 'inner_stairs'), ('stairs_outer', 'outer_stairs')):
        if l in (SLABS if 'slab' in part else STAIRS).values(): put(f'{C}models/{block(l + '_' + part)}.json', {'parent': 'minecraft:block/' + p, 'textures': t})
put(f'{C}models/block/panels/black.json', {'parent': 'minecraft:block/cube_all', 'textures': {'all': tex('black')}})
for w, l in SLABS.items():
    b = f'waxed_{w}cut_copper_slab'; put(f'{V}blockstates/{b}.json', {'variants': {'type=bottom': turned(l + '_slab'), 'type=top': turned(l + '_slab_top'), 'type=double': turned(l)}})
    item(f'{V}items/{b}.json', f'clubtopia:block/slabs/{l}_slab'); names['block.minecraft.' + b] = LOOK[l] + ' Slab'
for w, l in STAIRS.items():
    b = f'waxed_{w}cut_copper_stairs'; v = {}
    for f, y in (('east', 0), ('south', 90), ('west', 180), ('north', 270)):
        for h in ('bottom', 'top'):
            for s in ('straight', 'inner_left', 'inner_right', 'outer_left', 'outer_right'):
                add = 0 if s == 'straight' else (-90 if 'left' in s else 0) if h == 'bottom' else (0 if 'left' in s else 90)
                v[f'facing={f},half={h},shape={s}'] = turned(l + '_stairs' + ('' if s == 'straight' else '_' + s.split('_')[0]), 180 * (h == 'top'), y + add, True)
    put(f'{V}blockstates/{b}.json', {'variants': v}); item(f'{V}items/{b}.json', f'clubtopia:block/stairs/{l}_stairs'); names['block.minecraft.' + b] = LOOK[l] + ' Stairs'
for w, (l, name) in TRAPS.items():
    b = f'waxed_{w}copper_trapdoor'; v = {}; m = ('carpet_' if not w else 'trapdoor_') + l
    for part in ('bottom', 'top', 'open') if w else ('bottom', 'top'):
        put(f'{C}models/block/trapdoors/{m}_{part}.json', {'parent': 'minecraft:block/carpet', 'textures': {'wool': tex(l)}} if not w and part == 'bottom' else {'parent': 'minecraft:block/template_orientable_trapdoor_' + part, 'textures': {'texture': tex(l)}})
    for f, y in (('north', 0), ('east', 90), ('south', 180), ('west', 270)):
        for h in ('bottom', 'top'):
            v[f'facing={f},half={h},open=false'] = turned(f'{m}_{h}', y=y); v[f'facing={f},half={h},open=true'] = turned(m + '_open', 180 * (h == 'top'), y + 180 * (h == 'top'))
    if not w:   # no trapdoor is left: the purple carpet is the dark one facing south. Its item carries that direction (block_state), see the vault
        for part in ('bottom', 'top'): put(f'{C}models/block/trapdoors/carpet_purple_knit_{part}.json', {'parent': 'minecraft:block/carpet', 'textures': {'wool': tex('purple_knit')}} if part == 'bottom' else {'parent': 'minecraft:block/template_orientable_trapdoor_' + part, 'textures': {'texture': tex('purple_knit')}})
        for k in v:   # a click opens it on the player's own screen until the server says no (CarpetGuard), so open looks the same as closed
            if 'open=true' in k: v[k] = dict(v[k.replace('open=true', 'open=false')])
            if 'facing=south' in k: v[k]['model'] = v[k]['model'].replace('carpet_' + l, 'carpet_purple_knit')
        item(f'{C}items/purple_carpet.json', 'clubtopia:block/trapdoors/carpet_purple_knit_bottom')
    put(f'{V}blockstates/{b}.json', {'variants': v}); item(f'{V}items/{b}.json', f'clubtopia:block/trapdoors/{m}_bottom'); names['block.minecraft.' + b] = name
p = V + 'blockstates/note_block.json'; raw = open(p).read(); d = json.loads(raw)
for k, v in states.items(): d['variants'][k] = v
open(p, 'w').write(json.dumps(d, separators=(',', ':'))); p = V + 'lang/en_us.json'; d = json.load(open(p)); d.update(names); open(p, 'w').write(json.dumps(d, indent=2, ensure_ascii=True) + '\n')
print('\n'.join(['  # The looks that used to replace Minecraft blocks: TopiaTexture/.github/tools/own_blocks.py'] + yml), end='')
