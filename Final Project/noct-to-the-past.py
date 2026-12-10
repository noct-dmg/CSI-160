import pygame, sys
from pathlib import Path
from pygame.math import Vector2
from noct_visual import NoctVisual
from scenery_depth import prepare_scenery, draw_in_front
from scene_manager import SceneManager
from game_ui import GameUI
from coins import CoinArt
from game_data import STARTING_GOLD

# init pygame
pygame.init()

# init screen
screen_size = (700,700)
screen = pygame.display.set_mode(screen_size)
pygame.display.set_caption("Legend of Arhke: Noct to the past")

# Load Assets for lookseesees
assets_folder = Path(__file__).resolve().parent / 'assets' / 'mosslight' # pulls folder

background = pygame.image.load(str(assets_folder / 'background.png')).convert()
foreground = pygame.image.load(str(assets_folder / 'foreground.png')).convert_alpha()
lantern_light = pygame.image.load(str(assets_folder / 'lantern_light.png')).convert_alpha()

# set frame and speed settings.
FPS = 120
clock = pygame.time.Clock()

# Ground footprints traced against the original 700 x 700 artwork.
# Roofs and leafy canopies are deliberately not solid.
obstacles = [
    # Hut walls, front railing and its right-hand entrance gap.
    pygame.Rect(49, 195, 83, 55),
    pygame.Rect(44, 262, 84, 9),
    pygame.Rect(144, 254, 5, 20),
    # Shop walls end at the doorstep; the steps remain walkable.
    pygame.Rect(422, 209, 180, 80),
    pygame.Rect(430, 296, 29, 20),  # crate
    pygame.Rect(573, 293, 21, 24),  # barrels
    pygame.Rect(599, 289, 21, 25),
    pygame.Rect(304, 237, 55, 18),  # bench seat and legs
    pygame.Rect(383, 325, 10, 11),  # lantern bases, not their floating lights
    pygame.Rect(484, 567, 11, 12),
    pygame.Rect(585, 343, 44, 19),  # fence
    # Tree trunks (including trunks beneath the foreground foliage).
    pygame.Rect(49, 49, 16, 27), pygame.Rect(120, 30, 15, 31),
    pygame.Rect(187, 55, 15, 25), pygame.Rect(251, 46, 18, 34),
    pygame.Rect(322, 65, 17, 28), pygame.Rect(389, 36, 15, 31),
    pygame.Rect(452, 40, 14, 27), pygame.Rect(606, 56, 15, 25),
    pygame.Rect(678, 75, 20, 19), pygame.Rect(670, 184, 18, 25),
    pygame.Rect(0, 398, 17, 25), pygame.Rect(675, 508, 20, 28),
    pygame.Rect(0, 571, 20, 44), pygame.Rect(40, 647, 18, 51),
    pygame.Rect(132, 668, 17, 32), pygame.Rect(215, 681, 17, 19),
    pygame.Rect(323, 681, 17, 19), pygame.Rect(622, 679, 17, 21),
    pygame.Rect(689, 637, 11, 49),
]

# Polygons follow irregular stone edges and the pond shoreline. Pygame's
# built-in mask keeps the shoreline smooth without a new physics system.
solid_polygons = [
    [(215, 125), (225, 115), (237, 120), (244, 136), (235, 142), (220, 136)],
    [(169, 403), (176, 395), (188, 397), (196, 407), (184, 414), (171, 411)],
    [(231, 431), (240, 427), (249, 439), (243, 449), (233, 443)],
    [(307, 393), (315, 383), (324, 400), (315, 405)],
    [(388, 417), (395, 410), (403, 427), (395, 431)],
    [(402, 433), (409, 426), (419, 440), (412, 445)],
    [(449, 600), (455, 593), (465, 613), (458, 617)],
    [(456, 622), (463, 616), (475, 630), (465, 635)],
    [(273, 611), (281, 604), (293, 609), (301, 620), (283, 625), (273, 620)],
    [(557, 575), (566, 568), (577, 574), (578, 581), (566, 586)],
    [(628, 381), (638, 371), (649, 377), (655, 391), (642, 397), (630, 391)],
    # Moon stone and its stone plinth.
    [(570, 452), (582, 438), (605, 436), (618, 449), (620, 492),
     (637, 502), (629, 512), (565, 513), (551, 506), (560, 496), (570, 495)],
    [(38, 522), (48, 514), (60, 518), (67, 529), (53, 535), (39, 532)],
    [(238, 498), (249, 490), (260, 499), (258, 507), (241, 512)],
    # Water, inside the grassy bank. The dock is cut out below.
    [(49, 456), (61, 432), (86, 414), (115, 408), (144, 414),
     (169, 430), (195, 440), (216, 455), (234, 477), (231, 501),
     (212, 525), (183, 547), (149, 556), (122, 548), (98, 530),
     (76, 520), (56, 502), (48, 481)],
]
collision_surface = pygame.Surface(screen_size, pygame.SRCALPHA)
for wall in obstacles:
    pygame.draw.rect(collision_surface, 'red', wall)
for points in solid_polygons:
    pygame.draw.polygon(collision_surface, 'red', points)
# The existing wooden dock is walkable from its eastern end.
pygame.draw.rect(collision_surface, (0, 0, 0, 0), (200, 449, 60, 29))
collision_mask = pygame.mask.from_surface(collision_surface)
# Derive the F3 outline from the same mask used for collision, including dock.
collision_outline = pygame.Surface(screen_size, pygame.SRCALPHA)
for component in collision_mask.connected_components():
    outline = component.outline()
    if len(outline) > 1:
        pygame.draw.lines(collision_outline, 'red', True, outline, 1)

# Visual occlusion uses the original art, independently of solid footprints.
scenery, occluders = prepare_scenery(background, foreground, obstacles, solid_polygons)

# Class for player variables
class Player(pygame.sprite.Sprite):
    def __init__(self, *groups: pygame.sprite.AbstractGroup) -> None:
        super().__init__(*groups)
        self.speed = 180
        self.health = 100
        # Money, bag and quest progress live on the player, so they survive
        # walking in and out of the shop. Only a new Player resets them.
        self.gold = STARTING_GOLD
        self.inventory = {}       # item id -> quantity
        self.flags = set()        # quest progress, e.g. "met_guardian"
        self.coins_found = 0

        self.image = pygame.Surface((32, 32))
        self.image.fill("cyan")

        # The animator anchors to midbottom; keep the original spawn anchor.
        self.rect = pygame.Rect(109, 124, 14, 8)
        self.feet_mask = pygame.mask.Mask(self.rect.size, fill=True)
        self.pos = Vector2(self.rect.topleft)
        self.visual = NoctVisual(Path(__file__).resolve().parent / "assets" / "noct" / "noct.png")
        self.collision_mask = collision_mask
        self.npcs = []

    #movement for WASD and arrows
    def movement_handler(self, dt):
        self.direction = pygame.Vector2(0, 0)

        keys = pygame.key.get_pressed()
        if keys[pygame.K_w] or keys[pygame.K_UP]: # move up with W and arrow
            self.direction.y -= 1
        if keys[pygame.K_s] or keys[pygame.K_DOWN]: # move down with S and arrow
            self.direction.y += 1
        if keys[pygame.K_d] or keys[pygame.K_RIGHT]: # move right with D and arrow
            self.direction.x += 1
        if keys[pygame.K_a] or keys[pygame.K_LEFT]: # move left with A and arrow
            self.direction.x -= 1

        if self.direction.length_squared() > 0:
            self.direction.normalize_ip()

        # Resolve each axis independently so Noct can slide along walls.
        # Cap unusually long frames to prevent skipping thin obstacles.
        movement = self.direction * self.speed * min(dt, 0.05)
        self.move_axis(movement.x, "x")
        self.move_axis(movement.y, "y")

    def move_axis(self, amount, axis):
        # At most one pixel per step prevents crossing thin fences, even after
        # a slow frame. Separate axes preserve diagonal movement/wall sliding.
        remaining = abs(amount)
        sign = 1 if amount > 0 else -1
        while remaining > 1e-8:
            step = min(remaining, 1.0) * sign
            candidate = self.rect.copy()
            value = getattr(self.pos, axis) + step
            setattr(candidate, axis, round(value))
            if (not screen.get_rect().contains(candidate) or
                    self.collision_mask.overlap(self.feet_mask, candidate.topleft) or
                    any(candidate.colliderect(npc.rect) for npc in self.npcs)):
                setattr(self.pos, axis, float(getattr(self.rect, axis)))
                break
            setattr(self.pos, axis, value)
            self.rect = candidate
            remaining -= abs(step)

    # For handling sprite updates from other functions.
    def update(self, dt):
        before = self.pos.copy()
        self.movement_handler(dt)
        self.visual.update(dt, self.pos - before, self.direction)

def handle_interaction(npc, ui, player):
    """Called once per E press, with the nearest NPC in interaction range.
    story.py decides what each npc_id says; the merchant's talk ends in the shop."""
    ui.open_dialogue(npc, player)


coin_art = None  # built in main(), after the display exists


def draw_overworld(target, player, npcs, coins):
    target.blit(scenery, (0, 0))
    # Coins lie on the ground, so they go under every character.
    for coin in coins:
        if not coin.collected:
            coin_art.draw(target, coin)
    for actor in sorted([player, *npcs], key=lambda actor: actor.rect.bottom):
        actor.visual.draw(target, actor.rect)
        draw_in_front(target, actor, scenery, occluders)
    target.blit(lantern_light, (0, 0))


def new_game():
    """A fresh player and world. Used at start-up and for 'play again'."""
    noct = Player()
    world = SceneManager(noct, collision_mask)
    return noct, world


# main game function
def main():
    global coin_art
    # Init variables
    coin_art = CoinArt()
    noct, world = new_game()
    ui = GameUI()  # starts on the title screen
    prompt_font = pygame.font.Font(None, 22)
    popup_font = pygame.font.Font(None, 26)
    # Cache prompt surfaces: don't recreate fonts or render text every frame.
    prompts = {npc.npc_id: prompt_font.render("E  " + npc.name, True, (238, 225, 182))
               for npc in world.overworld_npcs + world.shop.npcs}
    running = True
    dt = 0.0
    debug_collisions = False

    # game running in while statement
    while running:
        interact_pressed = False
        # True when a screen is open, or one was closed during this frame.
        blocked_this_frame = ui.mode != "play"

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                continue

            if event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                debug_collisions = not debug_collisions
                continue

            # Any open screen gets the key instead of the world.
            if ui.mode != "play":
                blocked_this_frame = True
                action = ui.handle_event(event, noct)
                if action == "quit":
                    running = False
                elif action == "restart":
                    noct, world = new_game()
                    ui.reset()
                continue

            # A screen just closed: drop the rest of this frame's keys so the
            # closing key can't also reopen it.
            if blocked_this_frame:
                continue

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_e:
                    interact_pressed = True
                elif event.key in (pygame.K_i, pygame.K_TAB):
                    ui.open_inventory()
                    blocked_this_frame = True

        if not running:
            break

        # Updating stuff. Noct only moves while no screen is open.
        ui.update(dt)
        world.update(dt, allow_input=(ui.mode == "play" and not blocked_this_frame
                                      and not interact_pressed))
        target_npc = None
        if ui.mode == "play" and not blocked_this_frame:
            target_npc = world.get_interactable_npc()
            if interact_pressed and target_npc is not None:
                handle_interaction(target_npc, ui, noct)
                target_npc = None

        # fill screen with images and Environment
        if world.scene == "shop":
            world.shop.draw(screen, noct)
        else:
            draw_overworld(screen, noct, world.npcs, world.coins)
        for gold, x, y, time_left in world.gold_popups:
            popup = popup_font.render("+" + str(gold) + " gold", True, (240, 200, 90))
            popup.set_alpha(min(255, int(time_left * 400)))
            screen.blit(popup, popup.get_rect(center=(x, y)))
        if target_npc is not None:
            prompt = prompts[target_npc.npc_id]
            label_rect = prompt.get_rect(midbottom=(target_npc.rect.centerx,
                                                    target_npc.rect.top - 36))
            pygame.draw.rect(screen, (26, 36, 32), label_rect.inflate(12, 8), border_radius=3)
            screen.blit(prompt, label_rect)
        # F3 shows the invisible collision rectangles and Noct's hitbox.
        if debug_collisions:
            screen.blit(world.shop.collision_outline if world.scene == "shop"
                        else collision_outline, (0, 0))
            world.draw_debug(screen)
        # Menus go above the world but below the doorway fade.
        ui.draw(screen, noct)
        world.draw_fade(screen)
        # Update display
        pygame.display.flip()
        # Tick at FPS for static speed
        dt = clock.tick(FPS) / 1000.0
    # quit game
    pygame.quit()
if __name__ == '__main__':
    main()
