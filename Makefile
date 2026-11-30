DASM ?= dasm
OUT ?= build
ROM = $(OUT)/SHOPNDROP_NTSC.bin
PARTS = $(wildcard src/*.asm)

.PHONY: all clean check
all: $(ROM)

$(OUT)/art.inc: tools/art.py
	mkdir -p $(OUT)
	python3 tools/art.py > $@

$(ROM): $(PARTS) $(OUT)/art.inc
	$(DASM) src/shop.asm -Isrc -I$(OUT) -f3 -o$@ -l$(OUT)/SHOPNDROP.lst -s$(OUT)/SHOPNDROP.sym > $(OUT)/dasm.log || { cat $(OUT)/dasm.log; exit 1; }
	python3 tools/check_rom.py $@ $(OUT)/SHOPNDROP.sym > $(OUT)/banks.json

check: all
	$(MAKE) OUT=$(OUT)/rebuild DASM=$(DASM) all
	cmp $(ROM) $(OUT)/rebuild/SHOPNDROP_NTSC.bin
	sha256sum $(ROM)

clean:
	rm -rf $(OUT)
