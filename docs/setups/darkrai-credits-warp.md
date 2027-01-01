# Darkrai Credits Warp Setup

This file documents the setup required for an Explorers of Sky post-Darkrai credits warp via arbitrary code execution (ACE) exploit.

**ACE is only possible on the North American (NA/US) version of EoS, which has the Luminous Spring 10-character softlock glitch.**

## How It Works
- Recruit #1 triggers the 10-character overflow by evolving
- Recruit #2's level at first evolution overwrites data to seed the ACE exploit when Recruit #1 evolves
- Recruit #27's stats encode pointers to the team name
- The team name encodes instructions to jump to the friend code area
- The friend code names encode a program to decode recruit names as instructions to a free memory region, and then execute them
- Recruit names encode a credits warp to the second half of the post-Darkrai epilogue cutscene

### How to execute
1. Set up the team name, friend codes, and recruits exactly as specified in the following sections
2. Evolve Recruit #1 at Luminous Spring

## Team Name
Team name: `p92åžýÿê` (0x70, 0x39, 0x32, 0xE5, 0x9E, 0xFD, 0xFF, 0xEA)

## Friend Codes
Enter these from the top menu under "Nintendo WFC" > "Register to Friend Roster" > "Enter Friend Code".

- Friend #1 (index 0):
    - Code: `3104-3199-1488` (0xC0, 0x46, 0x30, 0x47)
    - Name: `4J1!09ŠFTF` (0x34, 0x4A, 0x31, 0x21, 0x30, 0x39, 0x8A, 0x46, 0x54, 0x46)
- Friend #2 (index 1):
    - Code: `0563-9136-8467` (0x13, 0xFF, 0x2F, 0x21)
    - Name: `5Mÿ4¿CE7J?` (0x35, 0x4D, 0xFF, 0x34, 0xBF, 0x43, 0x45, 0x37, 0x4A, 0x3F)
- Friend #3 (index 2):
    - Code: `2877-9916-0557` (0xED, 0xAE, 0x2A, 0x02)
    - Name: `dBTDdBCÐPx` (0x64, 0x42, 0x54, 0x44, 0x64, 0x42, 0x43, 0xD0, 0x50, 0x78)
- Friend #4 (index 3):
    - Code: `2448-1313-5877` (0x05, 0x00, 0x00, 0x00)
    - Name: `‘yRDŒFfF0D` (0x91, 0x79, 0x52, 0x44, 0x8C, 0x46, 0x66, 0x46, 0x30, 0x44)
        - `‘` (0x91) = open single quote, make sure to type the open quote, not the close quote!
- Friend #5 (index 4):
    - Code: `4810-7269-3101` (0x6D, 0xBF, 0x2A, 0x02)
    - Name: `.F0pUDWD?` (0x2E, 0x46, 0x30, 0x70, 0x55, 0x44, 0x57, 0x44, 0x3F, 0x00)
        - The null-terminator will be added automatically after the 9-character name
- Friend #6 (index 5):
    - Code: `0773-4679-5648` (0x80, 0x70, 0x3A, 0x02)
    - Name: `+NòÑ?2éç` (0x2B, 0x4E, 0xF2, 0xD1, 0x3F, 0x32, 0xE9, 0xE7)

## Recruits

### Indexing/ordering
*Note that hackers often refer to recruits by their index within the game's team member table. The first 5 slots (index 0-4) are reserved for the hero, partner, and special episode player characters, so the first actual recruit is at index 5 ("TM5" = "Team Member 5").*

**Internal recruit order may not be the same as what shows in the Chimecho Assembly. Generally the internal order will follow the order in which members were recruited.**

Dismissing a recruit from the Chimecho Assembly causes all the recruits after it to be shifted back a slot in the table to fill the gap. For example, if you dismiss recruit #3, then recruits #4, #5, #6, ... will be shifted back to become recruit #3, #4, #5, ..., respectively. This makes it possible to correct mistakes in the setup by dismissing incorrectly configured recruits.

### Recruit setup
- Recruit #1 (index 5):
    - Name: `aiahe♂¡îz¡` (0x61 0x69 0x61 0x68 0x65 0xBD 0xA1 0xEE 0x7A 0xA1)
    - Capable of evolution
        - It may matter how long the dialogue prompt is after selecting "Evolve", anything short enough should be okay, but we haven't tested this thoroughly
            - Tested with a normal level-up evolution (Shellos)
            - The shortest (and therefore safest) option is a branching evolution, where the prompt is "Into what do you wish to evolve?"
- Recruit #2 (index 6):
    - Name: `oaiap¡?zß¡` (0x6f 0x61 0x69 0x61 0x70 0xA1 0x3F 0x7A 0xDF 0xA1)
        - This name can only be given _after_ the first evolution, otherwise the normal 10-character glitch will softlock the game on evolution.
    - ID >= 257, excluding multiples of 256
        - The easiest way is to use a female Pokémon of a species that isn't female-only. However, the "first" gender of most species starting with Kingdra (dex number 230) should also work
            - Background: Species have different IDs for different genders. For most normal Pokémon that can be male or female, male is the "first" gender with the "base" ID, and female is the "second" gender with an ID of (base+600). For Pokémon that can only be one gender (male-only, female-only, genderless), the "base" ID is assigned to that gender.
            - Base IDs generally follow Pokédex number order, but not exact value. Refer to [pmdsky-debug's `monster_id` enum](https://github.com/UsernameFodder/pmdsky-debug/blob/bc253325e1803e543df1049ff6c0f08d24cc901e/headers/types/common/enums.h#L116) for the exact list.
        - Multiples of 256 that won't work include:
            - 512: Leafeon (male)
            - 768: Ariados (female)
            - 1024: Torterra (female)
    - Species name must not have 10 characters
        - Since the game only prompts for a new nickname when evolving a Pokémon that _didn't_ already have one, it's only possible to apply the final name if the recruit name is the species name
    - Must be recruited from a dungeon
    - Already evolved for the first time at level 70
        - With WM, use Golden/Joy Seeds
        - Without WM, the easiest way is probably:
            - Recruit a female Omanyte from Brine Cave at level 36 (floors 2 or 4) or 37 (floor 6)
                - Even-numbered floors have wild Pokémon with the "second" gender, female in this case
            - Use [quicksave RNG manipulation](https://pmdspeedruns.miraheze.org/wiki/EoS_Bazaar_Manipulations) to obtain 33-34 Joy Seeds from a Secret Bazaar in Sky Peak
- Recruit #3 (index 7):
    - Name: `akaaaŸzŸßÌ` (0x61 0x6B 0x61 0x61 0x61 0x9F 0x7A 0x9F 0xDF 0xCC)
- Recruit #4 (index 8):
    - Name: `daaah…¿oìz` (0x64 0x61 0x61 0x61 0x68 0x85 0xBF 0x6F 0xEC 0x7A)
- Recruit #5 (index 9):
    - Name: `laaga¡Ÿ?zÛ` (0x6C 0x61 0x61 0x67 0x61 0xA1 0x9F 0x3F 0x7A 0xDB)
- Recruit #6 (index 10):
    - Name: `oekab¡:zd¡` (0x6F 0x65 0x6B 0x61 0x62 0xA1 0x3A 0x7A 0x64 0xA1)
- Recruit #7 (index 11):
    - Name: `aacacœŠ¡Ÿ:` (0x61 0x61 0x63 0x61 0x63 0x9C 0x8A 0xA1 0x9F 0x3A)
- Recruit #8 (index 12):
    - Name: `kioaizz¡?z` (0x6B 0x69 0x6F 0x61 0x69 0x7A 0x7A 0xA1 0x3F 0x7A)
- Recruit #9 (index 13):
    - Name: `dofgaZ¡ZzÇ` (0x64 0x6F 0x66 0x67 0x61 0x5A 0xA1 0x5A 0x7A 0xC7)
- Recruit #10 (index 14):
    - Name: `aekaoŸ:zŸ¡` (0x61 0x65 0x6B 0x61 0x6F 0x9F 0x3A 0x7A 0x9F 0xA1)
- Recruit #11 (index 15):
    - Name: `aiaaa?zÒßœ` (0x61 0x69 0x61 0x61 0x61 0x3F 0x7A 0xD2 0xDF 0x9C)
- Recruit #12 (index 16):
    - Name: `aaaaiŠâŸ?z` (0x61 0x61 0x61 0x61 0x69 0x8A 0xE2 0x9F 0x3F 0x7A)
- Recruit #13 (index 17):
    - Name: `boaia¡¡?zs` (0x62 0x6F 0x61 0x69 0x61 0xA1 0xA1 0x3F 0x7A 0x73)
- Recruit #14 (index 18):
    - Name: `aaaba6‘Š¡Ÿ` (0x61 0x61 0x61 0x62 0x61 0x36 0x91 0x8A 0xA1 0x9F)
        - `‘` (0x91) = open single quote, make sure to type the open quote, not the close quote!
- Recruit #15 (index 19):
    - Name: `aiŠoa?z“¡?` (0x61 0x69 0x8A 0x6F 0x61 0x3F 0x7A 0x93 0xA1 0x3F)
        - “ (0x93) = open double quotes, make sure to type the open quotes, not the close quotes!
- Recruit #16 (index 20):
    - Name: `iaaaizú¿?z` (0x69 0x61 0x61 0x61 0x69 0x7A 0xFA 0xBF 0x3F 0x7A)
- Recruit #17 (index 21):
    - Name: `aaaaaï4‘Š¿` (0x61 0x61 0x61 0x61 0x61 0xEF 0x34 0x91 0x8A 0xBF)
        - `‘` (0x91) = open single quote, make sure to type the open quote, not the close quote!
- Recruit #18 (index 22):
    - Name: `aaha…o,zŸû` (0x61 0x61 0x68 0x61 0x85 0x6F 0x2C 0x7A 0x9F 0xFB)
- Recruit #19 (index 23):
    - Name: `ccdbaZ…:ŸŸ` (0x63 0x63 0x64 0x62 0x61 0x5A 0x85 0x3A 0x9F 0x9F)
- Recruit #20 (index 24):
    - Name: `a****Ÿ****` (0x61 . . . . 0x9F . . . .)
        - `*` = anything, doesn't matter what

- Recruits #21-26 (index 25-30): can be anything, don't affect the setup as long as they exist

- Recruit #27 (index 31):
    - (The name doesn't matter)
    - Two stat options:
        - Option 1: 44 Atk, 12 SpA, 5 Def, 2 SpD
            - Quicker, but the game will crash if you try to save or open certain menus
            - With WM, this can be achieved quickly by:
                - Recruiting a level 1 Tangrowth from a mission
                - Leveling it up to level 3
                - Giving it 13 Proteins
                - Giving it 1 Iron
            - Without WM, two potentially viable ways to achieve this include:
                - Recruiting a level 3 Anorith from Drenched Bluff
                    - Getting lucky with a +1 SpA boost from a Gummi drink at Spinda's Café
                    - Getting lucky with stat drops for Def/SpD from bad drinks at Spinda's Café
                - Obtaining a level 2 Machop (either by recruiting one from a mission at level 1 or by recruiting one from Mt. Bristle at level 6 and giving it 4 Doom Seeds)
                    - Giving it 12 Proteins
                    - Giving it 2 Calciums
                    - Getting lucky with two +1 SpA boosts and a +1 SpD boost from Gummi drinks at Spinda's Café
        - Option 2: 48 Atk, 11 SpA, 5 Def, 2 SpD
            - Slightly slower, but allows saving and rebooting the game (which fixes corrupted memory) as long as you don't try to open certain menus
            - With WM, one of the best ways to achieve this quickly is by:
                - Recruiting a level 1 Farfetch'd from a mission
                - Giving it 13 Proteins
                - Giving it 1 Iron
                - Getting lucky with a +1 SpA boost from a Gummi drink at Spinda's Café
            - Without WM, the same Anorith and Machop strategies are viable, just with a different number of boosts
