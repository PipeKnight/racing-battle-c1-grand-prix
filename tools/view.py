"""The width of the game's 3D view, 4:3 or 16:9.

Three places of the game's code load 0.75, the height of a 4:3 picture divided by its width: for the view, for what is mirrored in the cars and for the
rear mirror. With 0.5625 the picture holds a third more at the sides and has the right shape on a 16:9 screen. The places come from the 16:9 patch by val and
igorciz777 in https://github.com/PCSX2/pcsx2_patches (SLPM-65897_1C087362.pnach).

The code is translated once, so the translation holds both numbers (numbers(), for --toggles of the translator) and takes the one that stands in the game's
memory at that place. The runner keeps writing the one of the format that is shown (lines(), for its --patches), so F1 can switch it at any time.
"""
PLACES = {0x167318: 0x3C04, 0x16783C: 0x3C03, 0x167A58: 0x3C04}  # address of the instruction (lui): its upper half, the register
NARROW, WIDE = 0x3F40, 0x3F10  # upper halves of the numbers 0.75 and 0.5625; the lower half of the instruction


def numbers():
    """ADDRESS WORD CONDITION VALUE (hexadecimal): the translation runs WORD while the 16 bits at CONDITION are VALUE, else the instruction of the disc."""
    return "".join(f"{place:X} {register:04X}{WIDE:04X} {place:X} {WIDE:X}\n" for place, register in PLACES.items())


def lines():
    """PLACE ADDRESS BYTES VALUE: place 3 is written before every picture while it is shown at 4:3, place 4 while it is shown at 16:9."""
    return "".join(f"{when} {place:x} 2 {value:x}\n" for when, value in ((3, NARROW), (4, WIDE)) for place in PLACES)
