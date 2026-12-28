TOP       = blink
DEVICE    = GW2A-LV18PG256C8/I7
FAMILY    = GW2A-18C
BOARD     = tangprimer20k
CST       = blink_dock.cst
SRC       = src/$(TOP).v
BUILD_DIR = build

.PHONY: all synth pnr pack flash sram clean

all: pack

$(BUILD_DIR):
	mkdir -p $(BUILD_DIR)

synth: $(BUILD_DIR)
	yosys -p "read_verilog $(SRC); synth_gowin -top $(TOP) -json $(BUILD_DIR)/$(TOP).json"

pnr: synth
	nextpnr-himbaechel \
		--json $(BUILD_DIR)/$(TOP).json \
		--write $(BUILD_DIR)/$(TOP)_pnr.json \
		--device $(DEVICE) \
		--vopt family=$(FAMILY) \
		--vopt cst=$(CST)

pack: pnr
	gowin_pack -d $(FAMILY) -o $(BUILD_DIR)/$(TOP).fs $(BUILD_DIR)/$(TOP)_pnr.json

sram: pack
	openFPGALoader -b $(BOARD) $(BUILD_DIR)/$(TOP).fs

flash: pack
	openFPGALoader -b $(BOARD) -f $(BUILD_DIR)/$(TOP).fs

clean:
	rm -rf $(BUILD_DIR)/*.json $(BUILD_DIR)/*.fs $(BUILD_DIR)/*.vvp $(BUILD_DIR)/*.vcd
