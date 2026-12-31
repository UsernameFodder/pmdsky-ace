# Character Thumb Instructions

This directory contains tables of valid Thumb instructions that can be encoded by pairs of characters in the normal string encoding used by _Explorers of Sky_.

Files are organized by opcode. Each file contains one valid instruction per line, with the two-character string representation, the raw bytes they encode, and the instruction encoded (in Ghidra-style syntax).

The files ending in `-0.txt` are for instructions that can be encoded with null bytes. This means they can only be encoded at the very end of a string by making use of the null-terminator.

Instructions involving `pc`-relative offsets as arguments are adjusted so that they read as instruction-address-relative instead. This makes it easier to reason about when hand-crafting assembly code. For example, `b +0x44` is a branch to the instruction at the address 0x44 after that of the branch instruction.

Note: the `bl` and `blx` instructions in Thumb are generally encoded as two separate halfwords, where the first sets `lr` relative to `pc` plus an offset, and the second actually performs the branch relative to `lr` plus an offset. The tables in [`bl.txt`](bl.txt) and [`blx.txt`](blx.txt) aren't technically correct, as they account only for the second halfword, assuming that the prior instruction set `lr` equal to `pc`. This doesn't particularly matter for ACE payloads because we don't generally want to use `bl` and `blx` instructions anyway (since they mess up the `lr`). But if the branch-link instructions ever end up being useful for something, these two tables could probably be fixed to be more accurate.
