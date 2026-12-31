import struct
from subprocess import Popen
from zipfile import ZipFile

process = Popen(["armips", "payload.asm"])
exit_code = process.wait()
assert exit_code == 0, f"Payload failed to compile! armips failed with code {exit_code}"

with open("Input_Log_Header.txt", "r") as f:
    input_log = f.read()
with open("payload.bin", "rb") as f:
    while True:
        chunk = f.read(1)
        if not chunk:
            break
        data = chunk[0]
        a = "."
        b = "."
        select = "."
        start = "."
        right = "."
        left = "."
        up = "."
        down = "."
        if(data & 0b00000001 != 0):
            a = "A"
        if(data & 0b00000010 != 0):
            b = "B"
        if(data & 0b00000100 != 0):
            select = "s"
        if(data & 0b00001000 != 0):
            start = "S"
        if(data & 0b00010000 != 0):
            right = "R"
        if(data & 0b00100000 != 0):
            left = "L"
        if(data & 0b01000000 != 0):
            up = "U"
        if(data & 0b10000000 != 0):
            down = "D"
        input_log += f"|    0,    0,  100,    0,{up}{down}{left}{right}{start}{select}{b}{a}.........|\n|    0,    0,  100,    0,...........r.....|\n"
input_log += "|    0,    0,  100,    0,..........lr.....|\n|    0,    0,  100,    0,..........l......|\n[/Input]"
with open("Input Log.txt", "w") as f:
    f.write(input_log)
with ZipFile('payload.bk2', 'w') as f:
    f.write('Input Log.txt')
    f.write('Header.txt')
    f.write('MovieSaveRam.bin.zst')
    f.write('SyncSettings.json')
