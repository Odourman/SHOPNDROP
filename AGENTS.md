# SHOP 'N DROP! development

- The target is standard Atari 2600 NTSC, 16,384-byte F6 without cartridge RAM.
- Preserve the checkout loop, whole-cart spill, and negative paid total.
- Run the native DASM build and emulator tests on the exact candidate before marking a change verified.
- Keep controller-only and fixture-driven evidence explicit. Developer tests are part of ROM development.
- Production changes are developed on a branch. Main integration and commercial release are separate.
