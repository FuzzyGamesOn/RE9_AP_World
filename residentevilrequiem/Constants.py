from typing import Any, Final

from .Options import RE9Options


###
# Customize these for this specific game world
###

CONSTANTS: dict[str, Any] = {
    "game_name":                    "Resident Evil Requiem",
    
    # what characters, scenarios, and difficulties are available
    "characters":                   ["both"],
    "scenarios":                    ["a"],
    "difficulties":                 ["standard"],

    # what region the player starts in when playing; set to something generic for a game with multiple characters
    "origin_region_name":           "Menu",

    # name of filler item that is used by generation when a filler is needed
    "filler_item_name":             "Empty Bottle",

    # the version number that is:
    #  1. displayed in the spoiler log for the world
    #  2. used in version matching the apworld to the client, and warning in the client if they don't match
    "apworld_version":              "0.1.0",

    # set this to the name of the options dataclass you defined at the bottom of your Options.py file
    "options_class":                RE9Options
}

# Defaults to False. Set this to True while building/testing your apworld to:
#  - Generate a Region UML document (viewable with PlantUML) in your AP install folder, for troubleshooting broken region connections
#  - Run a variety of validation functions to check your JSON data for incorrectly-defined data
#
DEBUG: Final[bool] =                False

# Defaults to False. Set this to True while building/testing your apworld to:
#  - Start the player with every progression item, so you can ensure that the game is beatable with all items
#
DEBUG_PROGRESSION: Final[bool] =    False


#######################################


###
# Generated from the constants set above, you should not need to modify this
###

DEFAULTS: dict[str, str] = {
    "character":    CONSTANTS["characters"][0],
    "scenario":     CONSTANTS["scenarios"][0],
    "difficulty":   CONSTANTS["difficulties"][0]
}

