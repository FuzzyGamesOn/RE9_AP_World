# Contributing To, Or Cloning, This APWorld

This document serves three purposes:

1. [A brief overview of the structure of any APWorld](#a-brief-overview-of-an-apworld)
2. [Explaining the structure of this APWorld](#the-structure-of-this-apworld)
3. [Providing information about how to contribute to this APWorld](#contributing-to-this-apworld)

## A Brief Overview of an APWorld

Here's a brief rundown of important terms:

- Item - an item that you can receive and use in a game
- Location - a place where an item can be found
- Region - a grouping of locations, such as a room or dungeon
- Rules - the logic that determines whether or not you can access a location, or that location's region
- Options - settings that the player can choose from in their player YAML
- Slot Data - information that the World stores about the current player and their settings, to be relayed to an AP client
- World - the entity that ties together all of the above, and that defines how the game interacts with Archipelago

The collections above are created during APWorld generation in the following order:

1. Options
2. Regions
3. Locations
4. Items
5. Rules
6. Slot Data

If you need more information about APWorlds or Archipelago in general, join their Discord server for more information.

## The Structure of this APWorld

This APWorld is structured into the following files:

- \_\_init\_\_.py - Module init file that loads the world from the World file; ignore this
- Constants.py - Top-level information for the world; start here when cloning your own copy of this
- Data.py - Loads all of the JSON data from the `data` folder as needed
- Exceptions.py - Has custom errors for player YAML misconfiguration, and a number of validation errors that help with testing/cloning
- Items.py - Houses all of the item-related methods and is responsible for creating the item pool
- Locations.py - Houses all of the location-related methods and is responsible for creating the world's Locations
- Options.py - Houses all of the option-related methods and is responsible for creating the world's YAML options
- Regions.py - Houses all of the region-related methods and is responsible for creating the world's regions, and their connections between each other
- Rules.py - Houses all of the logic-related methods and is responsible for assigning logic to the world's locations and regions
- Utils.py - A place for generic utility functions that various other areas can use
- World.py - The World object definition, and the place where AP multiworld generation steps are handled

Additionally, there is a `data` folder of JSON data that describes every item, location, region, and region connection in the game, using a template schema. There is currently no documentation for that schema, but the functionality can be largely inferred by looking at the item / location / region / region connection data.

### Constants.py

This file better abstracts away the basics of getting a cloned apworld up and running. In theory, by just compiling the necessary JSON data and updating this file, you should be 90% of the way to a functional APWorld.

Each of the constants defined in this file are commented to explain the purpose of that setting.

There are also "debug" flags that can be set in this file, which allow contributors or world creators to automatically track down issues with the JSON data.

### Data.py

This file holds all of the JSON processing functions. These functions are used in every organized entity file (Items, Locations, etc.) to provide that JSON data to them.

In most cases, you should almost never need to modify this file, unless you are loading a new type of JSON collection.

This file also automatically assigns AP ids to Items and Locations, but both of those support an optional `id` key that you can use in the JSON if you'd prefer specific ids.

### Exceptions.py

This file holds all the custom errors for the world, which will get thrown at generation for various reasons. If you have a user-facing error that you'd like to use for YAML misconfigurations, it gets defined here.

### Items.py

This file contains all the item-related functions, and houses the item pool creation, early/local items, and filler creation for the APWorld. If it's code related to items, it belongs here.

### Locations.py

This file contains all the location-related functions, and houses the creation of locations and the victory location. If it's code related to locations, it belongs here.

### Regions.py

This file contains all the region-related functions, and houses the creation of regions and the creation of their connections between each other. If it's code related to regions, it belongs here.

### Rules.py

This file contains all of the logic-related functions, and houses the assigning of access rules to locations and regions' entrances. This file is also responsible for the "win condition" of the game. If it's code related to game logic, it belongs here.

### Utils.py

Just a utility function file. A good place for functions that do stuff like reading JSON data, any generic math operations, generic string formatting, etc.

### World.py

The centralized object that makes it all work. This class file defines the APWorld object, and uses the generation step functions to delegate the creation of all the collections to their respective files. Slot data is also handled here, as it is closely related to and used by the APWorld.

## Contributing to this APWorld

The contribution process is as simple as opening a PR (pull request) to this repo, but there are a couple things to note:

1. If you're unsure about whether a feature is a good inclusion, ask via the game thread in the AP After Dark Discord server or via an Issue created here.
2. AI contributions, or contributions with AI-written descriptions, will not be accepted. I want your help, not Claude's.

That's it! Thanks for making this project better through your contributions.

