# ACE Exploit Overview

This document aims to provide an overall sketch of how the _Explorers of Sky_ (EoS) ACE exploit works, without getting too into the weeds on the [precise technical details](technical-details.md).

Combined with the prerequisite docs linked below, this is intended to be a self-contained overview for readers who have basic knowledge of coding in at least one programming language (though the less knowledge you have, the more effort it may take to understand). More experienced readers may skip sections in the prerequisite documents (especially the general prerequisites doc) as they see fit.

If you don't care how it works and just want setup instructions, see [`setups/`](setups/).

## Prerequisites
The overview in this document assumes knowledge covered in the following docs. Experienced programmers may be able to skip some or all of the general concepts sections, depending on level. However, you should probably still read the EoS concepts doc unless you're an experienced EoS hacker already.

- [General Programming Concepts](general-prerequisites.md)
- [Explorers of Sky Concepts](pmdsky-prerequisites.md)

## Stage 0: Escape
### Seeding the escape
It all starts in Luminous Spring.

When you select a Pokémon to evolve, the game looks up its information in the team member table and copies its name to a working area, so that it can use that name when displaying dialogue. There's a bug in here. To understand it, let's look at how the data from the copy source and destination are laid out in memory.

#### Copy source (the team member table)
The data in the team member table is laid out in memory like this:

```
========   Start of team member x's data   ========
- other stuff (58 bytes)
- name (10 bytes) <-- copy starts reading from here
========    End of team member x's data    ========

======== Start of team member (x+1)'s data ========
- other stuff (6 bytes)
- level at which first evolution happened (1 byte)
...
```

Pokémon are allowed to have up to 10 characters in their names. If the name is 10 characters long, it takes all 10 bytes at the end of the team member's data, and there's no room for a null-terminator at the end.

In the North American version of EoS, the name-copying code expects null-terminated C-strings. When team member x's name isn't null-terminated, the copying function keeps going and starts copying team member (x+1)'s data as if they were character bytes, until it hits a zero byte somewhere. For our purposes, we only care that it copies up to the 7th byte (the level at first evolution).

#### Copy destination (working area)
The data in Luminous Spring's working area is laid out in memory like this:

```
- name (16 bytes)            <-- copy starts writing into here
- ID of dialogue box window currently being displayed (1 byte)
```

When the code copies up to the 7th byte of team member (x+1)'s data, that totals 17 bytes, which is more than the 16 character bytes of designated space in the working area. So the last byte "overflows" into the byte that's meant to hold the dialogue box ID.

#### The setup
What does this all mean? It means that if we set up team member x's name to have 10 characters, and we set up team member (x+1) to have evolved for the first time at a specific level, then we can trick the game into overwriting a dialogue box ID with that level. In our setup, the level we want is 70, for reasons that will be explained later.

Graphically, it might look something like this:

```
      |         Team member x's name          | (x+1)'s data
      ---------------------------------------------------------------
From: 'C' 'h' 'a' 'r' 'm' 'a' 'n' 'd' 'e' 'r' | x x x x x x   70
      -V---V---V---V---V---V---V---V---V---V----V-V-V-V-V-V---V------
  To: 'C' 'h' 'a' 'r' 'm' 'a' 'n' 'd' 'e' 'r'   x x x x x x | 70 (!)
      ---------------------------------------------------------------
      |             Intended copied name region             | dbox ID
```

### Escaping
The bad copy happens when you select a Pokémon to evolve, but nothing bad happens yet, because all Luminous Spring does after that is bring up another selection menu.

```
> Evolve
  Summary
  Cancel
```

But what happens when you select "Evolve"? Now, the game displays some dialogue. For example, what it _wants_ to show is something like:

> Charmander... You shall evolve into Charmeleon. Will you evolve?

To do this, it consults the dialogue box window ID it has stored in its working area...which is the phony value of 70 we planted earlier! But the game just trusts the value without validating it. What happens when the game tries to display the dialogue box with window ID 70? To do this, we need to look at how windows are laid out in memory.

#### Windows
Dialogue boxes are just one type of window, which all live in a table that can hold up to 20 entries. It's just an array of structures, like this:

```
========  Start of table  ========
|  window 0's data (224 bytes)   |
|  window 1's data (224 bytes)   |
|              ...               |
|  window 19's data (224 bytes)  |
========   End of table   ========
```

What happens when the game tries to access window 70? It just reads whatever data happens to be in the spot where the phantom "window 70" _would_ be if the table went that far. Data that's decidedly _not_ window-y.

```
========  Start of table  ========
|  window 0's data (224 bytes)   |
|  window 1's data (224 bytes)   |
|              ...               |
|  window 19's data (224 bytes)  |
========   End of table   ========
========  Wait, no, stop! ========
| "window" 20's data (224 bytes) |
|              ...               |
| "window" 70's data (224 bytes) | <-- You are here
```

So what data actually lives in "window" 70? As it turns out, the _team member table_. Specifically, it lines up exactly with the start of the team member at index 31.

#### Dialogue boxes

What does the game actually do with "window" 70's (which is really team member index 31's) data? The window structure is a generic structure; the stuff specific to the _dialogue box_ type of window lives elsewhere, and a window normally just holds a pointer to it.

Since the data is actually from the team member at index 31, this means that some of its data is interpreted as a pointer to some other memory address. This data turns out to be the team member's stats (Atk, SpA, Def, SpD). In our setup, we use the stat combination (48 Atk, 11 SpA, 5 Def, 2 SpD) to encode a specific address (0x2050B30).

```
What the game sees, window 70: | Pointer to dialogue box data  |
                               |  48   |  11   |   5   |   2   |
  Actual data, team member 31: |  Atk  |  SpA  |  Def  |  SpD  |
```

So, what does the game do with this pointer? It turns out that the dialogue box structure holds a different pointer, this time to a _function_ address. The game normally calls the function by jumping to the address encoded in this pointer, and executing whatever is there as code.

But remember, this is no ordinary dialogue box. What data actually lives in the "dialogue box"? The chosen setup lines things up so that the "function" pointer is instead a pointer to the team name. This pointer just happens to exist in the game's code for other, legitimate uses; it's not something we write ourselves.

```
What the game sees, dialogue box: | Function pointer  |
                                  |     0x22AB918     |
                     Actual data: | Team name pointer |
```

The team name is something we can control! If we set the team name to a specific value, we can craft instructions that the game will execute!

#### The setup
What does this all mean? It means that if we set team member 31's stats precisely to (48 Atk, 11 SpA, 5 Def, 2 SpD), and then we select "Evolve" in the Luminous Spring menu, the game will eventually start executing bytes from the team name as instructions.

### Jailbreaking
At this point, we technically have ACE! But it's kind of lousy, because the team name only gives us 10 bytes to work with. Since each ARM instruction is 4 bytes, that gives us only 2 instructions. And on top of that, characters can only take specific byte values. So we can't even freely choose our instructions; we're limited to a specific subset that can be represented by character data. Our immediate goal is to "jailbreak" ourselves, so we have more room to work.

Thankfully, this is easy enough. We just encode instructions that jump to a better place in memory that's larger, but we still have control over. In the main setup, the "better place" we jump to is a 160-byte contiguous region of memory where the names of friends in the player's Nintendo WFC friend roster (i.e., from friend codes) are stored.

The details here are unimportant. In the main setup, just know that the this is accomplished by setting the team name to "p92åžýÿê", alongside setting specific friend codes in the second and third slots in the friend roster. See the different [stage 0 escape payloads](../exploits/stage0_escapes/) if you're interested in the details.

## Stage 1: Input decoder
At this point, we have better ACE, but we're still limited. In the main setup, writing programs in friend names is [limited in instruction set](char-thumb-instructions/) (since they're still character bytes) and limited in length (since the friend roster is limited to 16 friends). There are other setups to escape into different memory regions, but they all have some sort of limitation, whether it's restrictions in what we can write, or difficulty in actually setting up the bytes in normal gameplay.

So, our goal now is to write a program that lets us jailbreak ourselves even further; this time with the more ambitious goal of being able to write truly arbitrary byte values to some spot in memory, and execute them as instructions.

There are different ways to do this. Here, we'll talk about one of the most important types of decoders: the nickname decoder ("NicknACE"). For the full details on other decoders, see the [stage 1 primary payloads](../exploits/stage1_primary_payloads/).

### NicknACE
Team member nicknames are fairly easy to control, and there are lots of them to work with, but as previously mentioned, character data only lets us write a subset of all possible byte values from 0-255. How can we get around this limitation?

Let's say we want to create the byte value 0x0. There's no characters that correspond to that byte value. But if we add two different character values, say `a` (0x61) and `Ÿ` (0x9F), we get the two-byte value 0x100. If we just look at the least significant byte (equivalent to taking the sum modulo 256), that gives us our target 0x0. As it turns out, 0x0 isn't special; by summing two characters and taking the least significant byte, we can get any byte value from 0-255. This is the key insight behind nicknACE.

Since each team member name has 10 characters and we need two characters per target byte, we pair up characters within each name to be summed. For example, we can encode the output byte sequence of `0x0`, `0x1`, `0x2`, `0x3`, `0x4` as the nickname "ababcŸŸ¡¡¡", because `a + Ÿ -> 0x0`, `b + Ÿ -> 0x1`, `a + ¡ -> 0x2`, `b + ¡ -> 0x3`, and `c + ¡ -> 0x4`.

The only thing left to figure out is where to write the output payload to. Thankfully, this has an easy solution. The EoS hacking community has known for a long time that there's a large unused memory region, which we now call [overlay 36](https://wiki.skytemple.org/index.php/Extra_Overlay_Areas). So we can pretty much always just write our "payload" there, and then execute the program once we're done writing it.

## Stage 2: ACE payload
Now we truly have ACE. With proper setup, we can write arbitrary programs, encode it as a "payload" in-game (e.g., by setting team member nicknames) that our decoder program will decode into the free overlay 36 memory region and execute as code when we trigger the glitch in Luminous Spring.

There's one more thing worth mentioning: the game still thinks we're in Luminous Spring! That's where this all started, after all. Depending on what the ACE payload does, maybe this doesn't matter. But many useful payloads (e.g., the credits warp payload used in speedruns), want to modify the game state and then return to normal gameplay, and that can't be done if we're stuck in Luminous Spring.

Thankfully, exiting Luminous Spring cleanly is very easy. The code is structured so that if you set a single "state" variable to a specific value (0x6), the whole thing exits and kicks the player back to the Crossroads. So as long as the payload sets that value and then returns the initial escape point (the part of the Luminous Spring code where the function pointer was called), gameplay can continue as normal.
