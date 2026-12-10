"""The one place where a purchase changes the player's gold and inventory."""


def buy_one(player, item_id, items, shop_items):
    """Try to buy one item. Returns (success, message).

    Everything is checked BEFORE gold or inventory changes, so a failed
    purchase leaves the player exactly as it was.
    """
    if item_id not in shop_items or item_id not in items:
        return False, "That item is unavailable."

    item = items[item_id]
    price = item.get("price")
    name = item.get("name")
    if type(price) is not int or price < 0 or not isinstance(name, str):
        return False, "This item is not configured correctly."

    quantity = player.inventory.get(item_id, 0)
    limit = item.get("limit")
    if limit is not None and quantity >= limit:
        return False, "You can't carry another " + name + "."
    if player.gold < price:
        return False, "Not enough gold. You need " + str(price - player.gold) + " more."

    player.gold -= price
    player.inventory[item_id] = quantity + 1
    return True, "Bought " + name + "."
