from dataclasses import dataclass
from typing import Any

from worlds.AutoWorld import World
from Options import (Choice, OptionList, Toggle, Visibility,
                     StartInventoryPool, PerGameCommonOptions)


# making this mixin so we can keep actual game options separate from AP core options that we want enabled
# not sure why this isn't a mixin in core atm, anyways
@dataclass
class StartInventoryFromPoolMixin:
    start_inventory_from_pool: StartInventoryPool


###
# Getters for specific option value strings/lists
###

def get_character_name(world: World) -> str:
    return world.options.character.current_key

def get_scenario_name(world: World) -> str:
    return world.options.scenario.current_key

def get_difficulty_name(world: World) -> str:
    return world.options.difficulty.current_key

def get_unlocked_typewriters_comma_separated(world: World) -> str:
    return ",".join(world.options.unlocked_typewriters.value)


# function to take UT's (Universal Tracker's) gen passthrough option data (from the slot's slot data) and set all the world options from that
def set_options_from_ut(world: World) -> None:
    # check for option values that UT passed via storing from slot data, and set our options to match if present
    for option_name, slot_data_value in getattr(world.multiworld, 're_gen_passthrough', {}).get(world.game, {}).items():
        # This is changing a non-value-typed slot data value into its value type representation, then setting that
        option_value: Any = getattr(world.options, option_name).options[slot_data_value]
        getattr(world.options, option_name).value = option_value


###
# BEGIN Game Options
###

class Character(Choice):
    """Both: Grace and Leon tag-team the whole game.
    """
    display_name = "Character to Play"
    option_both = 0
    default = 0
    visibility = Visibility.none # hide the option because there is no customization for this

class Scenario(Choice):
    """A: Just the main game, eh.
    """
    display_name = "Scenario to Play"
    option_a = 0
    default = 0
    visibility = Visibility.none # hide the option because there is no customization for this

class Difficulty(Choice):
    """Standard: The only difficulty until someone adds the other ones.
    """
    display_name = "Difficulty to Play On"
    option_standard = 0
    default = 0

class UnlockedTypewriters(OptionList):
    """Specify the exact name of typewriters from the warp buttons in-game, as a YAML array.
    e.g., you would write: ["Name of Typewriter", "Another Name of Typewriter", etc.]
    """
    display_name = "Unlocked Typewriters"

class BonusStart(Toggle):
    """Some players might want to start with a little help in the way of a few extra heal items and packs of ammo.
    This option IS affected by cross-scenario weapon randomization or starting weapon options, if either option is set.

    False: Normal, don't start with extra heal items and packs of ammo.
    True: Start with those helper items."""
    display_name = "Bonus Start"

###
# END Game Options
###


@dataclass
class RE9Options(StartInventoryFromPoolMixin, PerGameCommonOptions):
    character: Character
    scenario: Scenario
    difficulty: Difficulty
    unlocked_typewriters: UnlockedTypewriters
    bonus_start: BonusStart

