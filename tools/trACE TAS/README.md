# trACE TAS
This folder contains everything needed to generate a TAS that inputs a trACE payload:
* MovieSaveRam.bin is a hacked save file with trACE set up (but all the monsters are realistically attainable).
* InputLog-Header.txt contains the inputs needed to navigate from game boot to Luminous Spring.
* Header.txt and SyncSettings.json are miscellaneous files needed by the bk2 file.
* payload.asm holds the code for the secondary payload, to be converted into inputs. This is the only file you should really need to edit.
* inputify.py is a Python script that uses armips to compile payload.asm, convert it into inputs, and combine it with the above files to create payload.bk2.

This tool requires Python to be installed, and armips to be on your PATH. Run inputify.py to generate payload.bk2, which can be run in [BizHawk](https://github.com/TASEmulators/BizHawk/).
