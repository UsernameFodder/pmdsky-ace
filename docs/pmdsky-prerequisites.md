# Explorers of Sky Concepts

This document discusses technical concepts that are either unique to _Explorers of Sky_ (EoS).

Those with EoS hacking experience may be able to skip some or all of the sections.

## String encoding
In most contexts, the North American version of EoS represents strings using a single-byte character encoding.

For those interested, the encoding is a slightly modified subset of the [Windows-1252](https://en.wikipedia.org/wiki/Windows-1252) extended ASCII character encoding (½ and ¾ are replaced with ♂ and ♀, and only some of the characters are available).

## Team member table
Every Pokémon recruited to your team (as visible in the Chimecho Assembly) has its information stored in a global table, which we call the "team member table". It contains basic information such as the Pokémon's species, level, and stats, as well as more specialized information, such as the dungeon it was recruited from. Team members are stored in the order in which they were recruited.

## Window system
Much of the game's user interface relies on a generic system we call the "window" system. Most of the box-like "popups" on the screen that display information or allow for user input are some type of window. For example, most menus that you use to interact with the game (such as checking your storage with Kangaskhan in Treasure Town, selecting a move to use in a dungeon, and many others) consist of windows of various types. In cutscenes, when a character speaks, their dialogue text is displayed in a type of window we call a "dialogue box" (the character portraits that show alongside dialogue are also a different type of window).

The game stores information about all the windows that are currently open in a global table. Most code tracks windows by their index in this table, which we call the "window ID".

## Friend roster
EoS has networking features that can be configured from the top menu under "Nintendo WFC". One such feature is the ability to register up to 16 friends in a "friend roster" by entering friend codes (which is for the most part just an arbitrary 32-bit integer ID) and giving them names. Both the names and the friend codes themselves are stored together in a table alongside other Nintendo WFC data, in roster order.
