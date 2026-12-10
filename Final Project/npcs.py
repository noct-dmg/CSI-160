"""Stationary NPCs: art, feet collision, and a small interaction query."""
from pathlib import Path
import pygame


ASSETS = Path(__file__).resolve().parent / "assets" / "ninja"


class NPCVisual:
    # Same canvas/ground anchor as NoctVisual, so scenery_depth can draw NPCs.
    scale = 2

    def __init__(self, filename, animated=False, facing="down"):
        sheet = pygame.image.load(str(ASSETS / filename)).convert_alpha()
        self.frames = []
        # Old pack: four DIRECTIONS, not four animation frames.
        # Animated pack: four columns of directions, four rows of idle frames.
        for row in range(4 if animated else 1):
            size = 32 if animated else 16
            column = {"down": 0, "up": 1, "left": 2, "right": 3}[facing]
            sprite = sheet.subsurface((column * size, row * size, size, size))
            canvas = pygame.Surface((48, 48), pygame.SRCALPHA)
            # Animated cells have eight transparent pixels below the feet.
            ground_y = 24 if animated else 16
            canvas.blit(sprite, (24 - size // 2, 42 - ground_y))
            canvas = pygame.transform.scale(canvas, (96, 96))
            canvas.fill((210, 222, 200, 255), special_flags=pygame.BLEND_RGBA_MULT)
            self.frames.append(canvas)
        self.elapsed = 0.0
        self.shadow = pygame.Surface((24, 8), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (12, 21, 18, 64), self.shadow.get_rect())

    def update(self, dt):
        self.elapsed = (self.elapsed + dt) % 1.0

    def draw(self, target, rect):
        frame = self.frames[int(self.elapsed * len(self.frames))]
        target.blit(self.shadow, (rect.centerx-12, rect.bottom-5))
        target.blit(frame, (rect.centerx - 48, rect.bottom - 84))


class NPC:
    def __init__(self, npc_id, name, position, filename, *, animated=False,
                 interaction_radius=58, interaction_area=None, facing="down"):
        self.npc_id = npc_id
        self.name = name
        # Position always means the ground anchor (feet midbottom), in pixels.
        self.rect = pygame.Rect(0, 0, 14, 8)
        self.rect.midbottom = position
        self.interaction_radius = interaction_radius
        # Merchant can be reached across the counter, only from its front.
        self.interaction_area = interaction_area
        self.visual = NPCVisual(filename, animated, facing)

    @property
    def position(self):
        return self.rect.midbottom

    def update(self, dt):
        self.visual.update(dt)


def get_interactable_npc(player_rect, npcs):
    """Return the nearest eligible NPC, or None. No dialogue or shop logic.

    Call with the CURRENT scene's NPC list. Distance is measured at the feet.
    A stable id breaks ties, so the prompt doesn't flicker between NPCs.
    """
    point = pygame.Vector2(player_rect.midbottom)
    candidates = []
    for npc in npcs:
        distance = point.distance_squared_to(npc.position)
        in_area = (npc.interaction_area is None or
                   npc.interaction_area.collidepoint(player_rect.midbottom))
        if in_area and distance <= npc.interaction_radius ** 2:
            candidates.append((distance, npc.npc_id, npc))
    return min(candidates, key=lambda entry: entry[:2])[2] if candidates else None


def make_overworld_npcs():
    # Developer: rename these characters and use npc_id as your dialogue key.
    return [
        NPC("hut_villager", "Villager", (180, 285), "villager.png"),
        # Face the water: this standing side pose shows the torso and legs.
        NPC("pond_traveler", "Traveler", (278, 466), "traveler.png", facing="left"),
        NPC("moon_guardian", "Guardian", (543, 523), "guardian.png", animated=True),
    ]
