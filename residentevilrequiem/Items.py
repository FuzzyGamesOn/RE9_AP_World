from typing import Any

from BaseClasses import Item, ItemClassification
from worlds.AutoWorld import World

from .Constants import CONSTANTS, DEBUG, DEBUG_PROGRESSION, DEFAULTS
from .Data import Data

# Game-specific item class that defines the required game name
class RE9Item(Item):
    game: str = CONSTANTS["game_name"]


Data.load_all_items()

ITEM_NAME_TO_ID: dict[str, int] = { 
    item['name']: item['id'] 
        for item in Data.item_table
}

ITEM_NAME_TO_ITEM: dict[str, dict[str, Any]] = {
    item['name']: item
        for item in Data.item_table
}

ITEM_NAME_GROUPS: dict[str, set[str]] = { 
    key: set(values) 
        for key, values in Data.item_name_groups.items() 
}


def create_items(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    pool = get_starting_pool(world, character, scenario)

    # remove any already-placed items from the pool (forced items, etc.)
    for filled_location in world.multiworld.get_filled_locations(world.player):
        if filled_location.item.code and filled_location.item in pool: # not id... not address... "code"
            pool.remove(filled_location.item)

    precollect_bonus_start_items(world)
    
    pool = add_extra_items_to_pool(world, pool)
    pool = remove_excess_items_from_pool(world, pool)

    set_early_items(world)
    set_local_items(world, pool)
 
    # if DEBUG_PROGRESSION is set, start the player with every progresson item;
    #    this can help with detecting logic issues, as the player should be able to reach all locations once they have all prog items
    if DEBUG_PROGRESSION:
        progression_item_names = [i["name"] for k, i in ITEM_NAME_TO_ITEM.items() if i.get("progression", False)]

        for item_name in progression_item_names:
            world.multiworld.push_precollected(create_item_from_name(world, item_name))

    world.multiworld.itempool += pool


###
# Function to get initial item pool (this game only)
###

def get_starting_pool(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> list[Item]:
    # some of the locations might not have an original item, so might not create an item for the pool
    return [
        create_item_from_name(world, item["name"] if item else None) for item in [
            ITEM_NAME_TO_ITEM[location['original_item']] if location.get('original_item') else None
                for location in Data.get_locations_for_scenario(character, scenario)
        ] 
        if item
    ]


###
# Functions for options items and pool corrections (adding/removing to match counts)
###

# check the bonus start option and add some heal items and ammo packs as precollected / starting items
def precollect_bonus_start_items(world: World) -> None:
    if not world.options.bonus_start:
        return

    count_meds      = 3
    count_ammo      = 4
    count_grenades  = 3

    for x in range(count_meds):     world.multiworld.push_precollected(world.create_item('Med Injector'))
    for x in range(count_ammo):     world.multiworld.push_precollected(world.create_item('Handgun Ammo'))
    for x in range(count_grenades): world.multiworld.push_precollected(world.create_item('Hand Grenade'))

def add_extra_items_to_pool(world: World, item_pool: list[Item]) -> list[Item]:
    # if the number of unfilled locations exceeds the count of the pool, fill the remainder of the pool with filler
    missing_item_count = len(world.multiworld.get_unfilled_locations(world.player)) - len(item_pool)

    if missing_item_count > 0:
        for x in range(missing_item_count):
            item_pool.append(world.create_item(get_filler_name(world)))

    return item_pool

def remove_excess_items_from_pool(world: World, item_pool: list[Item]) -> list[Item]:
    # Check the item count against the location count, and remove items until they match
    extra_items = len(item_pool) - len(world.multiworld.get_unfilled_locations(world.player))

    for _ in range(extra_items):
        eligible_items = [i for i in item_pool if i.classification == ItemClassification.filler]

        if len(eligible_items) == 0:
            eligible_items = [i for i in item_pool if i.name in ["Hourglass", "Severed Hand", "Stabilizer", "Steroids"]]

        if len(eligible_items) == 0:
            eligible_items = [i for i in item_pool if i.name in ["Gunpowder", "Stabilizer", "Steroids"]]

        if len(eligible_items) == 0:
            eligible_items = [i for i in item_pool if i.name in ["Handgun Ammo", "Empty Bottle"]]

        if len(eligible_items) == 0: break # no items to remove to match, give up

        item_pool.remove(eligible_items[0])

    return item_pool


###
# Functions for setting early and local items
###

# Make any items that result in a really quick BK either early or local items, so the BK time is reduced
def set_early_items(world: World) -> None:
    # format for early_items:
    #   - early_items["item name"] = numeric amount
    #
    early_items = {}       

    for item_name, item_qty in early_items.items():
        if item_qty > 0:
            world.multiworld.early_items[world.player][item_name] = item_qty

def set_local_items(world: World, item_pool: list[Item]) -> None:
    # format for local_items:
    #   - local_items["item name"] = numeric amount
    #
    local_items = {}
    local_items["Fuse - Main Hall"] = len([i for i in item_pool if i.name == "Fuse - Main Hall"])

    for item_name, item_qty in local_items.items():
        if item_qty > 0:
            world.options.local_items.value.add(item_name)


###
# Helpful functions to perform individual actions
###

def create_item_from_name(world: World, item_name: str | None) -> Item | None:
    if not item_name:
        return None

    item = ITEM_NAME_TO_ITEM[item_name]

    if item.get('progression', False):
        classification = ItemClassification.progression
    elif item.get('type', None) not in ['Lore', 'Filler', 'Trap']:
        classification = ItemClassification.useful
    elif item.get('type', None) == 'Trap':
        classification = ItemClassification.trap
    else: # it's Lore/Filler
        classification = ItemClassification.filler

    return Item(item['name'], classification, item['id'], player=world.player)

def get_filler_name(world: World) -> str:
    return CONSTANTS["filler_item_name"]

# to be used with any "replace out X item" or "everything is X item" options
def replace_pool_item(world: World, item_pool: list[Item], from_item_name: str, to_item_name: str) -> list[Item]:
    items_to_remove = [item for item in item_pool if item.name == from_item_name]

    for item in items_to_remove:
        item_pool.remove(item)
        item_pool.append(create_item_from_name(world, to_item_name))

    return item_pool

