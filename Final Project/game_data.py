"""Plain game data: items, shop stock, and coin locations. No pygame code here."""

# Item id -> definition. The id is the stable key used in player.inventory.
# "limit" is the most of that item Noct can carry at once (stops wasted gold).
ITEMS = {
    "healing_herb": {
        "name": "Healing Herb",
        "price": 5,
        "limit": 1,
        "description": "Soothes sprains and aches. Someone by the pond might want one.",
    },
    "lantern_oil": {
        "name": "Lantern Oil",
        "price": 8,
        "limit": 1,
        "description": "Burns with a pale blue flame that never smokes.",
    },
    "moon_lantern": {
        "name": "Moon Lantern",
        "price": 30,
        "limit": 1,
        "description": "A lantern of moon-glass. Old stories say it wakes sleeping stones.",
    },
}

# What the merchant sells, in display order.
SHOP_ITEMS = ["healing_herb", "lantern_oil", "moon_lantern"]

# The Moon Guardian needs both of these to wake the moonstone (the ending).
GOAL_ITEMS = ["moon_lantern", "lantern_oil"]

# Mosslight coins scattered around the overworld (feet positions, in pixels).
# Every spot was checked against the collision mask so it can be reached.
COIN_VALUE = 3
COIN_POSITIONS = [
    (300, 160), (240, 200), (245, 335), (65, 330), (520, 385),
    (615, 425), (345, 485), (180, 598), (405, 615), (590, 610),
]

# Money math (keep this true if you change prices):
#   villager gift 10 + traveler reward 15 + coins 10*3 = 55 gold available.
#   herb 5 + oil 8 + lantern 30 = 43 gold needed, so there is some slack.
STARTING_GOLD = 0
VILLAGER_GIFT = 10
TRAVELER_REWARD = 15
