# Prácticas de Laboratorio y Catálogo de Ejemplos Base

Este capítulo se divide en dos partes:

- **Parte A:** Recorrido paso a paso (*walkthrough*) de la práctica inicial propia **`practicas/01_blink`**, incluyendo dictamen eléctrico verificado de sus pines contra el esquemático `3713`, un *testbench* auto-verificable en Verilog-2001 probado con `iverilog`/`vvp` y guía de compilación/carga con OSS CAD Suite.
- **Parte B:** Catálogo técnico de las **15 carpetas de ejemplos oficiales** del repositorio, cruzando sus archivos `.cst`, `.gprj`, requerimientos de hardware y advertencias operativas.

---

## Parte A — Walkthrough de `practicas/01_blink`

### A.1 Objetivo y Arquitectura del Circuito

`practicas/01_blink` divide el reloj maestro de **27 MHz** del módulo Core (`H11`) mediante un contador síncrono de 24 bits para alternar un LED de la placa Dock cada **~0.5 s** (`13 500 000` ciclos por semiciclo, frecuencia visual de parpadeo = **1 Hz**) con **lógica activa en bajo** en el reinicio y en la salida del LED (`0` = encendido, `1` = apagado) `[practicas/01_blink/README.md | Líneas 1-15 | Origen: Local]`.

```mermaid
flowchart LR
    subgraph ENT["Entradas Core / Dock"]
        direction TB
        CLK["Reloj Core<br/>27 MHz · Pin H11"]
        RST["Reset rst_n (activo bajo)<br/>S0 · Pin T10 (BANK3, 3.3V)"]
    end

    subgraph FPGA["Lógica Interna FPGA — src/blink.v"]
        direction LR
        CNT["Contador síncrono<br/>24 bits (0 .. 13_499_999)"]
        CMP{"== 13_499_999<br/>(~0.5 s)"}
        TGL["Flip-Flop Toggle<br/>reg led (salida)"]
        CNT --> CMP
        CMP -- "habilita" --> TGL
    end

    subgraph HW["Etapa Física en Dock (BANK3)"]
        direction TB
        VCC["+3V3"]
        LED["LED4 (serigrafía 0)<br/>0 = ON · 1 = OFF"]
        R79["R79 · 510 Ω"]
        PIN["Pin C13 (DONE / GPIO)"]
        VCC --> LED --> R79 --> PIN
    end

    CLK --> CNT
    CLK --> TGL
    RST -- "negedge: cnt=0, led=1" --> CNT
    RST -. "negedge: led=1" .-> TGL
    TGL --> PIN

    classDef ioStyle fill:#FFFFFF,stroke:#6C1D45,color:#2D2D2D,stroke-width:1.4px;
    classDef fpgaStyle fill:#F3E8EE,stroke:#6C1D45,color:#4A102E,stroke-width:1.6px;
    classDef pwrStyle fill:#6C1D45,stroke:#4A102E,color:#FFFFFF,stroke-width:1.5px;
    class CLK,RST,PIN,R79,LED ioStyle;
    class CNT,CMP,TGL fpgaStyle;
    class VCC pwrStyle;
    style ENT fill:#FAF6F8,stroke:#6C1D45,stroke-width:1.5px,color:#4A102E
    style FPGA fill:#FAF6F8,stroke:#6C1D45,stroke-width:1.8px,color:#4A102E
    style HW fill:#F5F6F8,stroke:#2D2D2D,stroke-width:1.4px,color:#2D2D2D
```

### A.2 Código Fuente Comentado (`src/blink.v`)

Archivo original: [`practicas/01_blink/src/blink.v`](file:///Users/atenas/Documents/ProyectosGowin/TangPrimer-20K-example/practicas/01_blink/src/blink.v)

```verilog
module blink (
    input  wire clk,   // Reloj de 27 MHz (módulo Core)
    input  wire rst_n, // Botón de reinicio activo en bajo
    output reg  led    // LED indicador en la Dock
);

    // 27,000,000 Hz / 2 = 13,500,000 ciclos (~0.5 s)
    localparam integer MAX_COUNT = 24'd13_500_000;

    reg [23:0] counter;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            counter <= 24'd0;
            led     <= 1'b1; // Apagado (activo en bajo)
        end else if (counter == MAX_COUNT - 1) begin
            counter <= 24'd0;
            led     <= ~led;
        end else begin
            counter <= counter + 24'd1;
        end
    end

endmodule
```

- **Libre de *latches* y determinista:** El único bloque es secuencial (`posedge clk or negedge rst_n`) con condición explícita de reinicio asíncrono activo en bajo que fuerza `counter <= 24'd0` y `led <= 1'b1` (LED apagado).
- **Verificación de ancho de bus:** $2^{24} = 16\,777\,216 > 13\,500\,000$, por lo que `[23:0]` alcanza exactamente sin desbordamiento.
- **Nota para simulación rápida:** `MAX_COUNT` está declarado como `localparam` (no sobrescribible desde un testbench en Verilog-2001). Para parametrizarlo sin alterar la lógica de síntesis, puede cambiarse a `parameter integer MAX_COUNT = 24'd13_500_000;`.

### A.3 Restricciones Físicas (`blink_dock.cst`) y Dictamen Técnico Verificado

Archivo actualizado (`D-02` resuelto): [`practicas/01_blink/blink_dock.cst`](file:///Users/atenas/Documents/ProyectosGowin/TangPrimer-20K-example/practicas/01_blink/blink_dock.cst)

```tcl
IO_LOC "clk" H11;
IO_PORT "clk" IO_TYPE=LVCMOS33 PULL_MODE=UP;

// Botón S0 en BANK3 (VCCIO = +3V3). Reasignado desde T3 (BANK4, 1.5 V) para resolver D-02.
IO_LOC "rst_n" T10;
IO_PORT "rst_n" IO_TYPE=LVCMOS33 PULL_MODE=UP;

// LED4 (serigrafía "0") en BANK3 (3.3 V), lógica activa en bajo.
// C13 es pin de propósito dual DONE: en Gowin EDA habilitar como GPIO regular
// (Project > Configuration > Dual Purpose Pin) para evitar el error PR2017.
IO_LOC "led" C13;
IO_PORT "led" IO_TYPE=LVCMOS33 DRIVE=8;
```

Al cruzar línea por línea contra **`Tang_Primer_20K_Dock-3713_Schematics.pdf`** y **`UG289`**, se emite el siguiente dictamen técnico actualizado:

| Señal | Pin | Banco en `3713` | `VCCIO` Real | Declaración en `blink_dock.cst` | Dictamen Verificado |
| :--- | :---: | :---: | :---: | :--- | :--- |
| **`clk`** | **`H11`** | Interno Core *(no sale por SODIMM)* | `3.3 V` *(nota: `Cam2HDMI` usa `2.5 V`)* | `LVCMOS33 PULL_MODE=UP` | **Correcto.** Coincide con `README.md` y 18/20 `.cst` oficiales (`D-03`). Sugerencia menor: `PULL_MODE=NONE` para oscilador CMOS activo. |
| **`rst_n`** | **`T10`** | **`BANK3`** (`3/IOR35B`, `Silicone Key_1` / `FPGA_RST`) | **`3.3 V`** (`R86` 10 kΩ → **`+3V3`**) | `LVCMOS33 PULL_MODE=UP` | **✅ Correcto — Hallazgo `D-02` resuelto.** Reasignado desde `T3` (`BANK4`, `1.5 V`) al botón estándar `S0` (**`T10`**) en **`BANK3` (`+3V3`)** `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]`. |
| **`led`** | **`C13`** | **`BANK3`** (`3/IOR32B`, `C13_IOR32B_DONE`) | **`3.3 V`** (`LED4` + `R79` 510 Ω → **`+3V3`**) | `LVCMOS33 DRIVE=8` | **Correcto (activo en bajo)** `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]`. **Advertencia:** `C13` es pin dual-purpose **`DONE`**; en Gowin EDA habilitar `DONE` como GPIO regular para evitar **`PR2017`** (`D-06`). |

> [!NOTE]
> **Trazabilidad histórica de la corrección (`D-02` resuelto en `01_blink`):** La versión inicial de `practicas/01_blink/blink_dock.cst` declaraba `rst_n` en **`T3`** con `IO_TYPE=LVCMOS33`, lo cual generaba incompatibilidad eléctrica porque `T3` (`S1`) reside en **`BANK4` (`VCCIO = +1V5` fijo por DDR3)**. El archivo ya fue corregido reasignando `rst_n` a **`T10`** (`S0`, `BANK3`, `3.3 V`, alineado con `README.md`, `HDMI`, `Cam2HDMI`, `Cam2lcd` y `Ethernet`). Si en otra práctica deseas usar `S1` (`T3`), declara explícitamente `IO_TYPE=LVCMOS15 PULL_MODE=NONE`.

### A.4 Flujo Automatizado (`Makefile`)

Archivo original: [`practicas/01_blink/Makefile`](file:///Users/atenas/Documents/ProyectosGowin/TangPrimer-20K-example/practicas/01_blink/Makefile)

```makefile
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
```

### A.5 Testbench Auto-Verificable Recomendado (`tb_blink.v`)

El siguiente *testbench* en **Verilog-2001** (no guardado dentro de `practicas/01_blink/` para preservar los archivos originales del estudiante) fue **compilado y simulado con `iverilog -g2001 -Wall` y `vvp`** obteniendo **0 advertencias y 0 errores** (`=== SIMULACION EXITOSA: 0 errores ===`). Dado que `blink.v` usa `localparam`, el *testbench* instancia una versión parametrizable `blink_dut` con `MAX_COUNT = 10` para validar el comportamiento en microsegundos; si deseas enlazarlo directamente contra `src/blink.v`, cambia `localparam` por `parameter` en la línea 8 de `src/blink.v`.

```verilog
`timescale 1ns/1ps

module tb_blink;
    localparam integer TB_MAX_COUNT = 10;
    localparam integer CLK_PERIOD   = 37; // ~27 MHz (periodo exacto 37.037 ns)

    reg  clk;
    reg  rst_n;
    wire led;

    integer errores;
    integer i;

    blink_dut #(
        .MAX_COUNT(TB_MAX_COUNT)
    ) dut (
        .clk   (clk),
        .rst_n (rst_n),
        .led   (led)
    );

    initial clk = 1'b0;
    always #(CLK_PERIOD/2.0) clk = ~clk;

    task verificar_led;
        input expected;
        input [319:0] etiqueta;
        begin
            if (led !== expected) begin
                $display("[FAIL] t=%0t %0s | esperado=%b obtenido=%b", $time, etiqueta, expected, led);
                errores = errores + 1;
            end else begin
                $display("[PASS] t=%0t %0s | led=%b", $time, etiqueta, led);
            end
        end
    endtask

    initial begin
        $dumpfile("tb_blink.vcd");
        $dumpvars(0, tb_blink);

        errores = 0;
        rst_n   = 1'b0;

        #10;
        verificar_led(1'b1, "Reset asincrono inicial");

        repeat (2) @(posedge clk);
        #1;
        verificar_led(1'b1, "Reset sostenido 2 ciclos");

        rst_n = 1'b1;
        for (i = 0; i < TB_MAX_COUNT - 1; i = i + 1) begin
            @(posedge clk);
            #1;
            if (led !== 1'b1) begin
                $display("[FAIL] t=%0t Conmutacion prematura en ciclo %0d | led=%b", $time, i + 1, led);
                errores = errores + 1;
            end
        end

        @(posedge clk);
        #1;
        verificar_led(1'b0, "Primer toggle (encendido)");

        repeat (TB_MAX_COUNT) @(posedge clk);
        #1;
        verificar_led(1'b1, "Segundo toggle (apagado)");

        repeat (3) @(posedge clk);
        rst_n = 1'b0;
        #1;
        verificar_led(1'b1, "Reset asincrono en vuelo");

        rst_n = 1'b1;
        repeat (TB_MAX_COUNT) @(posedge clk);
        #1;
        verificar_led(1'b0, "Toggle tras recuperacion de reset");

        if (errores == 0) begin
            $display("=== SIMULACION EXITOSA: 0 errores ===");
        end else begin
            $display("=== SIMULACION CON ERRORES: %0d fallos ===", errores);
            $fatal;
        end
        $finish;
    end
endmodule

module blink_dut #(
    parameter integer MAX_COUNT = 13_500_000
)(
    input  wire clk,
    input  wire rst_n,
    output reg  led
);
    reg [23:0] counter;

    always @(posedge clk or negedge rst_n) begin
        if (!rst_n) begin
            counter <= 24'd0;
            led     <= 1'b1; // Apagado (activo en bajo)
        end else if (counter == MAX_COUNT - 1) begin
            counter <= 24'd0;
            led     <= ~led;
        end else begin
            counter <= counter + 24'd1;
        end
    end
endmodule
```

### A.6 Ejecución Paso a Paso, Verificación y Troubleshooting

```bash
cd practicas/01_blink

# 1. Verificación sintáctica directa de src/blink.v
iverilog -g2001 -Wall -tnull src/blink.v

# 2. Simulación (asumiendo tb_blink.v creado en sim/)
iverilog -g2001 -Wall -o build/tb_blink.vvp sim/tb_blink.v && vvp build/tb_blink.vvp

# 3. Síntesis, Place & Route y empaquetado a bitstream (.fs)
make all

# 4. Carga rápida en SRAM (volátil) o grabación persistente en Flash SPI externa
make sram
make flash

# 5. Limpieza de temporales
make clean
```

| Prueba / Síntoma | Resultado Esperado / Diagnóstico | Acción Correctiva |
| :--- | :--- | :--- |
| **Compilación `iverilog -g2001 -Wall`** | 0 errores, 0 warnings; `vvp` imprime `=== SIMULACION EXITOSA: 0 errores ===`. | — |
| **LED `0` (`LED4`, `C13`)** | Parpadea a **~1 Hz** (0.5 s encendido, 0.5 s apagado). | Al mantener pulsado `rst_n`, el LED se **apaga** (`1'b1`). |
| **`nextpnr-himbaechel` falla al usar `T3` en otra práctica** | Conflicto de `IO_TYPE` con `BANK4` (`1.5 V`) o `PULL_MODE`. | Si eliges `S1` (`T3`), usa `IO_TYPE=LVCMOS15 PULL_MODE=NONE`; en `practicas/01_blink/blink_dock.cst` ya se corrigió migrando `rst_n` a `T10` (`S0`, `BANK3`, `3.3 V`, `LVCMOS33`). |
| **Error `PR2017` en Gowin EDA** | `C13` es pin dual-purpose `DONE`. | Habilitar `DONE` como GPIO regular en *Project → Configuration → Dual-Purpose Pin*. |
| **`openFPGALoader` no detecta placa** | Permisos USB/udev (Linux), monitor serie ocupando `BL702` (macOS) o falta `WinUSB` en interfaz JTAG (Windows). | Ver Cap. 02, Sección 5. |

---

## Parte B — Catálogo de Ejemplos Oficiales del Repositorio

### B.1 Tabla Panorámica de las 15 Carpetas Oficiales

| # | Carpeta | Periféricos Principales | Dispositivo `.gprj` | `.cst` | `.sdc`/`.ipc`/`.fs` | Flujo Recomendado |
| :-: | :--- | :--- | :---: | :---: | :---: | :--- |
| 1 | **`Lite-bottom_test_project`** | DDR3 + 104 GPIO (`led_o`) + 4 teclas + UART (`115200`) | `GW2A-18C` | 1 | `1 / 2 / 0` | Gowin EDA *(solo placa **Lite**)* |
| 2 | **`DDR-test`** | DDR3 128 MB + UART TX (`M11`, **`115200` bps**) | `GW2A-18C` | 1 | `1 / 2 / 0` | **Gowin EDA** (`DDR3 MI`) |
| 3 | **`SPI_lcd`** | Pantalla SPI 1.14" (`P12/L15/J13/C16/F12/G13`) | `GW2A-18C` | 1 | `0 / 0 / 1` | Gowin EDA / OSS CAD |
| 4 | **`RGB_lcd`** *(4 subproyectos)* | LCD RGB 4.3" (`480×272`) y 5" (`800×480`), RGB565 | `GW2A-18C`* | 4 | `0 / 4 / 4` | Gowin EDA / OSS CAD |
| 5 | **`Cam2lcd`** *(4 subproyectos)* | OV5640 DVP → LCD RGB (`480`/`800`, `DDR3`/`FIFO`) | `GW2A-18C` | 4 | `4 / 18 / 4` | **Gowin EDA** (IPs FIFO/DDR3) |
| 6 | **`Cam2HDMI`** | OV5640 DVP → HDMI 720p + *frame buffer* DDR3 | `GW2A-18C` | 1 | `1 / 8 / 0` | **Gowin EDA** (DDR3 + DVI TX) |
| 7 | **`HDMI`** | Generador de barras DVI TX / TMDS (`G16,H15` etc.) | `GW2A-18C` | 1 | `1 / 2 / 1` | **Gowin EDA** (`dvi_tx.vo`) |
| 8 | **`Ethernet`** | ARP + UDP IPv4 sobre RMII (`RTL8201F`, `192.168.15.14`) | `GW2A-18C` | 1 | `1 / 1 / 1` | Gowin EDA *(SystemVerilog)* |
| 9 | **`USB`** | USB HS Serial (ULPI `USB3317`, basado en LUNA) | `GW2A-18C` | 1 | `1 / 1 / 1` | Gowin EDA |
| 10 | **`UART`** | Transmisión/eco `HELLO` (`M11`/`T13`, **`115200` bps**) | `GW2A-18C` | 1 | `1 / 0 / 0` | Gowin EDA / OSS CAD |
| 11 | **`PT8211`** | Audio estéreo DAC `PT8211-S` + `LPA4809MSF` | **`GW2A-18` (!)** | 1 | `0 / 2 / 1` | Gowin EDA *(ver alerta `D-05`)* |
| 12 | **`WS2812`** | LED RGB direccionable `WS2812B` (`T9`) | `GW2A-18C` | 1 | `1 / 0 / 1` | Gowin EDA / OSS CAD |
| 13 | **`Micarray`** | Matriz LEDs `SK9822` (`P9` CK, `T9` DA) | `GW2A-18C` | 1 | `0 / 0 / 1` | Gowin EDA / OSS CAD |
| 14 | **`Litex`** | SoC LiteX (DDR3, UART, 6 LEDs, 5 botones `btn_n`) | `GW2A-18C` | 1 | `1 / 0 / 1` | LiteX / OSS CAD / Gowin |
| 15 | **`rocket`** | RISC-V `rv32ic` Rocket-chip (`'A'` por UART **`115200`**) | *(solo `.fs`)* | 0 | `0 / 0 / 1` | Solo carga `.fs` *(placa Lite)* |

*\*Ver nota `D-05`: `RGB_lcd/rgb_lcd_5inch_colorbar/src/rgb_lcd.cst` conserva `//Device: GW2A-18` en cabecera de comentario aunque su `.gprj` sí apunta a `GW2A-18C`.*

---

### B.2 Fichas Técnicas Breves

#### 1. `Lite-bottom_test_project`
- **Objetivo:** Prueba de fábrica de la tarjeta portadora **Lite-bottom** (DDR3 + conmutación de 104 GPIO utilizables).
- **Archivos:** `Lite-bottom_test_project/test_board/bottom_board_test.gprj` y `src/ddr3.cst` (162 señales).
- **Pines críticos:** `rst_n[0]=T10`, `rst_n[1]=T2`, `user_key[1..4]=T3/T4/E8/E9` (`LVCMOS15`), `uart_txp=M11` (`115200` baudios).
- **Notas operativas:** Habilita `DONE`, `MSPI`, `READY` y `SSPI` como GPIO en `impl/bottom_board_test_process_config.json` para evitar **`PR2017`** (`D-06`). **Falta `IO_LOC` en `led_o[31]` (`D-04`)**; no usar como `.cst` base de la **Dock** (`D-12`).

#### 2. `DDR-test`
- **Objetivo:** Prueba de llenado/lectura LFSR sobre DDR3 (~12 MB/s; ~11 s por etapa para 1 Gbit, ~22 s para 2 Gbit) con reinicio automático cada 100 s.
- **Archivos:** `DDR-test/LicheeTang20K_DDR_Test/ddr3_ref_design.gprj` y `src/ddr3.cst` (Gowin `1.9.8.05`, incluye `ddr_addr[13]` = `C8`).
- **Pines críticos:** Bus completo DDR3 (`BANK4/5/6`, `SSTL15`/`SSTL15D`, `VREF=INTERNAL`) y `uart_txp=M11`.
- **Notas operativas:** Abrir consola serie a **`115200` 8N1**. Requiere **Gowin EDA** porque el IP controlador DDR3 es propietario `[DDR-test/README.md | Líneas 1-38 | Origen: Local]`.

#### 3. `SPI_lcd`
- **Objetivo:** Controlador para pantalla LCD SPI de **1.14"**.
- **Archivos:** `SPI_lcd/spi_lcd/lcd114_test.gprj`, `src/lcd114_test.cst` y bitstream `.fs` precompilado.
- **Pines críticos:** `lcd_bl=P12` (`D-08`), `lcd_data=L15`, `lcd_rs=J13`, `lcd_cs=C16`, `lcd_clk=F12`, `lcd_resetn=G13`.
- **Notas operativas:** `lcd114_test.cst` omite `IO_TYPE` (`D-10`); añadir `IO_TYPE=LVCMOS33` si se porta a OSS CAD.

#### 4. `RGB_lcd` (4 subproyectos)
- **Objetivo:** Generación de barras de color (*colorbar*) para pantallas RGB 4.3" (`480×272`) y 5" (`800×480`).
- **Subproyectos:**
  1. `480x272_4.3inch_lcd/lcd_test.gprj` (`src/lcd.cst`)
  2. `800x480_5inch_lcd/lcd_test.gprj` (`src/lcd.cst`)
  3. `rgb_lcd_4.3inch_colorbar/rgb_lcd_4.3inch_colorbar.gprj` (`src/lcd.cst`)
  4. `rgb_lcd_5inch_colorbar/rgb_lcd.gprj` (`src/rgb_lcd.cst` — **único que incluye `lcd_bl=E10`**, usa `lcd_clk/lcd_hsync/lcd_vsync` y omite `IO_TYPE` (`D-10`)).
- **Pines críticos:** Bus RGB565 de 16 bits + `R9` (`FASTRD` — vigilar `PR2017`), `A15`, `D14`, `E15`.

#### 5. `Cam2lcd` (4 subproyectos)
- **Objetivo:** Captura de cámara **OV5640** hacia LCD RGB (combinando resolución `480×272` o `800×480` con almacenamiento **`DDR3`** o **`FIFO`**).
- **Subproyectos:** `OV5640_LCD480_DDR3`, `OV5640_LCD800_DDR3`, `OV5640_LCD480_FIFO` y `OV5640_LCD800_FIFO` (cada uno con `top.gprj`, `src/top.cst`, `.sdc` y `.fs`).
- **Pines críticos:** `cmos_*` (declarados `LVCMOS33`), `lcd_*`, `rst_n=T10`, `state_led` (`L16/L14/N14/N16` en variantes DDR3).
- **Notas operativas:** **Tras grabar el `.fs`, presionar el botón `S0` (`T10`) para reiniciar la FPGA y obtener imagen correcta** `[README.md | Cam2lcd | Origen: Local]`.

#### 6. `Cam2HDMI`
- **Objetivo:** Captura de cámara **OV5640** con *frame buffer* **DDR3** y salida **HDMI 720p**.
- **Archivos:** `Cam2HDMI/OV5640_HDMI720P_DDR3/OV5640_HDMI720P.gprj`, `src/OV5640_HDMI720P.cst` (8 `.ipc`, 1 `.sdc`, sin `.fs`).
- **Pines críticos:** `cmos_*`, `tmds_*`, `hdmi_hpd=J11`, `state_led[0..5]`, `rst_n=T10` (`S0`).
- **Notas operativas:** **Único proyecto oficial que declara `LVCMOS25 (BANK_VCCIO=2.5)`** en `clk` (`H11`), 15 pines `cmos_*`, 4 LEDs y `hdmi_hpd` (reflejando el cambio `DOVDD` 3.3 V → 2.5 V de `Rev. 3709`; ver **`D-03`**). Además, tiene **`ddr_addr[13]` (`C8`) comentado (`D-09`)**.

#### 7. `HDMI`
- **Objetivo:** Generación de video HDMI (patrón de prueba DVI TX sin cámara).
- **Archivos:** `HDMI/dk_video.gprj`, `src/dk_video.cst` (Gowin `1.9.8.01`), `src/dvi_tx/dvi_tx.{ipc,vo}`, `src/gowin_rpll/TMDS_rPLL.{ipc,mod}` y `.fs`.
- **Pines críticos:** `I_clk=H11`, `I_rst_n=T10`, `O_tmds_clk_p=G16,H15`, `O_tmds_data_p[0..2]=H14,H16 / J15,K16 / K14,K15`, `O_led[0..3]=L16/L14/N14/N16` (`D-07`).

#### 8. `Ethernet`
- **Objetivo:** Pila **ARP + UDP IPv4** sobre RMII en SystemVerilog (PHY `RTL8201F-VB-CG`, IP fija FPGA **`192.168.15.14`**, script de prueba `udp_test.py` esperando host en `192.168.15.15`).
- **Archivos:** `Ethernet/verilog_UDP/udp_18k/udp_18k.gprj`, `src/ddr_18k.cst` (nombre heredado, no usa DDR3 — `D-11`), `.sdc`, `.ipc` y `.fs`.
- **Pines críticos:** `phyrst=F10`, `netrmii_mdc=F14`, `netrmii_mdio=F16` (`OPEN_DRAIN=ON`), `netrmii_clk50m=A9` (`D-08`).

#### 9. `USB`
- **Objetivo:** Dispositivo serie USB 2.0 High-Speed (eco de terminal sobre puerto **USB-OTG** `J8`) basado en LUNA y `USB3317`.
- **Archivos:** `USB/usb_serial/usb_example.gprj`, `src/usb_example.cst`, `.sdc`, `.ipc` y `.fs`.
- **Pines críticos:** 12 líneas ULPI (`T15`, `G11..R12`, `K11..K13`, `ulpi_rst=F10` — `D-08`), `rst_n=T3` declarado correctamente como **`LVCMOS15`**.
- **Notas operativas:** Conectar el cable al puerto **`USB-OTG` (`J8`)** (no al puerto `USB-JTAG` `J1`) y verificar `SW2` en posición **`DEVICE`**.

#### 10. `UART`
- **Objetivo:** Transmisión periódica de `HELLO` y eco por UART (`uart_top.v`, `uart_tx.v`, `uart_rx.v` con `BAUD_RATE = 115200` por defecto).
- **Archivos:** `UART/UART_HELLO/uart.gprj`, `src/uart_Hello.cst` (generado con Gowin `V1.9.12.01`), `.sdc` (sin `.fs`).
- **Pines críticos:** `clk=H11`, `uart_tx=M11`, `uart_rx=T13`, `rst_n=T5` (**¡atención `D-01`/`D-02`!**: `T5` es `SW5` en `BANK4` `1.5 V`, no `LVCMOS33`; conviene reasignarlo a `T10` `LVCMOS33`).
- **Notas operativas:** Terminal serie a **`115200` 8N1** en el puerto COM del puente `BL702`.

#### 11. `PT8211` (Audio Estéreo)
- **Objetivo:** Reproducción de audio estéreo por el DAC **`PT8211-S`** (`U10`) y amplificador `LPA4809MSF` (`U13`).
- **Archivos:** `PT8211/pt8211.gprj`, `src/pinmap.cst`, `src/gowin_rpll/gowin_rpll.{ipc,mod}` (`27 → 6 MHz`), `src/gowin_clkdiv/gowin_clkdiv.{ipc,mod}` (`÷4`) y `.fs`.
- **Pines críticos:** `PA_EN=R16`, `HP_DIN=P15`, `HP_WS=P16`, `HP_BCK=N15`, `led=L16`, `rst_n=T3`.

> [!WARNING]
> **Dos alertas obligatorias en `PT8211`:**
> 1. **Volumen alto:** El `README.md` advierte literalmente *"Be careful of the voice because it's loud"* — **baja el volumen o separa los audífonos** antes de energizar/programar.
> 2. **Dispositivo incorrecto (`D-05`):** **`PT8211/pt8211.gprj`** está configurado para **`GW2A-18` (`gw2a18-002`)** en lugar de **`GW2A-18C` (`gw2a18c-011`)**. Cámbialo a **`GW2A-18C`** antes de recompilar.

#### 12. `WS2812`
- **Objetivo:** Control del LED RGB direccionable **`WS2812B` (`U17`)** integrado en la esquina superior derecha de la Dock.
- **Archivos:** `WS2812/WS2812.gprj`, `src/top.cst`, `.sdc` y `.fs`.
- **Pines críticos:** `clk=H11`, `WS2812=T9` (**compartido con `Micarray` `sk9822_da`**, `D-08`).

#### 13. `Micarray`
- **Objetivo:** Demostración de la matriz de LEDs RGB **`SK9822`** del módulo Micarray (`J15` FPC 10P).
- **Archivos:** `Micarray/SK9822_RGB_LED/SK9822.gprj`, `src/top.cst` y `.fs`.
- **Pines críticos:** `clk=H11`, `sk9822_ck=P9`, `sk9822_da=T9` (`D-08`).

#### 14. `Litex`
- **Objetivo:** SoC generado con **LiteX** para Tang Primer 20K (controlador DDR3, UART, 6 LEDs, 5 botones).
- **Archivos:** `Litex/sipeed_tang_primer_20k/sipeed_tang_primer_20k.gprj`, `src/sipeed_tang_primer_20k.cst`, `.sdc` y `.fs`.
- **Pines críticos:** `clk27=H11`, `serial_tx=M11`, `serial_rx=T13`, `btn_n0=T10` (`LVCMOS33`), **`btn_n1..n4=T3/T2/D7/C7` (`LVCMOS15`)**, `led0..5=L16,L14,N14,N16,A13,C13` (`D-07`), DDR3 completo (`ddram_a[13]=C8`). Referencia muy limpia de los `IO_TYPE` reales de **`BANK4`**.

#### 15. `rocket`
- **Objetivo:** Núcleo RISC-V **`rv32ic` Rocket-chip** que transmite continuamente el carácter `'A'` por UART.
- **Archivos:** Solo `rocket/README.md` y el bitstream **`openrigil-uart-wrapper-reset.fs`** (sin `.gprj` ni `.cst`).
- **Pines y operación:** Compilado para tarjeta **Lite** (`clock=H11`, `nreset=T10`, `uart_0_txd=M11`, **`115200` baudios**; requiere FT2232/analizador lógico si no responde con el depurador RV).
- **Requisito de compilación reportado:** Si regeneras el PnR con Gowin EDA, ten en cuenta el pico de memoria documentado de **`39 725 MB` RAM** (`D-12`) y evita nombrar módulos propios como `ALU` en `yosys` `[rocket/README.md | Líneas 1-50 | Origen: Local]`.
