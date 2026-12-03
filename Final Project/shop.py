"""Build the shop once from existing Ninja Adventure tiles (16 px, scaled 2x)."""
from pathlib import Path
import pygame
from npcs import NPC


ASSETS = Path(__file__).resolve().parent / "assets" / "ninja"
SHOP_SPAWN = (350, 548)  # feet midbottom, well inside the doorway
SHOP_EXIT = pygame.Rect(326, 580, 48, 28)


class Prop:
    def __init__(self, image, position, footprint):
        self.image = image
        self.image_rect = image.get_rect(topleft=position)
        self.rect = pygame.Rect(footprint)

    def draw(self, target):
        target.blit(self.image, self.image_rect)


class Shop:
    def __init__(self):
        sheets = {name: pygame.image.load(str(ASSETS / (name + ".png"))).convert_alpha()
                  for name in ("elements", "house")}

        def tile(sheet, x, y, w=1, h=1):
            image = sheets[sheet].subsurface((x*16, y*16, w*16, h*16)).copy()
            # Muted wood/cloth colors sit alongside the mosslight exterior.
            image.fill((183, 186, 166, 255), special_flags=pygame.BLEND_RGBA_MULT)
            return pygame.transform.scale_by(image, 2)

        # Keep an explicit opaque alpha channel. macOS display formats can
        # retain alpha bits even on convert() surfaces, breaking later glows.
        self.background = pygame.Surface((700, 700), pygame.SRCALPHA).convert_alpha()
        self.background.fill((20, 29, 28, 255))
        self.props = []
        self.obstacles = [
            pygame.Rect(0, 0, 700, 210),       # back wall
            pygame.Rect(0, 0, 94, 700),       # left wall
            pygame.Rect(606, 0, 94, 700),     # right wall
            pygame.Rect(0, 590, 326, 110),    # front wall, doorway gap
            pygame.Rect(374, 590, 326, 110),
            pygame.Rect(326, 608, 48, 92),    # outer end of the exit threshold
        ]
        # Wider, staggered boards from the pack's timber texture. Crop inside
        # its transparent edges so the floor has no gaps between boards.
        plank = sheets["house"].subsurface((504, 259, 24, 10)).copy()
        wood_colors = {
            (243, 140, 76): (143, 115, 80),
            (163, 117, 78): (127, 102, 73),
            (150, 83, 64): (114, 91, 65),
            (20, 27, 27): (111, 89, 65),
        }
        for y in range(10):
            for x in range(24):
                color = plank.get_at((x, y))
                plank.set_at((x, y), (*wood_colors[tuple(color)[:3]], color.a))
        plank = pygame.transform.scale_by(plank, 2)
        self.background.set_clip((94, 206, 512, 384))
        for row, y in enumerate(range(206, 590, 20)):
            for x in range(70 if row % 2 else 94, 606, 48):
                self.background.blit(plank, (x, y))
        self.background.set_clip(None)
        # Back wall uses timber paneling from the original house tileset.
        panel = tile("house", 22, 4, 3, 2)
        self.background.set_clip((94, 142, 512, 64))
        for x in range(94, 606, 96):
            self.background.blit(panel, (x, 142))
        self.background.set_clip(None)
        beam = tile("house", 18, 18)
        for x in range(94, 606, 32):
            self.background.blit(beam, (x, 110))
        # Side beams and front cutaway ledge, all taken from wooden assets.
        post = tile("house", 16, 19)
        for y in range(142, 590, 32):
            self.background.blit(post, (62, y))
            self.background.blit(post, (606, y))
        for x in list(range(94, 318, 32)) + list(range(382, 606, 32)):
            self.background.blit(beam, (x, 590))
        pygame.draw.rect(self.background, (53, 49, 39), (318, 590, 8, 32))
        pygame.draw.rect(self.background, (53, 49, 39), (374, 590, 8, 32))
        for y in (590, 606):
            self.background.blit(plank, (326, y), (0, 0, 32, 16))
            self.background.blit(plank, (358, y), (0, 0, 16, 16))

        # One woven rug, using the actual mat tiles rather than hanging banners.
        # Recolor its three existing yarn shades to muted terracotta/linen.
        mat = sheets["elements"].subsurface((208, 64, 48, 48)).copy()
        yarn_colors = {
            (241, 196, 113): (132, 84, 68),
            (215, 139, 74): (87, 60, 51),
            (255, 225, 141): (163, 116, 88),
        }
        for y in range(48):
            for x in range(48):
                color = mat.get_at((x, y))
                if color.a:
                    mat.set_at((x, y), (*yarn_colors[tuple(color)[:3]], color.a))
        # Preserve the fringe/corners; only repeat the quiet center weave.
        rug = pygame.Surface((128, 160), pygame.SRCALPHA)
        for row in range(5):
            for col in range(4):
                sx = 0 if col == 0 else (32 if col == 3 else 16)
                sy = 0 if row == 0 else (32 if row == 4 else 16)
                piece = pygame.transform.scale_by(mat.subsurface((sx, sy, 16, 16)), 2)
                rug.blit(piece, (col*32, row*32))
        pygame.draw.rect(rug, (177, 130, 96), (8, 12, 112, 136), 2)
        pygame.draw.rect(rug, (105, 67, 54), (12, 16, 104, 128), 2)
        self.background.blit(rug, (286, 382))

        # A shallow wall shadow anchors the room and keeps its edges quieter.
        wall_shade = pygame.Surface((512, 384), pygame.SRCALPHA)
        for inset in range(12):
            alpha = 32 - inset*2
            pygame.draw.line(wall_shade, (35, 28, 22, alpha), (inset, 0), (inset, 383))
            pygame.draw.line(wall_shade, (35, 28, 22, alpha), (511-inset, 0), (511-inset, 383))
            pygame.draw.line(wall_shade, (35, 28, 22, alpha), (0, inset), (511, inset))
        self.background.blit(wall_shade, (94, 206))

        def add(image, x, y, footprint):
            prop = Prop(image, (x, y), footprint)
            self.props.append(prop)
            self.obstacles.append(prop.rect)
            # Static contact shadows are baked into the floor once.
            shadow = pygame.Surface((prop.rect.width+12, 16), pygame.SRCALPHA)
            pygame.draw.ellipse(shadow, (17, 21, 18, 65), shadow.get_rect())
            self.background.blit(shadow, (prop.rect.x-6, prop.rect.bottom-9))
            return prop

        # Back wall book/merchandise shelves, with generous walking aisles.
        for x in (126, 206, 430, 510):
            add(tile("elements", 8, 7, 2, 2), x, 166, (x+3, 218, 58, 12))
        # Side cabinets and plants.
        for x in (126, 542):
            add(tile("elements", 3, 7, 1, 2), x, 314, (x+2, 366, 28, 12))
            add(tile("elements", 0, 7, 1, 2), x, 478, (x+5, 524, 22, 12))
        # Barrel clusters; each has its own ground footprint.
        for x, y in ((126, 250), (160, 264), (510, 250), (544, 264)):
            add(tile("house", 17, 15), x, y, (x+3, y+17, 26, 13))
        # Matching stands, grouped by goods: produce on the left, pottery right.
        for x in (174, 462):
            display = pygame.Surface((64, 64), pygame.SRCALPHA)
            display.blit(tile("elements", 11, 1, 2, 1), (0, 28))
            if x == 174:
                display.blit(tile("house", 20, 14), (2, 4))
                display.blit(tile("house", 21, 14), (30, 4))
            else:
                display.blit(tile("elements", 1, 0), (2, 4))
                display.blit(tile("elements", 4, 0), (30, 4))
            add(display, x, 392, (x+3, 434, 58, 17))
        # Counter: a connected surface with a ledger and jars on top.
        counter = pygame.Surface((192, 56), pygame.SRCALPHA)
        for x in range(0, 192, 32):
            column = 2 if x == 0 else (4 if x == 160 else 3)
            counter.blit(tile("elements", column, 10), (x, 22))
        counter.blit(tile("elements", 10, 0), (22, 2))
        counter.blit(tile("elements", 4, 0), (142, 2))
        counter.blit(tile("elements", 1, 0), (114, 8))
        add(counter, 254, 280, (258, 310, 184, 24))
        self.npcs = [NPC("shop_merchant", "Merchant", (350, 286), "merchant.png",
                         interaction_radius=92,
                         interaction_area=pygame.Rect(278, 334, 144, 48))]

        # Window and lantern artwork, already in the pack.
        self.background.blit(tile("house", 0, 3), (334, 158))
        for x in (102, 574):
            self.background.blit(tile("house", 29, 16), (x, 170))

        self.collision_mask = pygame.mask.Mask((700, 700))
        for rect in self.obstacles:
            self.collision_mask.draw(pygame.mask.Mask(rect.size, fill=True), rect.topleft)
        self.collision_outline = pygame.Surface((700, 700), pygame.SRCALPHA)
        for rect in self.obstacles:
            pygame.draw.rect(self.collision_outline, "red", rect, 1)

        # Cached, soft light pools and edge shade preserve the HD-2D feel.
        self.lighting = pygame.Surface((700, 700), pygame.SRCALPHA)
        for y in range(110, 622):
            edge_alpha = int(24 * abs(y-366) / 256)
            pygame.draw.line(self.lighting, (13, 24, 23, edge_alpha), (62, y), (638, y))
        for center in ((118, 190), (590, 190), (350, 280)):
            glow = pygame.Surface((240, 240), pygame.SRCALPHA)
            for radius in range(120, 0, -3):
                alpha = int(19 * (1-radius/120)**2)
                pygame.draw.circle(glow, (255, 208, 122, alpha), (120, 120), radius)
            self.lighting.blit(glow, (center[0]-120, center[1]-120))

    def draw(self, target, player):
        target.blit(self.background, (0, 0))
        # Feet/footprint bottoms determine which actor or furnishing is nearer.
        for item in sorted([*self.props, *self.npcs, player], key=lambda item: item.rect.bottom):
            if isinstance(item, Prop):
                item.draw(target)
            else:
                item.visual.draw(target, item.rect)
        target.blit(self.lighting, (0, 0))
