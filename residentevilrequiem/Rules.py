from collections import Counter
import logging

from worlds.AutoWorld import World
from worlds.generic.Rules import add_rule

from .Constants import DEBUG, DEFAULTS
from .Data import Data
from .Locations import RE9Location
from .Regions import is_skipped_region_connection


def set_rules(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    set_completion_condition(world)
    set_entrance_rules(world, character, scenario)
    set_location_rules(world, character, scenario)

def set_completion_condition(world: World) -> None:
    world.multiworld.completion_condition[world.player] = lambda state: state.has("Victory", world.player)

def set_entrance_rules(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    for connection in Data.get_region_connections_for_scenario(character, scenario):
        # skip connecting on a one-sided connection because this should not be reachable backwards (and should be reachable otherwise)
        if is_skipped_region_connection(connection):
            continue

        entrance_name = " to ".join([connection["from"], connection["to"]])
        entrance = world.get_entrance(entrance_name)

        if condition := connection.get("condition", None):
            if condition_items := condition.get("items", None):
                if len(condition_items) == 0:
                    continue

                # if it's not a list of lists, make it one to simplify the lambda running the check below
                if not isinstance(condition_items[0], list):
                    condition_items = [condition_items]

                _check_for_requirements_that_cant_be_met(world, f"{connection['from']} -> {connection['to']}", condition_items)

                item_counts: list[Counter[str]] = [
                    Counter(item_list) for item_list in condition_items
                ]

                add_rule(entrance, lambda state, items=item_counts: any([state.has_all_counts(i, world.player) for i in items]))

def set_location_rules(world: World, character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
    for location_data in Data.get_locations_for_scenario(character, scenario):
        location_name = RE9Location.stack_names_not_victory(location_data['region'], location_data['name'])
        location = world.get_location(location_name)

        if condition := location_data.get("condition", None):
            if condition_items := condition.get("items", None):
                if len(condition_items) == 0:
                    continue

                # if it's not a list of lists, make it one to simplify the lambda running the check below
                if not isinstance(condition_items[0], list):
                    condition_items = [condition_items]

                _check_for_requirements_that_cant_be_met(world, location_name, condition_items)

                item_counts: list[Counter[str]] = [
                    Counter(item_list) for item_list in condition_items
                ]

                add_rule(location, lambda state, items=item_counts: any([state.has_all_counts(i, world.player) for i in items]))

def _check_for_requirements_that_cant_be_met(world: World, referenced_in_name: str, condition_items: list[list[str]]):
    if not DEBUG:
        return

    from .Exceptions import WorldItemConditionsError

    logger = logging.getLogger()

    for item_list in condition_items:
        for item_name in item_list:
            if not world.item_name_to_id.get(item_name):
                raise RE9ItemConditionsError(world, item_name, referenced_in_name)

