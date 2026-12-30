# pmdsky-ace

> [!WARNING]
> **🚧 This repository is under construction.** Content may be missing or lacking polish. This warning will remain until a high-quality standard is reached.

Documentation and tooling for [arbitrary code execution](https://en.wikipedia.org/wiki/Arbitrary_code_execution) (ACE) in _Pokémon Mystery Dungeon: Explorers of Sky_ (EoS).

## Arbitrary code execution? How?
The North American version of the game has a buffer overflow glitch in Luminous Spring that we can exploit to take control.

See the [overview doc](docs/overview.md) as a starting point if you're interested in the details on how it works. If you don't care how it works and just want setup instructions, see [`docs/setups/`](docs/setups/).

## What's in this repository?
- [`docs/`](docs/) contains documentation about how the exploit works, prerequisite concepts about the game's internal systems, and other supporting documentation
- [`exploits/`](exploits/) contains code meant to be executed by the game as part of the ACE setup
- [`tools/`](tools/) contains assorted scripts meant to help with exploit development or setup

## Credits
Lots of people helped! This section credits the initial work done prior to the creation of this repo. For subsequent contributions, see the GitHub repository's contributor list.

### Initial discovery
- Chesyon
- UsernameFodder

### Exploit development
- Chesyon (lots of stuff)
- UsernameFodder (lots of stuff)
- happylappy (lots of stuff)
- irdkwia (lots of stuff)
- Adex (credits warp payloads, keyboard input payload mechanism)
- Frostbyte (initial controller input primary payload)
- magentarules (testing, first full execution of exploit from a fresh save file)
