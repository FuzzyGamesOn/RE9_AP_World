from typing import Any, ClassVar

import logging

from .Constants import CONSTANTS, DEBUG, DEFAULTS
from .Utils import load_data_file

START_INDEXES: dict[str, int] = {
    "item":         1,
    "location":     1
}

class Offsets:
    character: int              = 100000
    scenario: int               = 20000
    difficulty: int             = 5000

    @staticmethod
    def get_character_offset(character: str = DEFAULTS["character"]) -> int:
        return Offsets.character * CONSTANTS["characters"].index(character)

    @staticmethod
    def get_scenario_offset(scenario: str = DEFAULTS["scenario"]) -> int:
        return Offsets.scenario * CONSTANTS["scenarios"].index(scenario)

    @staticmethod
    def get_difficulty_offset(difficulty: str = DEFAULTS["difficulty"]) -> int:
        return Offsets.difficulty * CONSTANTS["difficulties"].index(difficulty)

class Data:
    item_table:                 ClassVar[list[dict[str, Any]]] =      []
    location_table:             ClassVar[list[dict[str, Any]]] =      []
    region_table:               ClassVar[list[dict[str, Any]]] =      []
    region_connections_table:   ClassVar[list[dict[str, Any]]] =      []
    item_name_groups:           ClassVar[dict[str, list[str]]] =      {}

    ###
    # Getters for scenario subsets of loaded JSON data
    ###

    @staticmethod
    def get_locations_for_scenario(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> list[dict[str, Any]]:
        return [
            loc for loc in Data.location_table
                if loc['character'] == character and loc['scenario'] == scenario
        ]

    @staticmethod
    def get_regions_for_scenario(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> list[dict[str, Any]]:
        return [
            region for region in Data.region_table 
                if region['character'] == character and region['scenario'] == scenario
        ]

    @staticmethod
    def get_region_connections_for_scenario(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> list[dict[str, Any]]:
        return [
            conn for conn in Data.region_connections_table
                if conn['character'] == character and conn['scenario'] == scenario
        ]
  
    ###
    # Loading methods for each type of thing from all the character JSON files
    ###

    @staticmethod
    def load_all_items() -> None:
        for character in CONSTANTS["characters"]:
            for scenario in CONSTANTS["scenarios"]:                
                Data.load_items(character, scenario)
        Data._check_that_property_is_nonempty("item_table")

    @staticmethod
    def load_all_locations_and_regions() -> None:
        for character in CONSTANTS["characters"]:
            for scenario in CONSTANTS["scenarios"]:
                Data.load_locations_and_regions(character, scenario)
        Data._check_that_property_is_nonempty("location_table")
        Data._check_that_property_is_nonempty("region_table")

    @staticmethod
    def load_all_regions() -> None:
        for character in CONSTANTS["characters"]:
            for scenario in CONSTANTS["scenarios"]:
                Data.load_regions(character, scenario)
        Data._check_that_property_is_nonempty("region_table")

    @staticmethod
    def load_all_locations() -> None:
        for character in CONSTANTS["characters"]:
            for scenario in CONSTANTS["scenarios"]:
                Data.load_locations(character, scenario)
        Data._check_that_property_is_nonempty("location_table")

    @staticmethod
    def load_all_region_connections() -> None:
        for character in CONSTANTS["characters"]:
            for scenario in CONSTANTS["scenarios"]:
                Data.load_region_connections(character, scenario)
        Data._check_that_property_is_nonempty("region_connections_table")

    ###
    # Loading methods for individual character JSON files
    ###

    @staticmethod
    def load_items(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
        if Data.item_table:
            return

        item_start: int = START_INDEXES["item"] + Offsets.get_character_offset(character) + Offsets.get_scenario_offset(scenario)
        json_items: list[dict[str, Any]] = load_data_file(character, 'items.json')

        Data.item_table.extend([
            { 
                **item, 
                'id': item['id'] if item.get('id') else item_start + key
            } 
            for key, item in enumerate(json_items)         
        ])

        # For the items that have groups, add them to the item group names
        items_with_groups: list[dict[str, Any]] = [item for item in json_items if "groups" in item.keys()]

        for item in items_with_groups:
            for group_name in item["groups"]:
                Data.item_name_groups[group_name] = Data.item_name_groups.get(group_name, []) # create if not exists
                Data.item_name_groups[group_name].append(item["name"])

    @staticmethod
    def load_locations_and_regions(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
        Data.load_regions(character, scenario)
        Data.load_locations(character, scenario)
        Data.load_region_connections(character, scenario)

    @staticmethod
    def load_regions(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
        if Data.region_table:
            return

        json_regions: list[dict[str, Any]] = load_data_file(character, scenario, 'regions.json')
        
        Data.region_table.extend([
            {
                **reg,
                'name': reg['name'] + Data._get_scenario_suffix(character, scenario) if reg['name'] != 'Menu' else reg['name'], # add the scenario abbreviation so they're unique
                'character': character,
                'scenario': scenario
            }
            for reg in json_regions
        ])

    @staticmethod
    def load_locations(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
        if Data.location_table:
            return

        location_start: int = START_INDEXES["location"] + Offsets.get_character_offset(character) + Offsets.get_scenario_offset(scenario)        
        json_locations: list[dict[str, Any]] = load_data_file(character, scenario, 'locations.json')
        
        Data.location_table.extend([
            { 
                **loc, 
                'id': loc['id'] if loc.get('id') else location_start + key,
                'region': loc['region'] + Data._get_scenario_suffix(character, scenario), # add the scenario abbreviation so they're unique
                'character': character,
                'scenario': scenario,
                'difficulty': None
            }
            for key, loc in enumerate(json_locations)
        ])

    @staticmethod
    def load_region_connections(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> None:
        if Data.region_connections_table:
            return

        added_connections: list[str] = []
        json_region_connections: list[dict[str, Any]] = load_data_file(character, scenario, 'region_connections.json')

        for conn in json_region_connections:
            scenario_suffix: str = Data._get_scenario_suffix(character, scenario)
            connection_path: str = " to ".join([
                f"{conn['from'] + scenario_suffix}", 
                f"{conn['to'] + scenario_suffix}"
            ])

            if connection_path in added_connections:
                continue

            added_connections.append(connection_path)

            Data.region_connections_table.append(
                {
                    **conn,
                    'from': conn['from'] + Data._get_scenario_suffix(character, scenario) if conn['from'] != 'Menu' else conn['from'], # add the scenario abbreviation so they're unique
                    'to': conn['to'] + Data._get_scenario_suffix(character, scenario) if conn['to'] != 'Menu' else conn['to'], # add the scenario abbreviation so they're unique
                    'character': character,
                    'scenario': scenario
                }
            )

    @staticmethod
    def _get_scenario_suffix(character: str = DEFAULTS["character"], scenario: str = DEFAULTS["scenario"]) -> str:
        # if there's only one playable character and scenario, no scenario suffix is needed
        if len(CONSTANTS["characters"]) == 1 and len(CONSTANTS["scenarios"]) == 1:
            return ""

        return " ({}{})".format(character[0].upper(), scenario.upper()) # more readable than an f-string

    @staticmethod
    def _check_that_property_is_nonempty(property_name: str):
        if not DEBUG:
            return

        from .Exceptions import WorldMissingDataError

        if len(getattr(Data, property_name)) == 0:
            raise WorldMissingDataError(property_name.replace("_table", "").replace("_", " ").title())
