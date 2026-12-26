from typing import Any

from BaseClasses import Region
from worlds.AutoWorld import World

from .Constants import CONSTANTS, DEBUG, DEFAULTS
from .Data import Data


Data.load_all_regions()
Data.load_all_region_connections()


def create_and_connect_regions(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    create_regions(world, character, scenario)
    connect_regions(world, character, scenario)

def create_regions(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    # create the region objects and add to the multiworld
    world.multiworld.regions += [
        Region(region['name'], world.player, world.multiworld) 
            for region in Data.get_regions_for_scenario(character, scenario)
    ]

def connect_regions(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    region_connections: list[dict[str, Any]] = Data.get_region_connections_for_scenario(character, scenario)

    for connection in region_connections:
        # skip connecting on a one-sided connection because this should not be reachable backwards (and should be reachable otherwise)
        if is_skipped_region_connection(connection):
            continue

        _check_that_both_regions_exist_for_connection(world, connection['from'], connection['to'])

        region_from = world.get_region(connection["from"])
        region_to = world.get_region(connection["to"])
        entrance_name = f"{region_from.name} to {region_to.name}"
        entrance = region_from.connect(region_to, entrance_name)

    _check_that_non_origin_regions_have_connections(world, region_connections)

def is_skipped_region_connection(connection: dict[str, Any]) -> bool:
    # skip connecting on a one-sided connection because this should not be reachable backwards (and should be reachable otherwise)
    if connection.get('limitation', None) in ["ONE_SIDED_DOOR"]:
        return True

    return False

def _check_that_both_regions_exist_for_connection(world: World, region_name_1: str, region_name_2: str):
    if not DEBUG:
        return

    from .Exceptions import WorldConnectionRegionNonexistentError

    for region_name in [region_name_1, region_name_2]:
        try:
            world.get_region(region_name)
        except KeyError:
            raise WorldConnectionRegionNonexistentError(world, region_name, f"{region_name_1} -> {region_name_2}")

def _check_that_non_origin_regions_have_connections(world: World, region_connections: list[dict[str, Any]]):
    if not DEBUG:
        return

    from .Exceptions import WorldConnectionRegionUnreachableError

    for region in world.get_regions():
        if region.name == world.origin_region_name:
            continue

        connections_to = len([rc for rc in region_connections if rc.get("to") == region.name])

        if not connections_to:
            raise WorldConnectionRegionUnreachableError(world, region.name, "to")

