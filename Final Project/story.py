"""Who says what, and what happens because of it.

talk(npc_id, player) returns (pages, after):
    pages  list of strings, one dialogue box each.
    after  what happens when the conversation is finished:
           None, "shop" (open the merchant's menu) or "ending".

Quest progress is stored as strings in player.flags so it is easy to read.
"""
from game_data import ITEMS, GOAL_ITEMS, VILLAGER_GIFT, TRAVELER_REWARD


def has(player, item_id):
    return player.inventory.get(item_id, 0) > 0


def take(player, item_id):
    """Remove one item. Only call this after checking has()."""
    player.inventory[item_id] -= 1
    if player.inventory[item_id] == 0:
        del player.inventory[item_id]


def missing_goal_items(player):
    return [ITEMS[item_id]["name"] for item_id in GOAL_ITEMS if not has(player, item_id)]


def talk(npc_id, player):
    if npc_id == "hut_villager":
        return talk_villager(player)
    if npc_id == "pond_traveler":
        return talk_traveler(player)
    if npc_id == "moon_guardian":
        return talk_guardian(player)
    if npc_id == "shop_merchant":
        return talk_merchant(player)
    return [], None


def talk_villager(player):
    if "villager_gift" not in player.flags:
        player.flags.add("villager_gift")
        player.gold += VILLAGER_GIFT
        return [
            "Noct? Goodness, you look like you walked straight out of a dream.",
            "Lost, are you? The Moon Guardian by the old stone knows more than "
            "I do. Folk say that stone once carried people back to the past.",
            "Here, take these " + str(VILLAGER_GIFT) + " coins. Bram's shop is "
            "the big house to the east, with the sign out front.",
            "(You received " + str(VILLAGER_GIFT) + " gold.)",
            "And watch the grass! Mosslight coins glow after the rain. "
            "Finders keepers.",
        ], None
    if "ending" in player.flags:
        return ["The moonstone is humming... Safe travels, Noct."], None
    if "met_guardian" in player.flags:
        return ["A Moon Lantern? Bram keeps one behind the counter, but it isn't "
                "cheap. Gather every coin you can find."], None
    return ["The Guardian stands beside the big moonstone, south-east of here. "
            "Go and say hello."], None


def talk_traveler(player):
    if "traveler_helped" in player.flags:
        return ["My ankle feels much better. Thanks again, friend!"], None
    if has(player, "healing_herb"):
        take(player, "healing_herb")
        player.gold += TRAVELER_REWARD
        player.flags.add("traveler_helped")
        return [
            "Is that a Healing Herb? For me? You're a lifesaver!",
            "(You gave away the Healing Herb and received "
            + str(TRAVELER_REWARD) + " gold.)",
            "A tip for your kindness: the moonstone only wakes for a Moon "
            "Lantern burning Lantern Oil. Bram sells both.",
        ], None
    return [
        "Ow... I twisted my ankle chasing a fish off this dock.",
        "If you find a Healing Herb, I'd pay you " + str(TRAVELER_REWARD)
        + " gold for it. The merchant sells them cheap.",
    ], None


def talk_guardian(player):
    missing = missing_goal_items(player)
    if not missing:
        for item_id in GOAL_ITEMS:
            take(player, item_id)
        player.flags.add("ending")
        return [
            "The Moon Lantern... and oil to light it. You have done well, Noct.",
            "You lit the lantern and set it before the moonstone. "
            "Pale blue light pours across the clearing.",
            "Hold on to who you are. The past is not kind to those "
            "who forget why they went back.",
        ], "ending"

    first_visit = "met_guardian" not in player.flags
    player.flags.add("met_guardian")
    if first_visit:
        return [
            "Halt, traveler. This is the moonstone of Arhke. It has slept for "
            "a hundred years.",
            "You are not of this time, are you? I can see it in your eyes. "
            "You are looking for a way back.",
            "Bring me a Moon Lantern and Lantern Oil to light it. "
            "Then the stone will wake and carry you to the past.",
        ], None
    return ["The stone still sleeps. You still need: " + " and ".join(missing) + "."], None


def talk_merchant(player):
    if "visited_shop" not in player.flags:
        player.flags.add("visited_shop")
        return [
            "Welcome, welcome! Bram's Curios, finest shop in Mosslight. "
            "Well... the only shop in Mosslight.",
            "Take a look. No haggling, but no tax either!",
        ], "shop"
    return ["Back again? Let's see what catches your eye."], "shop"


def objective(player):
    """One short line for the HUD telling the player what to do next."""
    if "ending" in player.flags:
        return "The moonstone is waking..."
    missing = missing_goal_items(player)
    if "met_guardian" not in player.flags:
        if "villager_gift" not in player.flags:
            return "Talk to the villager by the hut (walk close, press E)."
        return "Find the Moon Guardian beside the moonstone."
    if not missing:
        return "Bring the Moon Lantern and Lantern Oil to the Guardian."
    return "Get " + " and ".join(missing) + " from Bram's shop."
