# ACE Exploit Technical Details

This document discusses the code-level technical details of how the _Explorers of Sky_ (EoS) ACE exploit works. Fair warning: it is quite advanced, and meant as a technical reference for experienced hackers. For a friendlier conceptual overview, see the main [overview document](overview.md).

This document does not exhaustively document all payload-specific functionality (i.e., alternative setups for stage 0/1, or what code actually does once stage 2 setup is complete). See documents and comments included directly with the relevant code in [`exploits/`](../exploits) for such details.

This document assumes the North American version of EoS, since it's the only version with the 10-character Luminous Spring overflow glitch.

## Relevant debug information
See [pmdsky-debug](https://github.com/UsernameFodder/pmdsky-debug) for more complete definitions and symbol tables. The following information is copied here for convenience.

### Relevant type definitions
#### Luminous Spring
```c
// State of the outer control loop for the Luminous Spring state machine
enum luminous_spring_control_state {
    ...
    // Tearing down state before transitioning to DONE
    LUMINOUS_CTRL_FINALIZING = 6,
    ...
};

// Luminous Spring state structure
struct luminous_spring {
    ...
    char name_buffer[16]; // 0xB1
    int8_t dbox_id;       // 0xC1
    ...
    enum luminous_spring_control_state control_state; // 0xD8
    ...
};
```

#### Team members
```c
// Data for a monster (Pokémon) in ground mode (meaning outside of a dungeon)
// Size: 68 (0x44) bytes
struct ground_monster {
    // 0x0: flags: 1-byte bitfield
    bool f_is_valid : 1; // True if the entry is valid
    ...
    int8_t level;                  // 0x1: Monster level
    struct dungeon_id_8 joined_at; // 0x2
    uint8_t joined_at_floor;       // 0x3: See struct monster::joined_at_floor
    struct monster_id_16 id;       // 0x4: Monster ID
    int8_t level_at_first_evo;     // 0x6: Level upon first evolution, or 0 if not applicable
    ...
    uint8_t offensive_stats[2];    // 0xC: {atk, sp_atk}
    uint8_t defensive_stats[2];    // 0xE: {def, sp_def}
    ...
    char name[10];                 // 0x3A: Display name of the monster
};

// Table of team members in the Chimecho Assembly
struct team_member_table {
    // 0x0: List of all recruited team members, in chronological order of recruitment.
    //
    // The first two entries are fixed to the hero and partner. The next three entries are reserved
    // for special episode main characters, which differ (and will be updated here) depending on the
    // special episode. For example, in SE5, the third entry becomes Grovyle, with the fourth and
    // fifth entries becoming Dusknoir after progressing far enough into the special episode.
    //
    // Subsequent entries are normal recruits. If a member is released, all subsequent members will
    // be shifted up, so there should be no gaps in the list.
    struct ground_monster members[555];
    ...
};
```

#### Windows
```c
typedef void (*unk_dialogue_display_fn_t)(undefined* param_1, uint8_t param_2);

// State related to displaying the contents of a dialogue box
struct dialogue_display_state {
    ...
    unk_dialogue_display_fn_t field_0x30; // 0x30: Some unknown function pointer
    ...
};

// Context related to displaying the contents of a dialogue box
struct dialogue_display_ctx {
    ...
    struct dialogue_display_state display; // 0x4
};

// Scrolling message boxes, like those used for dialogue
struct dialogue_box {
    ...
    struct dialogue_display_ctx display_ctx; // 0xC
    char string_data[1024];                  // 0x128
};

// Data for different types of windows
union window_contents {
    ...
    struct dialogue_box* dialogue_box;
    ...
};

// Common parameters describing a window
struct window_params {
    ...
    // 0xC: heap-allocated contents for the window, varying by type.
    union window_contents contents;
};

// Generic structure for a window containing content
// Size: 224 (0xE0) bytes
struct window {
    struct window_params params; // 0x0
    ...
};

// Global list of all windows
struct window_list {
    struct window windows[20];
};
```

#### Nintendo WFC
```c
// Size: 12 (0xC) bytes
struct friend_data {
    int32_t friend_id; // 0x0: 32-bit ID encoded in a friend code, must be non-negative
    uint8_t checksum;  // 0x1: region-specific checksum value encoded in a friend code
    ...
};

struct friend_roster {
    char friend_names[16][10];      // 0x0: 10-character friend names
    struct friend_data friends[16]; // 0xA0: friend code data
};

// Contains settings configured from the top menu under "Nintendo WFC"
struct nintendo_wfc_data {
    struct friend_roster friend_roster; // 0x0
    char email[54];                     // 0x160: player's email address
};
```

### Relevant function addresses
- `StrcpySimple`: 0x2025100
- `GetWindowContents`: 0x202833C
- `ShowStringIdInDialogueBox`: 0x202F1C4
- `LuminousProcessTurn`: 0x238C1F8
- `LuminousGetTeamMemberName`: 0x238CC64

### Relevant data addresses
- `WINDOW_LIST`: 0x22A88DC
- `TEAM_NAME`: 0x22AB918
- `NINTENDO_WFC_DATA`: 0x22AAEEC
- `TEAM_MEMBER_TABLE`: 0x22ABDE0
- `LUMINOUS_SPRING_STRUCT`: 0x2388E70
- `LUMINOUS_SPRING_PTR`: 0x238CE40

## Stage 0: Escape
### Seeding the escape
1. When you first select a Pokémon to evolve in Luminous Spring from the team selection menu (this is the selection that opens up the submenu prompt with the "Evolve", "Summary", and "Cancel" options), the Luminous Spring state machine is in state 0xC.
2. `LuminousProcessTurn` calls to `LuminousGetTeamMemberName` (there are two possible call sites, but typically seems to be the one at 0x238C45C).
3. `LuminousGetTeamMemberName` copies the selected team member's name from `TEAM_MEMBER_TABLE` to its own buffer in `LUMINOUS_SPRING_STRUCT` by calling `StrcpySimple` at 0x238CC88.
   - To the effect of `StrcpySimple(LUMINOUS_SPRING_PTR->name_buffer, TEAM_MEMBER_TABLE.members[idx].name)`
   - In the European version of EoS, this bug was fixed by calling `StrncpySimple` with a size limit rather than `StrcpySimple`. That shuts down the escape entrypoint in EU.
4. When the selected team member's name is 10 characters long, `TEAM_MEMBER_TABLE.members[idx].name` is missing a null-terminator. This causes `StrcpySimple` to overflow, reading data at the start of `TEAM_MEMBER_TABLE.members[idx+1]` and copying it into `LUMINOUS_SPRING_PTR->name_buffer`. When `TEAM_MEMBER_TABLE.members[idx+1]` has enough nonzero bytes at the start (valid, recruited from a dungeon so `joined_at_floor` is nonzero, has a 2-byte monster ID where neither byte is 0), `LUMINOUS_SPRING_PTR->name_buffer` is also overflowed, and data is written into subsequent fields, starting with `LUMINOUS_SPRING_PTR->dbox_id`, which is overwritten by the value in `TEAM_MEMBER_TABLE.members[idx+1].level_at_first_evo`.
   - In the Japanese version of EoS, `StrcpySimple` is also used like in NA, but names are limited to 5 bytes, so can never overflow the 10-byte buffer. That shuts down the escape entrypoint in JP.
       - In this context, Japanese characters are transcoded via a table so that they each only take one byte, even if the underlying Shift JIS encoding takes multiple bytes.
5. When `TEAM_MEMBER_TABLE.members[idx+1].level_at_first_evo` is 70, it plants the phony window ID 70 in `LUMINOUS_SPRING_STRUCT.dbox_id`. This specific value is important for the escape, as will be discussed later.
6. When `StrcpySimple` finally encounters a null byte (typically this is `TEAM_MEMBER_TABLE.members[idx+1].level_at_second_evo`), it returns.
7. `LuminousProcessTurn` is able to continue mostly as normal. The state machine eventually opens the submenu prompt with the "Evolve", "Summary", and "Cancel" options.

### Escaping
8. The next time a dialogue box is created (this is typically after selecting "Evolve", but it can also happen if you try to exit Luminous Spring instead), the game tries to render the new dialogue box by calling `ShowStringIdInDialogueBox(LUMINOUS_SPRING_PTR->dbox_id, ...)` (there are many call sites, it depends on the specific dialogue being displayed).
9. The first thing `ShowStringIdInDialogueBox` does is call `GetWindowContents` with the window ID, which retrieves the pointer `WINDOW_LIST.windows[window_id].params.contents`. The rest of the function blindly interprets this pointer value as a `struct dialogue_box*`. We'll refer to this as the `dbox` variable.
10. When the window ID is 70, the pointer resolves to the address `0x22A88DC + 70*0xE0 + 0xC = 0x22AC628`, which is inside of `TEAM_MEMBER_TABLE`. More precisely, it's the address of `TEAM_MEMBER_TABLE.members[31].offensive_stats` (`0x22ABDE0 + 31*0x44 + 0xC`). We can control the 4 bytes that make up this pointer (Atk, SpA, Def, SpD) to craft any pointer value we want!
    - It's technically possible to have 0 as a stat value, though it doesn't actually matter; byte values from 1-255 are more than enough to escape.
11. In one of the main setups, we use the stat configuration of {48 Atk, 11 SpA, 5 Def, 2 SpD}, which encodes the `dialogue_box*` pointer value `0x2050B30` to be assigned to the `dbox` variable. As discussed later, this offset choice will allow us to use the team name later in the escape.
    - There are various other setups. For example:
        - The alternative stat configurations of {44 Atk, 12 SpA, 5 Def, 2 SpD} (`0x2050C2C`) and {48 Atk, 13 SpA, 5 Def, 2 SpD} (`0x2050D30`) also allow the team name to be used to escape, same as the main one we'll follow in this doc. The main one is preferred because the corruption it causes (discussed in the next step) doesn't prevent saving the game.
        - Stat configurations that point directly into more easily controllable parts of memory (like the friend roster or other team member's stats) can also be used, it just makes the stats harder to set up in-game.
12. `ShowStringIdInDialogueBox` proceeds to write to various fields on the `dbox` pointer, which corrupts bytes within the bounds of the phony `dialogue_box` structure, including rendering the string to be displayed in the dialogue box into `dbox->string_data`. In the main setup, various functions within the ARM9 binary are corrupted, which prevents certain menus from being opened after the exploit runs (unless the exploit payload itself repairs those bytes).
    - `dbox->string_data` isn't used past the copied string. Since this field is at the end of the `dialogue_box` structure, this means that shorter strings lead to fewer corrupted bytes. For example, the shortest string is the one that's shown when trying to evolve a Pokémon with a branching evolution ("Into what do you wish to evolve?").
13. The final thing `ShowStringIdInDialogueBox` does within its function call stack (two function calls deep) is call the function pointer at `dbox->display_ctx.display.field_0x30`, or in raw pointer arithmetic, `*(dbox + 0x40)`. In the main setup, this is `*(0x2050B30 + 0x40) = *(0x2050B70)`, which happens to be a pointer to `TEAM_NAME` from a data pool of a pre-existing ARM9 function (`GetMainTeamNameWithCheck` at `0x2050B10`). The end result is that the game runs the instruction `blx r2 => 0x2050B70` (at 0x2020CC4) and starts executing the bytes in `TEAM_NAME` as ARM instructions. We can control these bytes by setting the team name!
14. The 10 bytes in `TEAM_NAME` gives us 2 4-byte instructions to work with. In our main setup, the game's character encoding allows us to encode instructions that load a different pointer from `NINTENDO_WFC_DATA.friend_roster.friends[2].friend_id` (which we can freely set to any nonnegative `int32` value) into a register, then branch to `NINTENDO_WFC_DATA.friend_roster.friends[1].friend_id` to run another instruction (which again, can be any nonnegative `int32` value rather than just character bytes).
15. The single `int32` value we encode in `NINTENDO_WFC_DATA.friend_roster.friends[1].friend_id` lets us branch-exchange (`bx`) to the address we loaded into the register in the previous step. This allows us to trampoline to essentially arbitrary memory addresses, typically into better, larger regions of memory where we have more control to write longer programs. The use of a branch-exchange allows us to set the 0th bit of the branch address to swap to Thumb mode, which gives us access to a more compact instruction set to work with (2 bytes per instruction rather than 4). In the main setup, we branch-exchange to `NINTENDO_WFC_DATA.friend_roster.friend_names`, which gives us 160 contiguous bytes of controllable character data to work with.
16. At this point, we've properly escaped! Now we can run a small and limited Thumb program from player-controlled bytes.

## Stage 1: Input decoder
The stage 1 "primary" payload allows us to bootstrap execution further, so that we can run larger ARM payloads.

Different setups may utilize different primary payload types, but they all have notable limitations. For example:

- In the main setup, the primary payload is written with Thumb instructions encoded in string data in `NINTENDO_WFC_DATA.friend_roster.friend_names`. This means that we have to work with a [limited instruction set](char-thumb-instructions/), and are limited to the 80 instructions (160 bytes).
- A different setup writes the primary payload directly within the team member names (`TEAM_MEMBER_TABLE.members[i].name`), chaining the discontiguous name buffers together with branches every fifth instruction (so each name encodes 4 real instructions, plus a branch to the next name). This requires the same limited instruction set as the main setup, but allows for longer primary payloads.
- A different setup writes the primary payload directly within the team member stats (`TEAM_MEMBER_TABLE.members[i].offensive_stats`), chaining the discontiguous regions together with branches every other instruction (so 1 real instruction encoded in `offensive_stats`, plus a ranch encoded in `defensive_stats`). This provides a fuller instruction set than the string setups. The major downside is that stats are extremely difficult to set up legitimately in actual gameplay.

Because of these limitations, our goal is generally to free ourselves of these restrictions with the smallest primary payload possible. We accomplish this by writing a simple "decoder" program as the primary payload. A decoder program must do the following:

1. Read player-controlled memory from some input source that has a limited range of values (meaning not all byte values from 0-255 are valid inputs).
2. Use some type of decoding algorithm to transform the limited input bytes into truly arbitrary output bytes (any value from 0-255).
3. Write the output to a contiguous and unused region of memory, as a properly executable program. This is the stage 2 "secondary" payload.
    - In practice, the secondary payload is almost always written somewhere in the well-known [overlay 36](https://wiki.skytemple.org/index.php/Extra_Overlay_Areas) memory region starting at 0x23A7080.
4. Branch to the secondary payload (often switching back to ARM mode from Thumb with a `bx`, where the 0th bit of the branch address is unset) to execute it.

There are various different types of decoders; see the [stage 1 primary payloads](../exploits/stage1_primary_payloads/) for the full details. Here, we summarize the ideas behind two of the most important types of decoders:

- Nickname ACE ("NicknACE") decodes the secondary payload from team member nicknames (`TEAM_MEMBER_TABLE.members[i].name`). The key idea is that every single byte value from 0-255 can be represented as the single-byte sum (the sum modulo 256) of two properly chosen character bytes, even though the byte value of any single character is limited. NicknACE decodes one byte of output as `(TEAM_MEMBER_TABLE.members[i].name[j] + TEAM_MEMBER_TABLE.members[i].name[j+5]) & 0xFF`, sweeping over name offsets `j` and team members `i`.
- Controller ACE ("trACE") decodes the secondary payload from controller inputs. The operating principle is that the Nintendo DS hardware already represents button inputs as a bitvector, with one bit per button. The trACE decoder allows the player to "build" a full byte by accumulating bits into it by pressing 8 different buttons (A, B, Select, Start, Right, Left, Up, Down), with a separate button (R) to "finalize" the byte, write it, and move onto the next one. A special button combination (L+R) writes the last byte and branches to the secondary payload. The button press bitvector is read from the same location (0x22A355C) that `GetHeldButtons` (0x20061EC) uses.

Once the primary decoder payloads are in place, the only thing that's left is to set up encoded secondary payloads to run.

## Stage 2: ACE payload
The stage 2 "secondary" payload is the "real" payload in a sense. At this stage, we can basically write any program we want (within reason). Once compiled/assembled, the binary can be encoded with an external encoder corresponding to the decoder being used (nicknACE, trACE, or something else).

For many useful payloads that want to return to normal gameplay in some capacity, the code needs to do some "cleanup" tasks to properly exit Luminous Spring, and optionally repair problematic corruption caused during stage 0 by `ShowStringIdInDialogueBox` or the escape trampoline sequence (by rewriting the corrupted bytes to their original values). Exiting Luminous Spring is fairly simple. All the payload needs to do is:

1. Set `LUMINOUS_SPRING_STRUCT.control_state` to `LUMINOUS_CTRL_FINALIZING` (0x6).
2. Return execution to the original function pointer call within `ShowStringIdInDialogueBox` (i.e., return to 0x2020CC8), to hand off control back to the Luminous Spring state machine.
    - If the payloads left the link register untouched, this is as simple as `bx lr`.

When `ShowStringIdInDialogueBox` returns and `LUMINOUS_SPRING_STRUCT.control_state == LUMINOUS_CTRL_FINALIZING`, the Luminous Spring state machine will enter its terminal state and exit overlay 16 on its own, returning the player to the Crossroads.

For a payload to accomplish more than just exiting, it can just run whatever instructions it needs to before returning to `ShowStringIdInDialogueBox`. Advanced payloads can install hooks so that payload code can be triggered at a later point, after Luminous Spring has exited. Payloads involving the scripting engine may rewrite script opcodes to run additional scripting tasks (this is how the credits warp payload triggers the epilogue cutscene, for example).
