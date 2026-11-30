import hashlib
import json
import re
import sys
from pathlib import Path

rom = Path(sys.argv[1]).read_bytes()
assert len(rom) == 16384, len(rom)
symbols = dict(re.findall(r"^(\w+)\s+([0-9a-f]{4})\s", Path(sys.argv[2]).read_text(), re.M))
banks = [rom[start:start + 4096] for start in range(0, len(rom), 4096)]
assert len(set(banks)) == 4
assert all(bank[0xffc:] == bytes.fromhex("b0 ff b0 ff") for bank in banks)
assert all(bank[0xfb0:] == banks[0][0xfb0:] for bank in banks)
assert banks[0][0xfb0:0xfb3] == bytes.fromhex("2c f6 ff")
assert all(banks[0][entry:entry + 3] == bytes((0x2c, hotspot, 0xff))
           for entry, hotspot in zip((0xfc0, 0xfc6, 0xfcc, 0xfd2, 0xfd6),
                                     (0xf6, 0xf7, 0xf9, 0xf8, 0xf8)))
ends = [int(symbols[name + "End"], 16) - 0xf000 for name in ("Logic", "Hud", "Video", "Sound")]
print(json.dumps({
    "mapper": "F6",
    "sha256": hashlib.sha256(rom).hexdigest(),
    "banks": [{"bank": i, "program_bytes": end, "before_gate_free": 0xfb0 - end,
               "sha256": hashlib.sha256(banks[i]).hexdigest()} for i, end in enumerate(ends)],
    "ram_bytes": int(symbols["RamEnd"], 16) - 0x80,
}, indent=2))
