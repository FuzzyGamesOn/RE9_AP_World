from typing import Any
import logging

from BaseClasses import Location
from worlds.AutoWorld import World
import worlds.generic.Rules as GenericRules

from .Constants import CONSTANTS, DEBUG, DEFAULTS
from .Data import Data
from .Items import RE9Item


# Game-specific location class that defines the required game name
class RE9Location(Location):
    game: str = CONSTANTS["game_name"]

    @staticmethod
    def stack_names(*area_names):
        return " - ".join(area_names)
    
    @staticmethod
    def stack_names_not_victory(*area_names):
        if area_names[-1] == "Victory": return area_names[-1]

        return RE9Location.stack_names(*area_names)

    @staticmethod
    def is_item_forbidden(item, location_data, current_item_rule):
        return current_item_rule(item) and ('forbid_item' not in location_data or item.name not in location_data['forbid_item'])

Data.load_all_locations()

LOCATION_NAME_TO_ID: dict[str, int] = { 
    RE9Location.stack_names(loc['region'], loc['name']): loc['id'] 
        for loc in Data.location_table 
}

#
# currently not used:
#
# LOCATION_NAME_TO_LOCATION: dict[str, dict[str, Any]] = { 
#     RE9Location.stack_names(loc['region'], loc['name']): loc 
#         for loc in Data.location_table 
# }
#

def create_locations_and_victory(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    create_locations(world, character, scenario)
    set_victory_location(world)

def create_locations(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    for location_data in Data.get_locations_for_scenario(character, scenario):
        create_location(world, location_data) 

def create_location(world: World, location_data: dict[str, Any]) -> None:
    region_name = location_data.get("region")

    # if the location doesn't have a region, it can't be added to the world
    if not region_name:
        return

    _check_for_location_with_nonexistent_region(world, region_name, location_data['name'])

    # find the correct region to add the location to
    region = world.get_region(region_name)

    # create location object, and add it to the correct region
    location_name = RE9Location.stack_names_not_victory(region_name, location_data['name'])
    location = RE9Location(world.player, location_name, location_data["id"], region)    
    region.locations.append(location)

    # handle any forbidden item settings on the location
    if location_data.get('forbid_item'):
        GenericRules.forbid_items(location, set(location_data["forbid_item"]))

    # if location has an item that should be forced there, place that. for cases where the item to place differs from the original.
    if location_data.get('force_item', None):
        location.place_locked_item(world.create_item(location_data['force_item']))

    # if location is marked not rando'd, place its original item. 
    # if/elif here allows force_item + randomized=0, since a forced item is technically not randomized, but don't need to trigger both.
    elif location_data.get('randomized', 1) == 0:
        location.place_locked_item(world.create_item(location_data["original_item"]))
    
    # END if

def set_victory_location(world: World) -> None:
    victory_location = world.get_location("Victory")
    victory_location.place_locked_item(world.create_item("Victory"))

def _check_for_location_with_nonexistent_region(world: World, region_name: str, referenced_in_name: str):
    if not DEBUG:
        return

    from .Exceptions import WorldLocationRegionError

    logger = logging.getLogger()

    try:
        world.get_region(region_name)
    except KeyError:
        raise WorldLocationRegionError(world, region_name, referenced_in_name)

