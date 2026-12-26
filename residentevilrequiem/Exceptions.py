from typing import Final

from Options import OptionError
from worlds.AutoWorld import World

###
# Errors used to indicate problems with a player YAML
###

class RE9OptionError(OptionError):
    def __init__(self, msg: str):
        msg = f"There was a problem with your RE9 YAML options. {msg}"

        super().__init__(msg)


###
# Errors used to indicate world-building problems for the world author, only when DEBUG is enabled
# 
# You shouldn't need to modify anything below this point.
###

LINE_DIVIDER: Final[str] = "\r\n\t"

class WorldMissingDataError(BaseException):
    def __init__(self, missing_data_type: str):
        msg = f"{LINE_DIVIDER}This world defines no '{missing_data_type}' JSON data."

        super().__init__(msg)

class WorldItemConditionsError(BaseException):
    def __init__(self, world: World, missing_item_name: str, referenced_in_name: str):
        msg = f"item '{missing_item_name}' is referenced as a logical condition in '{referenced_in_name}',{LINE_DIVIDER}but item does not exist in the Items list."

        super().__init__(
            _add_game_prefix_text(world, msg)
        )

class WorldLocationRegionError(BaseException):
    def __init__(self, world: World, missing_region_name: str, referenced_in_name: str):
        msg = f"region '{missing_region_name}' is assigned as the region for '{referenced_in_name}',{LINE_DIVIDER}but region does not exist in the Regions list."

        super().__init__(
            _add_game_prefix_text(world, msg)
        )

class WorldConnectionRegionNonexistentError(BaseException):
    def __init__(self, world: World, missing_region_name: str, referenced_in_name: str):
        msg = f"region '{missing_region_name}' is used in the '{referenced_in_name}' region connection,{LINE_DIVIDER}but region does not exist in the Regions list."

        super().__init__(
            _add_game_prefix_text(world, msg)
        )

class WorldConnectionRegionUnreachableError(BaseException):
    def __init__(self, world: World, missing_region_name: str, direction: str):
        msg = f"region '{missing_region_name}' does not have a connection going {direction} it,{LINE_DIVIDER}so it will prevent progressing to or past it."

        super().__init__(
            _add_game_prefix_text(world, msg)
        )


def _add_game_prefix_text(world: World, original_text: str) -> str:
    return f"{LINE_DIVIDER}In {world.game},{LINE_DIVIDER}{original_text}{LINE_DIVIDER}"

