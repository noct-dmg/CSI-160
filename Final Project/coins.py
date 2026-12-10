"""Glowing mosslight coins that Noct picks up by walking over them."""
import math
import pygame


class Coin:
    def __init__(self, position, value):
        # Like NPCs, position is the ground point (feet midbottom).
        self.rect = pygame.Rect(0, 0, 18, 12)
        self.rect.midbottom = position
        self.value = value
        self.collected = False
        # Each coin starts at a different point in its bob so they don't move together.
        self.timer = (position[0] * 7 + position[1] * 3) % 100 / 100 * math.tau

    def update(self, dt):
        self.timer = (self.timer + dt * 3) % math.tau


class CoinArt:
    """Draws every coin from the same few surfaces, built once."""

    def __init__(self):
        self.glow = pygame.Surface((40, 40), pygame.SRCALPHA)
        for radius in range(20, 0, -2):
            alpha = int(70 * (1 - radius / 20) ** 2)
            pygame.draw.circle(self.glow, (190, 255, 170, alpha), (20, 20), radius)
        self.coin = pygame.Surface((12, 12), pygame.SRCALPHA)
        pygame.draw.circle(self.coin, (120, 92, 34), (6, 6), 6)
        pygame.draw.circle(self.coin, (236, 197, 88), (6, 6), 5)
        pygame.draw.circle(self.coin, (255, 236, 150), (5, 5), 2)
        self.shadow = pygame.Surface((12, 4), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow, (10, 20, 15, 80), self.shadow.get_rect())

    def draw(self, target, coin):
        x, ground = coin.rect.midbottom
        lift = 8 + math.sin(coin.timer) * 3
        target.blit(self.shadow, (x - 6, ground - 4))
        target.blit(self.glow, (x - 20, ground - lift - 26))
        target.blit(self.coin, (x - 6, ground - lift - 12))


def make_coins(positions, value):
    return [Coin(position, value) for position in positions]


def collect_coins(player, coins):
    """Give the player any coins their feet touch. Returns gold gained."""
    gained = 0
    for coin in coins:
        if not coin.collected and coin.rect.colliderect(player.rect):
            coin.collected = True
            player.gold += coin.value
            player.coins_found += 1
            gained += coin.value
    return gained
