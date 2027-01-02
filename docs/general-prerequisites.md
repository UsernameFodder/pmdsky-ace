# General Programming Concepts

This document discusses general programming concepts that are important for understanding the _Explorers of Sky_ (EoS) ACE exploit. All of these are concepts you can learn about elsewhere, and aren't specific to EoS. They're listed here primarily for the convenience of self-contained documentation.

Sections are organized loosely from least advanced to most advanced. Those with only basic programming knowledge may have to read through all of them, while experienced programmers (especially those who already have low-level systems programming knowledge) can likely skip some or all of the sections in this document.

## Memory layout and structures
In computer programs, all data (including code) is a collection of numbers. People often like to use the phrase "1s and 0s" in reference to the bits used to represent these numbers, but in practice, most systems work in terms of bytes (values from 0 to 255, or 0x0 to 0xFF in hexadecimal notation). Programs work with bytes laid out in memory (typically random-access memory, or "RAM"), where every byte is assigned a specific "address" (just another number). For example, the game's main program is loaded into memory at the address 0x2000000. Here's the first 32 bytes of it (in hex):

```
02000000  ff de ff e7 ff de ff e7  ff de ff e7 ff de 1a 27
02000010  2e da 94 a5 d0 60 f9 d9  23 89 79 35 50 fb 92 dc
```

These specific bytes are obviously meaningless to most people, but programs work by interpreting bytes at the right addresses in the right way.

One technique programmers use to make sure bytes are interpreted the right way is by grouping related data together in a "data structure". Each piece of information ("field") in the structure takes a precise number of bytes meant to be interpreted a specific way (its "type").

For example, EoS stores data about each Pokémon on your team as a structure called a `ground_monster`. It's defined like this:

| Field     | Type       | Bytes |
| --------- | ---------- | ----- |
| Valid?    | boolean    | 1     |
| Level     | integer    | 1     |
| Joined at | dungeon ID | 1     |
| ...       | ...        | ...   |
| Name      | characters | 10    |

In memory, a level 4 Anorith recruited from Drenched Bluff (dungeon ID 3) would look something like this (don't worry about the specific character byte values right now):

```
  Bytes: 01     04    03   ... 41  6e  6f  72  69  74  68  00 00 00
Meaning: valid  Lv 4  ID 3 ... 'A' 'n' 'o' 'r' 'i' 't' 'h'
```

## Pointers and struct field accesses
Programs frequently access data "somewhere else" in memory, so that they don't have to copy the data to a local working area in order to use it. This is accomplished with pointers, which are small pieces of data (4 bytes in EoS) that hold the memory address (remember, just a number) of the piece of data they reference, rather than the data's actual byte values. Code is allowed to read bytes from or write bytes to memory at the address a pointer "points" to.

For example, the first team member's data exists at the memory address 0x22ABDE0. The game's code will typically access it by pointer, meaning it only has to store the 4-byte value 0x22ABDE0 in its local working area rather than copying the entire structure (which happens to be 68 bytes).

Structure fields are typically accessed through a pointer by adding that field's specific offset (relative to the start of the structure) to the pointer. For example, to read a team member's "Joined at" field from its pointer, the game would read the number that sits 2 bytes after the start of the structure, at the address 0x22ABDE0 + 2 = 0x22ABDE2.

Pointers can point to _code_, too (since code is another type of data). Usually this type of pointer points to the start of a specific function's code (a "function pointer"), which allows other code to jump to different functions dynamically. If you're familiar with a programming language with polymorphic types (e.g., class methods, interfaces, etc.), function pointers are typically how such behavior is implemented under the hood.

## Endianness
When an integer value requires more than a single byte to represent, there's different ways those bytes could be ordered in memory (so-called "[endianness](https://en.wikipedia.org/wiki/Endianness)"). For example the pointer value 0x22ABDE0 consists of the individual bytes 0x02, 0x2A, 0xBD, and 0xE0. In memory, one might naively expect it to look like:

```
0x02 0x2A 0xBD 0xE0
```

However, for technical reasons, multi-byte integers are typically stored with their constitutent bytes in "reverse" order ("little-endian") in EoS:

```
0xE0 0xBD 0x2A 0x02
```

The details behind this choice are not important for us; you only need to know that this is how the game interprets multi-byte integer values from memory.

## String encoding, C-strings, and null-termination
Integers are easy to represent as bytes, because bytes are already integer values! But what about strings? How do you represent "Anorith" as a collection of bytes? The answer is to "encode" the characters in the string as integer values...somehow. One such encoding most programmers are familiar with is [ASCII](https://en.wikipedia.org/wiki/ASCII), where each character is assigned a unique byte value. For example, the character 'A' is given the value 0x41 in ASCII. This is more or less how EoS does it, just with more characters than are defined by ASCII. Strings just become sequences of one-byte values in memory. "Anorith" is:

```
41 6e 6f 72 69 74 68
```

There's one problem: strings come in different lengths. "Anorith" takes 7 bytes, but "Bulbasaur" takes 9 bytes. Any code that works with string data needs a way to know how many bytes to read from memory before the string "ends". If the code just always read, say, 10 bytes, then for the string "Anorith", the last 3 bytes would be 3 random unused bytes. If the game tried to display that, it might end up displaying something like "Anorith���" instead of "Anorith".

There are different ways to solve this problem. EoS uses something called "C-strings" (named after the C programming language), where a special byte, called a "null-terminator", with value 0 (i.e., a null value) is added at the end of a string to "terminate" it. This allows code that works with C-string data to know when to stop: it stops when it reads a null-terminator. So as a C-string, "Anorith" would be:

```
41 6e 6f 72 69 74 68 00
                     ^
                     null-terminator
```

## How CPUs read and execute instructions
How does "code" actually work? How does a CPU know what to _do_ just from a big sequence of bytes in memory? We don't need to get too in the weeds here; you really only need to understand two ideas: instructions and the program counter.

### Instructions
Just like memory is broken up into individual bytes, programs are broken up into individual "instructions", which are laid out consecutively in memory. An instruction is a small unit of data that instructs a CPU to do some specific task, like "add these two numbers together" or "read a byte from this address". In an ARM CPU (which is what the Nintendo DS uses), each instruction is exactly 4 bytes (or 2 bytes in special cases). CPUs are "hard-wired" to interpret different numbers as different instructions (where the exact numbers and instructions available depends on the CPU). For example, for the CPU used by the Nintendo DS, the number 0xE0800001 represents an instruction to add two numbers together, and the number 0xE5D01000 represents an instruction to read a byte from a particular address.

### Program counter
How does a CPU keep track of which instruction it should execute next? With something called the "program counter". This is a special number the CPU holds in a special place (that place is a "register", but that's not important here), which contains the address of the next\* instruction to be executed. When a CPU runs a program, it starts wherever the program counter is initialized, then alternates between running that instruction, and incrementing the program counter to the next instruction. Forever and ever.

However, a program itself can modify what's in the program counter with specific instructions. So a program can "jump around" between instructions that may not be next to each other, depending on how the program is written. These kinds of instructions are called "jump" or "branch" instructions, and are essential for implementing the control-flow constructs that programmers are familiar with (like `if` conditional statements, loops, function calls, etc.). They're also key to the way the ACE exploit tricks the CPU's execution into "escaping" from the game's intended program.

\*It's actually not quite so simple, but the precise details aren't important here.
