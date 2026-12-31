# Explorers of Sky bACE64 Setup Guide

This file documents the setup required for general purpose Explorers of Sky payload execution via arbitrary code execution (ACE) exploit.

**ACE is only possible on the North American (NA/US) version of EoS, which has the Luminous Spring 10-character softlock glitch.**

## Source Code
- Escape Sequence: cannot corrupt friend code data!
- Primary: mACE.asm
- Secondary: bACE64.asm
- Tertiary: Any other secondary!
## Tools
- bACE64_checker.py: Displays friend code data, and synthesizes bACE64.asm with another secondary payload.

## How It Works
- Recruit #1 triggers the 10-character overflow by evolving
- Recruit #2's level at first evolution overwrites data to seed the ACE exploit when Recruit #1 evolves
- Recruit #27's stats encode pointers to the team name
- The team name encodes instructions to jump to the friend code area
- The friend code names encode a program to decode recruit names as instructions to a free memory region, and then execute them
- Recruit names encode a credits warp to the second half of the post-Darkrai epilogue cutscene

### How to execute
1. Set up the team name, friend codes, email, and recruits exactly as specified in the following sections
2. Evolve Recruit #1 at Luminous Spring
3. Type in subsequent emails to continue writing code. End the final email with a ".", to begin execution

## Team Name
Team name: `p92åžýÿê` (0x70, 0x39, 0x32, 0xE5, 0x9E, 0xFD, 0xFF, 0xEA)

## Friend Codes
Enter these from the top menu under "Nintendo WFC" > "Register to Friend Roster" > "Enter Friend Code".

- Friend #1 (index 0):
    - Code: `3135-3267-1973` (TODO: Update hex)
    - Name: `1J4I6H¿CÁU` (TODO: Update hex)
- Friend #2 (index 1):
    - Code: `0563-9136-8467` (0x13, 0xFF, 0x2F, 0x21)
    - Name: `5Mÿ4¿CE7J?` (0x35, 0x4D, 0xFF, 0x34, 0xBF, 0x43, 0x45, 0x37, 0x4A, 0x3F)
- Friend #3 (index 2):
    - Code: `2877-9916-0557` (TODO: Update hex)
    - Name: `dBTDdBCÐPx` (TODO: Update hex)
- Friend #4 (index 3):
    - Code: `0773-4679-5648` (TODO: Update hex)
    - Name: `4F09ŠFR¡♀` (TODO: Update hex)
        - The null-terminator will be added automatically after the 9-character name
- Friend #5 (index 4):
    - Code: `2674-8649-4726` (TODO: Update hex)
    - Name: `6M5179QDHx` (TODO: Update hex)
- Friend #6 (index 5):
    - Code: `5454-9810-7720` (TODO: Update hex)
    - Name: `.86ÝtCPD5D` (TODO: Update hex)
- Friend #7 (index 6):
    - Code: `2963-8652-5240` (TODO: Update hex)
    - Name: `tC28xÐVFvB` (TODO: Update hex)
- Friend #8 (index 7):
    - Code: `0003-6909-8725` (TODO: Update hex)
    - Name: `pAtÚf0FA?.` (TODO: Update hex)
- Friend #9 (index 8):
    - Code: `5411-6587-9304` (TODO: Update hex)
    - Name: `pÝ+8+NWEDA` (TODO: Update hex)
- Friend #10 (index 9):
    - Code: `3736-9874-9032` (TODO: Update hex)
    - Name: `”p -æÛ5A4A` (TODO: Update hex)
- Friend #11 (index 10):
    - Code: `1117-0384-0856` (TODO: Update hex)
    - Name: `Tp4AÔU4AE2` (TODO: Update hex)
- Friend #12 (index 11):
    - Code: `4553-0041-8472` (TODO: Update hex)
    - Name: `B:ÝçFC,M.Ð` (TODO: Update hex)
- Friend #13 (index 12):
    - Code: `3693-6724-6734` (TODO: Update hex)
    - Name: `6 èU!K6NqB` (TODO: Update hex)
- Friend #14 (index 13):
    - Code: `2706-1767-4700` (TODO: Update hex)
    - Name: `éP.HÀF!IËU` (TODO: Update hex)
- Friend #15 (index 14):
    - Code: `2331-2678-1161` (TODO: Update hex)
    - Name: `:3ÜA7¡ÜAÔU` (TODO: Update hex)
- Friend #16 (index 15):
    - Code: `1463-9711-2014` (TODO: Update hex)
    - Name: `!JÐQ“CÃTUà` (TODO: Update hex)

## Email
Enter the "Initial Email from the top menu under "Nintendo WFC" > "Register to Friend Roster" > "Enter Friend Code".
This encodes the first revision of the secondary payload, and should be the same regardless of what the tertiary
payload contains.
### Initial Email:
```
         9Z6R4p d__oMg ___k93
         874_bZ OXKOnp bGUdzh
         qU__
```


### Keyboard Input
These will be entered at luminous spring after evolving. They may vary based on the specific tertiary payload being executed, and can be 
calculated automatically with ``bACE64_checker.py``, and an appropriate ``bACE64.asm`` input. However, a simple set of "test" inputs below
should play the Ludicolo big win sound effect, then eject the cartridge. If both occur, then the friend codes and initial email are correct.
Keyboard Input 0:
```
         _YOhqU jF_IMM lENE_b
         2_TyFU nEk9wW 1Nb_bD
         3Dgb6C QQA9gP 93874_
```
Keyboard Input 1:
```
         bWU_.
```
Note that for longer tertiary payloads, significantly more keyboard inputs will be required.

## Recruits

### Indexing/ordering
*Note that hackers often refer to recruits by their index within the game's team member table. The first 5 slots (index 0-4) are reserved for the hero, partner, and special episode player characters, so the first actual recruit is at index 5 ("TM5" = "Team Member 5").*

**Internal recruit order may not be the same as what shows in the Chimecho Assembly. Generally the internal order will follow the order in which members were recruited.**
A save file viewer may be necessary to check the true order of existing recruits, if you do not remember the recruit order!

Dismissing a recruit from the Chimecho Assembly causes all the recruits after it to be shifted back a slot in the table to fill the gap. For example, if you dismiss recruit #3, then recruits #4, #5, #6, ... will be shifted back to become recruit #3, #4, #5, ..., respectively. This makes it possible to correct mistakes in the setup by dismissing incorrectly configured recruits.

### Recruit setup
- Recruit #X (Any index!):
    - Name: Anything with 10 characters
    - Capable of evolution
        - It may matter how long the dialogue prompt is after selecting "Evolve", anything short enough should be okay, but we haven't tested this thoroughly
            - Tested with a normal level-up evolution (Shellos)
            - The shortest (and therefore safest) option is a branching evolution, where the prompt is "Into what do you wish to evolve?"
- Recruit #X+1 (The slot after the previous one!):
    - (The name doesn't matter)
    - ID >= 257, excluding multiples of 256
        - The easiest way is to use a female Pokémon of a species that isn't female-only. However, the "first" gender of most species starting with Kingdra (dex number 230) should also work
            - Background: Species have different IDs for different genders. For most normal Pokémon that can be male or female, male is the "first" gender with the "base" ID, and female is the "second" gender with an ID of (base+600). For Pokémon that can only be one gender (male-only, female-only, genderless), the "base" ID is assigned to that gender.
            - Base IDs generally follow Pokédex number order, but not exact value. Refer to [pmdsky-debug's `monster_id` enum](https://github.com/UsernameFodder/pmdsky-debug/blob/bc253325e1803e543df1049ff6c0f08d24cc901e/headers/types/common/enums.h#L116) for the exact list.
        - Multiples of 256 that won't work include:
            - 512: Leafeon (male)
            - 768: Ariados (female)
            - 1024: Torterra (female)
    - Must be recruited from a dungeon
    - Already evolved for the first time at either level 70 (if using recruit #27) or 87 (if using recruit 83)
        - See the darkrai-credits-warp setup for details on getting valid a fresh recruit to this level.
- Recruit #27 OR #83 (index 31 OR 87):
    - (The name doesn't matter)
    - Two stat options:
        - Option 1: 44 Atk, 12 SpA, 5 Def, 2 SpD
            - Requires cleanup to save the game!
        - Option 2: 48 Atk, 11 SpA, 5 Def, 2 SpD
            - Allows saving the game normally!
                - See the darkrai-credits-warp setup for details on getting a fresh recruit to these stats.
