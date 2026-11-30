"""Produce original 3×5 display glyphs and unrolled Atari PF composition."""

GLYPHS = {
    "0": "75757", "1": "26227", "2": "71747", "3": "71717", "4": "55711",
    "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717",
    " ": "00000", "-": "00700", "$": "36763", "!": "22202", "'": "22000",
    "A": "25755", "D": "65556", "E": "74647", "F": "74644", "G": "74557", "H": "55755",
    "I": "72227", "L": "44447", "M": "57755", "N": "57775", "O": "75557",
    "P": "75744", "R": "65755", "S": "74617", "V": "55552", ">": "42124",
}
GLYPHS["0"] = "75557"


def byte(values):
    print("    .byte " + ",".join(str(value) for value in values))


index = {char: i * 8 for i, char in enumerate(GLYPHS)}
for char in " HISL-$":
    label = {" ": "SPACE", "-": "MINUS", "$": "DOLLAR"}.get(char, char)
    print(f"C_{label} = {index[char]}")

for name, lines in (
    ("TitleLine", (" SHOP 'N  ", "DROP! FIRE")),
    ("OverLine", ("GAME OVER ",)),
):
    print(name)
    for line in lines:
        assert len(line) == 10
        byte(index[char] for char in line)

for name, divisor in (("Tens", 10), ("Ones", 1)):
    print(name)
    byte((number // divisor) % 10 * 8 for number in range(76))

for name, offset in (("TextMasksTop", 0), ("TextMasksBottom", 30)):
    print(name)
    for row in range(5):
        for half in (0, 1):
            components = ((("FL", 0),), (("FH", 1), ("FN", 2)), (("FR", 3), ("FL", 4)))
            for slot, parts in enumerate(components):
                for part, (font, column) in enumerate(parts):
                    print(f"    ldx glyph+{5 * half + column}")
                    print(f"    lda {font}+{row},x")
                    if part:
                        print("    ora hudPair")
                    elif len(parts) == 2:
                        print("    sta hudPair")
                print(f"    sta hud+{offset + 15 * half + 5 * slot + row}")
    print("    rts")

for label in ("FN", "FH", "FR", "FL"):
    print(label)
    for pattern in GLYPHS.values():
        values = [int(value) << 1 for value in pattern] + [0, 0, 0]
        if label in ("FR", "FL"):
            values = [int(f"{value:04b}"[::-1], 2) for value in values]
        if label in ("FH", "FL"):
            values = [value << 4 for value in values]
        byte(values)
