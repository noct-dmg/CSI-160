"""Two scenes, a short nonblocking doorway fade, and the overworld coins."""
import pygame
from npcs import make_overworld_npcs, get_interactable_npc
from shop import Shop, SHOP_SPAWN, SHOP_EXIT
from coins import make_coins, collect_coins
from game_data import COIN_POSITIONS, COIN_VALUE


# The original shop wall ends at y=289. Trigger on its WALKABLE doorstep.
SHOP_ENTRANCE = pygame.Rect(514, 289, 40, 14)
OVERWORLD_SPAWN = (534, 332)
FADE_SECONDS = 0.18  # each half; 0.36 seconds total


class SceneManager:
    def __init__(self, player, overworld_mask):
        self.player = player
        self.overworld_mask = overworld_mask
        self.overworld_npcs = make_overworld_npcs()
        self.shop = Shop()
        self.coins = make_coins(COIN_POSITIONS, COIN_VALUE)
        self.gold_popups = []  # [gold, x, y, seconds left] floating "+3" labels
        self.scene = "overworld"
        self.fade_phase = None
        self.fade_elapsed = 0.0
        self.fade_alpha = 0
        self.portal_armed = True
        self.fade_surface = pygame.Surface((700, 700), pygame.SRCALPHA).convert_alpha()
        self.fade_surface.fill((0, 0, 0, 255))
        self._set_collisions()

    @property
    def npcs(self):
        return self.shop.npcs if self.scene == "shop" else self.overworld_npcs

    @property
    def portal(self):
        return SHOP_EXIT if self.scene == "shop" else SHOP_ENTRANCE

    @property
    def transitioning(self):
        return self.fade_phase is not None

    def _set_collisions(self):
        self.player.collision_mask = (self.shop.collision_mask if self.scene == "shop"
                                      else self.overworld_mask)
        self.player.npcs = self.npcs

    def get_interactable_npc(self):
        """Developer entry point: an NPC with npc_id, or None during a fade."""
        if self.transitioning:
            return None
        return get_interactable_npc(self.player.rect, self.npcs)

    def update(self, dt, allow_input=True):
        for npc in self.npcs:
            npc.update(dt)
        for coin in self.coins:
            coin.update(dt)
        for popup in self.gold_popups:
            popup[2] -= dt * 30
            popup[3] -= dt
        self.gold_popups = [popup for popup in self.gold_popups if popup[3] > 0]
        if self.transitioning:
            # Keep the event loop alive, but freeze movement through the fade.
            self.player.visual.update(dt, (0, 0))
            self.fade_elapsed += dt
            progress = min(self.fade_elapsed / FADE_SECONDS, 1.0)
            if self.fade_phase == "out":
                self.fade_alpha = round(255 * progress)
                if progress >= 1:
                    self.scene = "shop" if self.scene == "overworld" else "overworld"
                    self.player.rect.midbottom = (SHOP_SPAWN if self.scene == "shop"
                                                  else OVERWORLD_SPAWN)
                    self.player.pos.update(self.player.rect.topleft)
                    self.player.visual.facing = "up" if self.scene == "shop" else "down"
                    self._set_collisions()
                    self.portal_armed = False
                    self.fade_phase = "in"
                    self.fade_elapsed = 0.0
            else:
                self.fade_alpha = round(255 * (1-progress))
                if progress >= 1:
                    self.fade_phase = None
            return

        # A dialogue/menu owns the keyboard: keep animations and fades running,
        # but don't move Noct or check doorways. This must stay below the fade.
        if not allow_input:
            self.player.visual.update(dt, (0, 0))
            return

        self.player.update(dt)
        if self.scene == "overworld":
            gained = collect_coins(self.player, self.coins)
            if gained:
                self.gold_popups.append([gained, self.player.rect.centerx,
                                         self.player.rect.top - 70, 0.8])
        # Use a larger arrival area to avoid bouncing between both scenes.
        # Holding a movement key may move away from the door, but cannot
        # trigger it again until the feet have left this area entirely.
        if not self.portal_armed:
            if not self.portal.inflate(24, 48).colliderect(self.player.rect):
                self.portal_armed = True
        elif self.portal.colliderect(self.player.rect):
            self.fade_phase = "out"
            self.fade_elapsed = 0.0

    def draw_fade(self, target):
        if self.fade_alpha:
            self.fade_surface.set_alpha(self.fade_alpha)
            target.blit(self.fade_surface, (0, 0))

    def draw_debug(self, target):
        pygame.draw.rect(target, "yellow", self.portal, 1)
        for npc in self.npcs:
            pygame.draw.rect(target, "magenta", npc.rect, 2)
            pygame.draw.circle(target, (117, 173, 170), npc.position,
                               npc.interaction_radius, 1)
            if npc.interaction_area:
                pygame.draw.rect(target, "yellow", npc.interaction_area, 1)
        pygame.draw.rect(target, "cyan", self.player.rect, 2)
