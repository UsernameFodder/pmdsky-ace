import base64
# This file should be placed in the same folder as payload.asm.

USABLE_CHARS = {
    97: "a",
    98: "b",
    99: "c",
    100: "d",
    101: "e",
    102: "f",
    103: "g",
    104: "h",
    105: "i",
    106: "j",
    107: "k",
    108: "l",
    109: "m",

    110: "n",
    111: "o",
    112: "p",
    113: "q",
    114: "r",
    115: "s",
    116: "t",
    117: "u",
    118: "v",
    119: "w",
    120: "x",
    121: "y",
    122: "z",

    65: "A",
    66: "B",
    67: "C",
    68: "D",
    69: "E",
    70: "F",
    71: "G",
    72: "H",
    73: "I",
    74: "J",
    75: "K",
    76: "L",
    77: "M",

    78: "N",
    79: "O",
    80: "P",
    81: "Q",
    82: "R",
    83: "S",
    84: "T",
    85: "U",
    86: "V",
    87: "W",
    88: "X",
    89: "Y",
    90: "Z",
    
    49: "1",
    50: "2",
    51: "3",
    52: "4",
    53: "5",
    54: "6",
    55: "7",
    56: "8",
    57: "9",
    48: "0",
    58: ":",
    43: "+",
    45: "-",
    
    44: ",",
    46: ".",
    161: "¡",
    33: "!",
    191: "¿",
    63: "?",
    145: "‘",
    146: "’",
    147: "“",
    148: "”",
    189: "♂",
    190: "♀",
    32: " ",

    224: "à",
    225: "á",
    226: "â",
    227: "ã",
    228: "ä",
    229: "å",
    230: "æ",
    231: "ç",
    232: "è",
    233: "é",
    234: "ê",
    235: "ë",
    236: "ì",

    237: "í",
    238: "î",
    239: "ï",
    240: "ð",
    241: "ñ",
    242: "ò",
    243: "ó",
    244: "ô",
    245: "õ",
    246: "ö",
    248: "ø",
    156: "œ",
    154: "š",

    254: "þ",
    249: "ù",
    250: "ú",
    251: "û",
    252: "ü",
    253: "ý",
    255: "ÿ",
    158: "ž",

    192: "À",
    193: "Á",
    194: "Â",
    195: "Ã",
    196: "Ä",
    197: "Å",
    198: "Æ",
    199: "Ç",
    200: "È",
    201: "É",
    202: "Ê",
    203: "Ë",
    204: "Ì",

    205: "Í",
    206: "Î",
    207: "Ï",
    208: "Ð",
    209: "Ñ",
    210: "Ò",
    211: "Ó",
    212: "Ô",
    213: "Õ",
    214: "Ö",
    216: "Ø",
    140: "Œ",
    138: "Š",

    222: "Þ",
    217: "Ù",
    218: "Ú",
    219: "Û",
    220: "Ü",
    221: "Ý",
    159: "Ÿ",
    142: "Ž",
    223: "ß",
    133: "…",
}
'''
; 0-26: [_, a, b, c, ... y, z] (near continuous)
; 27-53: [@, A, B, C, ..., Z] (continuous)      
; 54-63: [0,1,2,3,4,5,6,7,8,9] (continuous)    
'''
EMAIL_ALPHABET = b"_abcdefghijklmnopqrstuvwxyz@ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"

import base64

STANDARD_ALPHABET = b"ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"


ENCODE_TABLE = bytes.maketrans(STANDARD_ALPHABET, EMAIL_ALPHABET)
DECODE_TABLE = bytes.maketrans(EMAIL_ALPHABET, STANDARD_ALPHABET)

def custom_b64encode(data: bytes) -> bytes:
    return base64.b64encode(data).translate(ENCODE_TABLE)

def custom_b64decode(encoded: bytes) -> bytes:
    return base64.b64decode(encoded.translate(DECODE_TABLE))

import struct
from subprocess import Popen




NA_CONSTANT_DATA = [ord(c) for c in "EYFY"]

def calc_byte_checksum(val):
    for i in range(8):
        val <<= 1
        if (val & 0x100) != 0:
            val ^= 0b111
    return val
''' 
Stolen Shamelessly from UsernameFodder.
'''
# maps each possible source byte value to a corresponding 2-byte checksum value
BYTE_CHECKSUMS = [calc_byte_checksum(b) for b in range(256)]

def calc_fcid_checksum(fcid):
    byte_buffer = []
    # The 32-bit ID's little endian bytes
    for i in range(4):
        byte_buffer.append(fcid & 0xff)
        fcid >>= 8
    # constant language-specific bytes
    byte_buffer += NA_CONSTANT_DATA

    # iteratively chain byte checksums to get the final checksum value
    s = 0
    for b in byte_buffer:
        s = BYTE_CHECKSUMS[(b ^ s) & 0xff]
    return s & 0x7f

def format_friend_code(concatenated_id):
    stringified = f"{concatenated_id:012d}"
    return f"{stringified[:4]}-{stringified[4:8]}-{stringified[8:]}"

def create_friend_code(fcid):
    if not (0 <= fcid < 2**31):
        raise ValueError(f"invalid ID: {fcid:#x}")
    checksum = calc_fcid_checksum(fcid)
    concatenated_id = (checksum << 32) | fcid
    return f"{format_friend_code(concatenated_id)}"


process = Popen(["armips", "bACE64.asm"])
exit_code = process.wait()
assert exit_code == 0, f"Payload failed to compile! armips failed with code {exit_code}"

with open("bACE64_primary.bin", "rb") as f:
    nicknames = []
    friend_codes = []
    email = ""
    # Validate Nicknames!
    for i in range(16):
        name = ""
        nick_bytes = list(f.read(10))
        terminated = False
        for c in nick_bytes:
            if c == 0:
                terminated = True
                continue
            if terminated:
                print("ERROR: Nickname "+str(i)+" contains misaligned terminator!")
            else:
                try:
                    name += USABLE_CHARS[c]
                except:
                    print("ERROR: Nickname "+str(i)+" cannot contain char: "+hex(c) + " ("+chr(c)+")")
                    name += chr(c)
        nicknames.append(name)
    # Validate Friend Code IDs
    for i in range(16):
        f.read(4)
        fc_word = struct.unpack('<i', f.read(4))[0]
        f.read(4)
        if (fc_word <= 0):
            print("ERROR: Friend code word " + str(i) + " must be a positive signed int: " + f"0x{fc_word:08x}")
        # Actually turn the words into friend codes first!
        friend_codes.append(create_friend_code(fc_word))
    # For debugging, checks the email block in the primary. Not usually useful unless testing with AR
    '''
    f.read(16)
    # Validate Initial Email
    email_in = f.read(54).decode()
    terminated = False
    for c in email_in:
        if c == '\0':
            terminated = True
            continue
        if terminated:
            print("ERROR: Email contains terminator before non-null char: " + hex(ord(c)) + " ("+c+")")
        else:
            if(EMAIL_ALPHABET.find(c) == -1):
                print("ERROR: Email cannot contain char: " + hex(ord(c)) + " ("+c+")")
            email += c
    '''

    for i in range(16):
        print("Friend " +str(i)+":"+"\t"+friend_codes[i]+"\t  "+'\"'+nicknames[i]+ "\"\t(Length: "+str(len(nicknames[i]))+")")

with open("bACE64_secondary.bin", "rb") as f:
    out = custom_b64encode(f.read(40)).replace(b"=",b"_").decode()
    print("Initial Email: ")
    print('\t',out[0:6],out[6:12],out[12:18])
    print('\t',out[18:24],out[24:30],out[30:36])
    print('\t',out[36:42],out[42:48],out[48:54])

with open("bACE64_tertiary.bin", "rb") as f:
    out = []
    i = 0
    while(True):
        out.append(custom_b64encode(f.read(40)).replace(b"=",b"_").decode())
        if len(out[i]) == 0:
            out.pop(i)
            break
        i += 1
    out[-1] += "."
    len_out = len(out)
    i = 0
    for email in out:
        if len(email) > 0:
            print("Keyboard Input " + str(i) + ":")
            print('\t',email[0:6],email[6:12],email[12:18])
            print('\t',email[18:24],email[24:30],email[30:36])
            print('\t',email[36:42],email[42:48],email[48:54])
            i += 1
