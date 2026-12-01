"""
The original art is flattened. Repaint its silhouettes over Noct when his
feet are behind their ground line, at 180/255 opacity so he remains visible.
No artwork, animation, movement or collision data is changed here.
"""
import pygame


SCENERY_OPACITY = 180


def prepare_scenery(background, foreground, obstacles, solid_polygons):
    # Keep an untouched image of the scenery beneath/over the character.
    scenery = background.copy()
    scenery.blit(foreground, (0, 0))
    # Each entry is (ground-line y, list of silhouette polygons).
    shapes = [
        # Hut: roof and walls, but not the gaps in its front railing.
        (250, [[(38, 201), (48, 156), (126, 156), (145, 201),
                (133, 201), (133, 250), (48, 250), (48, 201)]]),
        # Shop: chimney, sloping roof, walls and hanging sign.
        (289, [[(400, 210), (434, 115), (523, 115), (523, 84),
                (554, 84), (554, 116), (563, 116), (626, 210),
                (603, 215), (603, 289), (422, 289), (422, 212)],
               [(602, 237), (656, 237), (656, 266), (607, 266),
                (607, 244), (602, 242)]]),
        # Lanterns: pole, bracket, hanging lamp. Empty space stays empty.
        (336, [[(383, 278), (402, 278), (402, 287), (398, 287),
                (398, 282), (389, 282), (389, 334), (383, 334)],
               [(391, 286), (408, 286), (408, 312), (391, 312)]]),
        (579, [[(484, 518), (503, 518), (503, 527), (499, 527),
                (499, 522), (490, 522), (490, 577), (484, 577)],
               [(492, 526), (510, 526), (510, 550), (492, 550)]]),
        # Bench back, seat and legs.
        (255, [[(304, 222), (359, 222), (359, 233), (304, 233)],
               [(302, 237), (360, 237), (360, 246), (302, 246)],
               [(307, 232), (313, 232), (313, 256), (307, 256)],
               [(348, 232), (354, 232), (354, 256), (348, 256)]]),
        # Crate and barrels.
        (316, [[(429, 295), (436, 290), (452, 291), (460, 297),
                (460, 316), (429, 316)]]),
        (317, [[(573, 289), (579, 285), (589, 285), (595, 290),
                (595, 316), (573, 316)]]),
        (314, [[(598, 285), (605, 282), (614, 283), (620, 288),
                (620, 313), (598, 313)]]),
    ]
    # Railings: preserve the visible gaps between posts and rails.
    for ground_y, rails in [
        (274, [(44, 257, 84, 5), (44, 255, 5, 19), (64, 258, 5, 16),
               (84, 258, 5, 16), (104, 258, 5, 16), (124, 254, 5, 20),
               (128, 258, 20, 4), (144, 254, 5, 20)]),
        (365, [(586, 343, 42, 4), (586, 351, 42, 4),
               (585, 340, 5, 25), (604, 340, 5, 25), (624, 340, 5, 25)])]:
        for x, y, w, h in rails:
            shapes.append((ground_y, [[(x, y), (x+w-1, y),
                                       (x+w-1, y+h-1), (x, y+h-1)]]))
    # The stone silhouettes already traced for collision also occlude Noct.
    # Exclude the final polygon: flat water must never draw over the player.
    for points in solid_polygons[:-1]:
        shapes.append((max(y for x, y in points), [points]))
    # Tree trunks from the collision map, plus the crowns above them.
    for trunk in obstacles[11:]:
        shapes.append((trunk.bottom, [[trunk.topleft, trunk.topright,
                                      trunk.bottomright, trunk.bottomleft]]))
    shapes.extend([
        (76, [[(0, 0), (105, 0), (104, 29), (89, 47), (66, 54),
               (31, 51), (15, 39), (0, 42)]]),
        (61, [[(74, 0), (163, 0), (179, 20), (161, 34), (119, 35), (92, 25)]]),
        (80, [[(153, 0), (218, 0), (239, 27), (230, 49), (203, 60),
               (171, 55), (150, 40), (142, 16)]]),
        (80, [[(221, 0), (287, 0), (303, 26), (290, 45), (256, 50), (229, 37)]]),
        (93, [[(285, 0), (350, 0), (379, 33), (368, 54), (343, 68),
               (316, 64), (288, 48), (274, 24)]]),
        (67, [[(363, 0), (428, 0), (431, 24), (413, 40), (385, 42), (364, 29)]]),
        (67, [[(420, 0), (480, 0), (493, 23), (480, 40), (451, 43), (426, 32)]]),
        (81, [[(542, 0), (636, 0), (658, 37), (644, 55), (613, 62),
               (578, 52), (552, 30)]]),
        (94, [[(631, 0), (699, 0), (699, 76), (671, 73), (649, 55), (637, 31)]]),
        (209, [[(641, 101), (679, 102), (699, 120), (699, 184),
                (677, 188), (643, 179), (626, 159), (621, 135)]]),
        # Crowns/bushes at the map edges whose trunks are off-screen.
        (222, [[(0, 141), (22, 147), (39, 163), (44, 185),
                (34, 205), (18, 217), (0, 220)]]),
        (337, [[(0, 230), (24, 237), (42, 259), (47, 290),
                (37, 319), (19, 335), (0, 337)]]),
        (400, [[(699, 307), (671, 309), (645, 322), (625, 341),
                (633, 360), (654, 378), (680, 383), (699, 375)]]),
        (454, [[(699, 385), (669, 390), (648, 402), (636, 421),
                (648, 438), (674, 450), (699, 451)]]),
        (86, [[(484, 0), (545, 0), (562, 22), (579, 49),
               (565, 68), (535, 84), (511, 75), (492, 46)]]),
        (423, [[(0, 343), (23, 349), (42, 367), (44, 387),
                (27, 400), (0, 401)]]),
        (536, [[(670, 440), (699, 443), (699, 511), (675, 511),
                (649, 500), (639, 478), (646, 455)]]),
        (615, [[(0, 500), (29, 501), (51, 520), (53, 546),
                (34, 568), (0, 575)]]),
    ])
    occluders = []
    for ground_y, polygons in shapes:
        xs = [x for points in polygons for x, y in points]
        ys = [y for points in polygons for x, y in points]
        bounds = pygame.Rect(min(xs), min(ys), max(xs)-min(xs)+1, max(ys)-min(ys)+1)
        silhouette = pygame.Surface(bounds.size, pygame.SRCALPHA)
        for points in polygons:
            pygame.draw.polygon(silhouette, 'white',
                                [(x-bounds.x, y-bounds.y) for x, y in points])
        occluders.append((ground_y, bounds, pygame.mask.from_surface(silhouette)))
    # The supplied foreground is the nearest tree layer, extending off-screen.
    occluders.append((background.get_height(), foreground.get_rect(),
                      pygame.mask.from_surface(foreground, 0)))
    return scenery, occluders


def draw_in_front(target, player, scenery, occluders):
    # Draw a small temporary copy with the existing animator to find actual
    # visible sprite pixels, not its large transparent animation canvas.
    size = 48 * player.visual.scale
    bounds = pygame.Rect(player.rect.centerx - size // 2,
                         player.rect.bottom - 42 * player.visual.scale, size, size)
    character = pygame.Surface(bounds.size, pygame.SRCALPHA)
    player.visual.draw(character, player.rect.move(-bounds.x, -bounds.y))
    character_mask = pygame.mask.from_surface(character)
    cover = pygame.mask.Mask(bounds.size)
    for ground_y, rect, mask in occluders:
        offset = (rect.x-bounds.x, rect.y-bounds.y)
        if (player.rect.bottom <= ground_y and bounds.colliderect(rect)
                and character_mask.overlap(mask, offset)):
            cover.draw(mask, offset)
    if not cover.count():
        return
    # Union silhouettes before blending: overlapping branches/props must not
    # repeatedly fade the character until he disappears. Only covered pixels
    # change; empty railing/lantern gaps and the rest of the scene stay intact.
    tint = cover.to_surface(setcolor=(255, 255, 255, SCENERY_OPACITY),
                            unsetcolor=(0, 0, 0, 0))
    patch = pygame.Surface(bounds.size, pygame.SRCALPHA)
    patch.blit(scenery, (-bounds.x, -bounds.y))
    patch.blit(tint, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    target.blit(patch, bounds)
