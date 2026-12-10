"""Every screen drawn on top of the world: title, HUD, dialogue, shop, inventory, ending.

GameUI.mode is one of:
    "title"      start screen, Enter begins
    "play"       normal movement; only the HUD is drawn
    "dialogue"   a conversation box; E/Enter goes to the next page
    "shop"       the merchant's menu
    "inventory"  the bag screen (I or Tab)
    "ending"     the moonstone wakes and the credits appear

The main loop sends key presses here whenever mode != "play", so the world
never sees them. This module never imports the main script; the player and
NPCs are passed in as arguments.
"""
import math
import pygame
from game_data import ITEMS, SHOP_ITEMS, COIN_POSITIONS
from commerce import buy_one
from story import talk, objective

# Colors shared by every panel.
PANEL = (22, 30, 28)
PANEL_EDGE = (170, 150, 104)
TEXT = (238, 228, 200)
DIM = (150, 160, 145)
GOLD = (240, 200, 90)
GOOD = (150, 220, 140)
BAD = (235, 130, 110)
HIGHLIGHT = (60, 78, 62)

TYPE_SPEED = 55            # letters per second for the typewriter effect
MOONSTONE = (594, 468)     # center of the moonstone, used by the ending glow
ENDING_GLOW = 2.0          # seconds of glowing before the screen fades
ENDING_FADE = 2.0          # seconds of fading to the end card

CONFIRM_KEYS = (pygame.K_e, pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE)
UP_KEYS = (pygame.K_UP, pygame.K_w)
DOWN_KEYS = (pygame.K_DOWN, pygame.K_s)


def wrap_text(font, text, width):
    """Split text into lines that fit inside width pixels (Font.render can't wrap)."""
    lines = []
    line = ""
    for word in text.split():
        candidate = word if not line else line + " " + word
        if font.size(candidate)[0] <= width:
            line = candidate
        else:
            if line:
                lines.append(line)
            line = word
    if line:
        lines.append(line)
    return lines


def draw_panel(target, rect):
    pygame.draw.rect(target, PANEL, rect, border_radius=8)
    pygame.draw.rect(target, PANEL_EDGE, rect, 2, border_radius=8)


class GameUI:
    def __init__(self):
        # Fonts are created once, after pygame.init().
        self.font = pygame.font.Font(None, 26)
        self.small = pygame.font.Font(None, 21)
        self.big = pygame.font.Font(None, 62)
        self.medium = pygame.font.Font(None, 34)
        self.text_cache = {}
        self.overlay = pygame.Surface((700, 700), pygame.SRCALPHA)
        self.reset()

    def reset(self):
        """Back to the title screen with no menu open (used for 'play again')."""
        self.mode = "title"
        self.speaker_name = ""
        self.active_npc_id = None
        self.pages = []
        self.page_index = 0
        self.lines = []
        self.shown_letters = 0.0
        self.after_dialogue = None
        self.selected_index = 0
        self.message = ""
        self.message_color = TEXT
        self.clock = 0.0           # total time, for blinking/pulsing effects
        self.play_time = 0.0       # time spent playing, shown on the end card
        self.ending_time = 0.0

    # ---------- small helpers ----------
    def render(self, font, text, color):
        """Render text once and reuse the surface on later frames."""
        key = (id(font), text, color)
        if key not in self.text_cache:
            if len(self.text_cache) > 500:
                self.text_cache.clear()
            self.text_cache[key] = font.render(text, True, color)
        return self.text_cache[key]

    def page_letters(self):
        return sum(len(line) for line in self.lines)

    def show_page(self):
        self.lines = wrap_text(self.font, self.pages[self.page_index], 600)
        self.shown_letters = 0.0

    # ---------- opening and closing ----------
    def open_dialogue(self, npc, player):
        pages, after = talk(npc.npc_id, player)
        if not pages:
            return
        self.pages = list(pages)
        self.page_index = 0
        self.after_dialogue = after
        self.active_npc_id = npc.npc_id
        self.speaker_name = npc.name
        self.mode = "dialogue"
        self.show_page()

    def open_shop(self):
        self.mode = "shop"
        self.selected_index = 0
        self.message = "What'll it be?"
        self.message_color = TEXT

    def open_inventory(self):
        self.mode = "inventory"

    def close(self):
        """Return to normal play, or start the ending if that conversation earned it."""
        if self.mode == "dialogue" and self.after_dialogue == "ending":
            self.mode = "ending"
            self.ending_time = 0.0
        else:
            self.mode = "play"
        self.active_npc_id = None
        self.after_dialogue = None

    # ---------- input ----------
    def handle_event(self, event, player):
        """Use one event while a screen is open. Returns "quit", "restart" or None."""
        if event.type != pygame.KEYDOWN:
            return None
        key = event.key

        if self.mode == "title":
            if key == pygame.K_ESCAPE:
                return "quit"
            if key in CONFIRM_KEYS:
                self.mode = "play"

        elif self.mode == "dialogue":
            if key == pygame.K_ESCAPE:
                self.close()   # Escape never opens the shop, it just leaves.
            elif key in CONFIRM_KEYS:
                if self.shown_letters < self.page_letters():
                    self.shown_letters = self.page_letters()   # finish typing first
                elif self.page_index + 1 < len(self.pages):
                    self.page_index += 1
                    self.show_page()
                elif self.after_dialogue == "shop":
                    self.open_shop()
                else:
                    self.close()

        elif self.mode == "shop":
            if key == pygame.K_ESCAPE:
                self.close()
            elif not SHOP_ITEMS:
                pass
            elif key in UP_KEYS:
                self.selected_index = (self.selected_index - 1) % len(SHOP_ITEMS)
            elif key in DOWN_KEYS:
                self.selected_index = (self.selected_index + 1) % len(SHOP_ITEMS)
            elif key in CONFIRM_KEYS:
                item_id = SHOP_ITEMS[self.selected_index]
                success, self.message = buy_one(player, item_id, ITEMS, SHOP_ITEMS)
                self.message_color = GOOD if success else BAD

        elif self.mode == "inventory":
            if key in (pygame.K_ESCAPE, pygame.K_i, pygame.K_TAB):
                self.close()

        elif self.mode == "ending":
            if self.ending_time < ENDING_GLOW + ENDING_FADE:
                return None    # let the scene play out
            if key == pygame.K_ESCAPE:
                return "quit"
            if key in (pygame.K_r, pygame.K_RETURN, pygame.K_KP_ENTER):
                return "restart"
        return None

    def update(self, dt):
        self.clock += dt
        if self.mode == "dialogue":
            self.shown_letters = min(self.shown_letters + TYPE_SPEED * dt,
                                     self.page_letters())
        elif self.mode == "ending":
            self.ending_time += dt
        if self.mode in ("play", "dialogue", "shop", "inventory"):
            self.play_time += dt

    # ---------- drawing ----------
    def draw(self, target, player):
        if self.mode == "title":
            self.draw_title(target)
            return
        if self.mode == "ending":
            self.draw_ending(target, player)
            return
        self.draw_hud(target, player)
        if self.mode == "dialogue":
            self.draw_dialogue(target)
        elif self.mode == "shop":
            self.draw_shop(target, player)
        elif self.mode == "inventory":
            self.draw_inventory(target, player)

    def draw_hud(self, target, player):
        gold = self.render(self.font, "Gold: " + str(player.gold), GOLD)
        coins = self.render(self.small, "Coins found: " + str(player.coins_found)
                            + "/" + str(len(COIN_POSITIONS)), DIM)
        box = pygame.Rect(10, 10, max(gold.get_width(), coins.get_width()) + 24, 52)
        draw_panel(target, box)
        target.blit(gold, (box.x + 12, box.y + 8))
        target.blit(coins, (box.x + 12, box.y + 31))

        if self.mode == "play":
            goal = self.render(self.small, objective(player), TEXT)
            hint = self.render(self.small, "I: bag    F3: debug    Esc: quit", DIM)
            goal_box = pygame.Rect(0, 0, goal.get_width() + 24, 30)
            goal_box.topright = (690, 10)
            if goal_box.left < box.right + 10:     # long goal: move below the gold box
                goal_box.topleft = (10, box.bottom + 6)
            draw_panel(target, goal_box)
            target.blit(goal, (goal_box.x + 12, goal_box.y + 8))
            target.blit(hint, (12, 700 - hint.get_height() - 8))

    def draw_dialogue(self, target):
        box = pygame.Rect(30, 500, 640, 170)
        draw_panel(target, box)
        target.blit(self.render(self.font, self.speaker_name, GOLD), (box.x + 20, box.y + 14))
        letters_left = int(self.shown_letters)
        y = box.y + 46
        for line in self.lines:
            part = line[:max(letters_left, 0)]
            letters_left -= len(line)
            if part:
                target.blit(self.font.render(part, True, TEXT), (box.x + 20, y))
            y += self.font.get_linesize()

        finished = self.shown_letters >= self.page_letters()
        if not finished:
            hint = "E/Enter: skip"
        elif self.page_index + 1 < len(self.pages):
            hint = "E/Enter: next   Esc: close"
        elif self.after_dialogue == "shop":
            hint = "E/Enter: browse wares   Esc: leave"
        else:
            hint = "E/Enter: close"
        page = str(self.page_index + 1) + "/" + str(len(self.pages))
        target.blit(self.render(self.small, hint, DIM), (box.x + 20, box.bottom - 26))
        page_text = self.render(self.small, page, DIM)
        target.blit(page_text, (box.right - 20 - page_text.get_width(), box.bottom - 26))
        if finished and int(self.clock * 2) % 2 == 0:
            pygame.draw.polygon(target, GOLD, [(box.right - 30, box.bottom - 44),
                                               (box.right - 20, box.bottom - 44),
                                               (box.right - 25, box.bottom - 38)])

    def draw_shop(self, target, player):
        box = pygame.Rect(90, 110, 520, 440)
        draw_panel(target, box)
        target.blit(self.render(self.medium, "Bram's Curios", GOLD), (box.x + 24, box.y + 18))
        gold = self.render(self.font, "Gold: " + str(player.gold), GOLD)
        target.blit(gold, (box.right - 24 - gold.get_width(), box.y + 24))

        if not SHOP_ITEMS:
            target.blit(self.render(self.font, "Nothing for sale.", DIM), (box.x + 24, box.y + 80))
        row_y = box.y + 70
        for index, item_id in enumerate(SHOP_ITEMS):
            item = ITEMS[item_id]
            row = pygame.Rect(box.x + 16, row_y, box.width - 32, 40)
            if index == self.selected_index:
                pygame.draw.rect(target, HIGHLIGHT, row, border_radius=5)
                target.blit(self.render(self.font, ">", GOLD), (row.x + 8, row.y + 11))
            color = TEXT if player.gold >= item["price"] else DIM
            target.blit(self.render(self.font, item["name"], color), (row.x + 28, row.y + 11))
            owned = self.render(self.small, "owned " + str(player.inventory.get(item_id, 0)), DIM)
            target.blit(owned, (row.x + 270, row.y + 13))
            price = self.render(self.font, str(item["price"]) + " g", GOLD)
            target.blit(price, (row.right - 12 - price.get_width(), row.y + 11))
            row_y += 46

        if SHOP_ITEMS:
            # Description of the highlighted item.
            item = ITEMS[SHOP_ITEMS[self.selected_index]]
            y = box.y + 230
            pygame.draw.line(target, PANEL_EDGE, (box.x + 24, y - 12), (box.right - 24, y - 12))
            for line in wrap_text(self.font, item["description"], box.width - 48):
                target.blit(self.render(self.font, line, TEXT), (box.x + 24, y))
                y += self.font.get_linesize()

        target.blit(self.render(self.font, self.message, self.message_color),
                    (box.x + 24, box.bottom - 80))
        controls = "Up/Down: choose   Enter/E: buy   Esc: leave"
        target.blit(self.render(self.small, controls, DIM), (box.x + 24, box.bottom - 34))

    def draw_inventory(self, target, player):
        box = pygame.Rect(140, 140, 420, 380)
        draw_panel(target, box)
        target.blit(self.render(self.medium, "Noct's Bag", GOLD), (box.x + 24, box.y + 18))
        y = box.y + 70
        if not player.inventory:
            target.blit(self.render(self.font, "Empty... for now.", DIM), (box.x + 24, y))
        for item_id, quantity in player.inventory.items():
            item = ITEMS[item_id]
            target.blit(self.render(self.font, item["name"] + "  x" + str(quantity), TEXT),
                        (box.x + 24, y))
            y += self.font.get_linesize()
            for line in wrap_text(self.small, item["description"], box.width - 64):
                target.blit(self.render(self.small, line, DIM), (box.x + 40, y))
                y += self.small.get_linesize()
            y += 10
        target.blit(self.render(self.small, "Goal: " + objective(player), TEXT),
                    (box.x + 24, box.bottom - 58))
        target.blit(self.render(self.small, "I / Esc: close", DIM), (box.x + 24, box.bottom - 30))

    def draw_title(self, target):
        self.overlay.fill((8, 14, 14, 175))
        target.blit(self.overlay, (0, 0))
        title = self.render(self.big, "Legend of Arhke", GOLD)
        subtitle = self.render(self.medium, "Noct to the Past", TEXT)
        target.blit(title, title.get_rect(center=(350, 200)))
        target.blit(subtitle, subtitle.get_rect(center=(350, 252)))
        lines = [
            "Noct has woken in the village of Mosslight, far from home.",
            "Find a way to wake the moonstone and travel to the past.",
            "",
            "WASD / Arrows: move      E: talk",
            "I: bag      F3: collision debug      Esc: quit",
        ]
        y = 330
        for line in lines:
            if line:
                surface = self.render(self.font, line, TEXT if y < 380 else DIM)
                target.blit(surface, surface.get_rect(center=(350, y)))
            y += 30
        if int(self.clock * 1.5) % 2 == 0:
            start = self.render(self.medium, "Press Enter to begin", GOLD)
            target.blit(start, start.get_rect(center=(350, 540)))

    def draw_ending(self, target, player):
        t = self.ending_time
        # 1) The moonstone glows brighter and brighter.
        strength = min(t / ENDING_GLOW, 1.0)
        pulse = 0.85 + 0.15 * math.sin(self.clock * 6)
        # Smaller circles are drawn last, so the middle is brightest. Adding the
        # colors (BLEND_RGB_ADD) makes it look like light instead of paint.
        self.overlay.fill((0, 0, 0, 0))
        size = 40 + 260 * strength
        for radius in range(int(size), 0, -6):
            glow = strength * pulse * (1 - radius / size) ** 1.5
            color = (int(150 * glow), int(200 * glow), int(255 * glow), 255)
            pygame.draw.circle(self.overlay, color, MOONSTONE, radius)
        target.blit(self.overlay, (0, 0), special_flags=pygame.BLEND_RGB_ADD)

        # 2) Fade the whole screen to moonlight.
        if t > ENDING_GLOW:
            fade = min((t - ENDING_GLOW) / ENDING_FADE, 1.0)
            self.overlay.fill((214, 230, 245, int(255 * fade)))
            target.blit(self.overlay, (0, 0))
        if t < ENDING_GLOW + ENDING_FADE:
            return

        # 3) The end card.
        target.fill((16, 22, 34))
        minutes, seconds = divmod(int(self.play_time), 60)
        lines = [
            (self.big, "The moonstone wakes.", (200, 225, 255)),
            (self.font, "Light swallows the clearing, and Noct steps through", TEXT),
            (self.font, "into the past of Arhke.", TEXT),
            (self.font, "", TEXT),
            (self.medium, "THE END", GOLD),
            (self.font, "", TEXT),
            (self.small, "Coins found: " + str(player.coins_found) + "/"
             + str(len(COIN_POSITIONS)) + "     Gold left: " + str(player.gold)
             + "     Time: " + str(minutes) + ":" + str(seconds).zfill(2), DIM),
            (self.small, "Art: Mystic Woods, Mosslight and Ninja Adventure asset packs", DIM),
            (self.font, "", TEXT),
            (self.font, "Thanks for playing!", TEXT),
        ]
        y = 170
        for font, text, color in lines:
            if text:
                surface = self.render(font, text, color)
                target.blit(surface, surface.get_rect(center=(350, y)))
            y += font.get_linesize() + 8
        if int(self.clock * 1.5) % 2 == 0:
            hint = self.render(self.font, "Enter: play again      Esc: quit", GOLD)
            target.blit(hint, hint.get_rect(center=(350, 600)))
