from typing import ClassVar, Any, TextIO
from collections.abc import Mapping

from BaseClasses import Item
from Utils import visualize_regions
from worlds.AutoWorld import World

from .Constants import CONSTANTS, DEBUG
from . import Data, Items, Locations, Options, Regions, Rules

#####
# 
# This apworld is designed to be more easily customizable for other RE games. Here are the steps you'd want to follow to customize:
#
#   1. Change the class name in this file to match your game
#   2. Change the imported class name in __init__.py to match what you put for #1
#   3. Update the Constants.py file if you haven't already
#   4. Update fill_slot_data to contain information that you want to make available to the client through slot data.
#   5. Optional: Update interpret_slot_data if you have any options that need to be considered for generation when re-generating via UT.
#   6. Change class names throughout this apworld from "RE*Location", "RE*Item", etc. to match your game
#
#####

class ResidentEvilRequiem(World):
    """
    'Grace, I didn't hit any of her vitals.' - Leon Superchad Kennedy, after shooting Emily in the face
    """
    
    game                                = CONSTANTS["game_name"]
    item_name_groups                    = Items.ITEM_NAME_GROUPS
    item_name_to_id                     = Items.ITEM_NAME_TO_ID
    location_name_to_id                 = Locations.LOCATION_NAME_TO_ID
    options_dataclass                   = CONSTANTS["options_class"]
    origin_region_name                  = CONSTANTS["origin_region_name"]
 

    ###
    # Functions for each step of generation (that we do something during)
    ###

    def generate_early(self) -> None: 
        Options.set_options_from_ut(self) 

    def create_regions(self) -> None: # and create locations
        Regions.create_and_connect_regions(self, Options.get_character_name(self), Options.get_scenario_name(self))
        Locations.create_locations_and_victory(self, Options.get_character_name(self), Options.get_scenario_name(self))

        if DEBUG:
            output_region_filename: str = self.game.replace(" ", "").lower() + ".puml"
            visualize_regions(self.get_region(self.origin_region_name), output_region_filename)

    def create_items(self) -> None:
        Items.create_items(self, Options.get_character_name(self), Options.get_scenario_name(self))
           
    def set_rules(self) -> None:
        Rules.set_rules(self, Options.get_character_name(self), Options.get_scenario_name(self))

    def fill_slot_data(self) -> Mapping[str, Any]:
        return {
            "apworld_version": CONSTANTS["apworld_version"],
            "character": Options.get_character_name(self),
            "scenario": Options.get_scenario_name(self),
            "difficulty": Options.get_difficulty_name(self),
            "unlocked_typewriters": Options.get_unlocked_typewriters_comma_separated(self)
        }

    def write_spoiler_header(self, spoiler_handle: TextIO) -> None:
        spoiler_handle.write(f"RE9_AP_World version: {CONSTANTS["apworld_version"]}\n")


    ###
    # Functions for generation to call when it needs something
    ###

    def create_item(self, item_name: str) -> Item:
        return Items.create_item_from_name(self, item_name)

    def get_filler_item_name(self) -> str:
        return Items.get_filler_name(self)
    

    ###
    # Universal Tracker stuff
    ###

    # called by UT to pass slot data into the world dupe it's trying to generate, so you can make the options match for gen
    #     (if you return anything from this, UT will put it in self.multiworld.re_gen_passthrough[<game name>] for the single player that is running UT)
    def interpret_slot_data(self, slot_data: dict[str, Any]) -> bool | dict[str, Any]:
        if not slot_data:
            return False

        # below are the only options that affect logic during generation
        #    comparing and only sending what's different breaks with YAML random, so always just regen with the slot data
        return {
            "character": slot_data.get('character') or Options.get_character_name(self),
            "scenario": slot_data.get('scenario') or Options.get_scenario_name(self)
        }

