# Produces .dat files for use with the "dbox_uncorrupt.asm" secondary payload.

DBOX_SITE_PTR = 0x2050C2C
TEXT_STRING_RESTORE_SIZE = 0x3E # 0x25 for split evolution, ~0x64 for default evolution

# These are the known byte ranges that get corrupted by the payload. 
CORRUPTED_BYTES_TABLE = [
    [0x00,0x09-0x00+1],
    [0x6C,0x72-0x6C+1],
    [0x74,0x7B-0x74+1],
    [0x88,0x9D-0x88+1],
    [0xA0,0xAD-0xA0+1],
    [0xB0,0xB8-0xB0+1],
    [0xBC,0xBC-0xBC+1],
    [0xD4,0xD4-0xD4+1],
    [0xEC,0xEC-0xEC+1],
    [0x104,0x104-0x104+1],
    [0x128,TEXT_STRING_RESTORE_SIZE],# Standard back out of menu
]


# dump runtime RAM starting at 0x02000000 into "dump.bin"
with open("dump.bin", 'rb') as f_in:
    corrupted_bytes = b''
    with open(f"orig_{DBOX_SITE_PTR:07X}.dat",'wb') as f_out:
        for i in range(len(CORRUPTED_BYTES_TABLE)):
            s = DBOX_SITE_PTR + CORRUPTED_BYTES_TABLE[i][0] - 0x02000000
            n = CORRUPTED_BYTES_TABLE[i][1]
            f_in.seek(s)
            corrupted_bytes += f_in.read(n)
        f_out.write(corrupted_bytes)