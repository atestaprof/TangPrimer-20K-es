# Arquitectura de Hardware, Bancos I/O y Pinout Maestro

Este capítulo documenta la arquitectura física y eléctrica de la tarjeta **Sipeed Tang Primer 20K Dock**, basada en el módulo Core con FPGA **Gowin `GW2A-LV18PG256C8/I7`** (familia Arora `GW2A-18C`). Todas las asignaciones de pines, voltajes de banco (`VCCIO`), polaridades eléctricas y diferencias entre revisiones están cruzadas contra el esquemático oficial **`Tang_Primer_20K_Dock-3713_Schematics.pdf`**, el plano de ensamble **`Tang_Primer_20K_Dock_3709-Assembly.pdf`**, la lista de materiales **`Tang_Primer_20K_Dock_3709_ibom.html`**, las guías oficiales de Gowin (`UG289`, `TN662`, `UG286`, `UG290`, `SUG935`) y los **21 archivos `.cst`** presentes en este repositorio.

> [!IMPORTANT]
> **Criterio de veracidad documental:** Cuando un archivo `.cst` heredado del repositorio contradice al esquemático **`Tang_Primer_20K_Dock-3713_Schematics.pdf`**, prevalece siempre el esquemático eléctrico de la revisión correspondiente. Las discrepancias detectadas se etiquetan explícitamente como **`D-01` a `D-12`** y se consolidan en la **Sección 5**.

---

## 1. Arquitectura del Módulo Core y Diagrama de Bloques de la Dock

### 1.1 Módulo Core (`GW2A-LV18PG256C8/I7`)

La Tang Primer 20K separa la lógica programable de alta densidad en un módulo Core en formato **SODIMM DDR3 de 204 pines** (`SLOT1A` / `SLOT1B` en la placa base Dock) `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]`.

| Subsistema | Especificación Verificada | Referencia |
| :--- | :--- | :--- |
| **FPGA** | Gowin **`GW2A-LV18PG256C8/I7`** (familia **Arora**, dispositivo **`GW2A-18C`**, encapsulado `PBGA256`, grado `C8/I7`) | `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 28 | Origen: Local]` y `.gprj` del repo |
| **Capacidad lógica** | **20 736 LUTs** (arquitectura de 4 entradas, LUT4) y bitstream sin comprimir de hasta **887 KBytes** | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]` |
| **Entradas/Salidas (I/O)** | **207 User I/O máx.** distribuidos en **8 bancos (`BANK0`–`BANK7`)** | `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 12 | Origen: Local]` |
| **Memoria DDR3** | **128 MB** (1 Gbit, bus de 16 bits, 47 señales en `BANK4`/`BANK5`/`BANK6`, `SSTL15` modo 1:4) | `[README.md | Especificaciones | Origen: Local]` y `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 13-14 | Origen: Local]` |
| **Reloj maestro** | Oscilador de **27 MHz** montado en el módulo Core conectado al pin **`H11`** (no sale por el conector SODIMM-204) | `[README.md | Clk pin | Origen: Local]` y `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]` |
| **Flash de configuración** | Flash SPI externa (**Arora `GW2A` no posee Flash embebida**; arranca en modo `MSPI` a `2.5 MHz` por defecto, hasta `125 MHz` con *Fast Read*) | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 26 | Origen: Local]` y `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 67 | Origen: Local]` |
| **Recursos de reloj** | Red global `GCLK` dividida en **4 cuadrantes** (`BL`, `BR`, `TL`, `TR`) con 8 redes `GCLK` por cuadrante; soporta primitivas `rPLL`, `OSC`, `CLKDIV`, `HCLK` | `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 12 | Origen: Local]` y `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 37 | Origen: Local]` |
| **Conector hacia Dock** | **`SLOT1` (SODIMM DDR3 204 pines)**; entrega `+5V`, `+3V3`, `GND` y señales de `BANK0/1/2/3/4/7` | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]` |

> [!NOTE]
> **Transparencia documental sobre recursos internos:** Los manuales indexados localmente confirman explícitamente las **20 736 LUTs** (`UG290`, p. 88), **207 User I/O** (`TN662`, p. 12), **8 bancos I/O** (`UG289`, p. 18), bloques **BSRAM/SSRAM/DSP/rPLL** (`SUG935`, p. 71–72; `SUG284`, p. 3–4; `UG286`, p. 37) y el requisito de 128 MB DDR3 del `README.md`. La hoja de datos `DS102` (conteo exacto de flip-flops, Kbits de BSRAM, multiplicadores 18×18 y número exacto de rPLLs en `GW2A-18`) **no está incluida** en la carpeta `MANUALES_USUARIO/`, por lo que se evita citar cifras no verificadas de memoria y se remite a `DS102` de Gowin Semiconductor.

### 1.2 Diagrama de Bloques de la Placa Base (Tang Primer 20K Dock)

```mermaid
flowchart TB
    subgraph HOST["Interfaz Host / Depuración (Rev. 3713)"]
        direction LR
        USBC["USB-C (J1)<br/>JTAG + UART"] --> BL["BL702C_A0-Q2I (U1)<br/>RN2 (0Ω×4 quitable)"]
        CFG["SW1 BOOT · J16 EN · ANT1"] -.-> BL
    end

    subgraph PWR["Árbol de Alimentación"]
        direction LR
        DC["DC-IN 12V (J13)"] --> BUCK["Buck EUP3458 (U16)<br/>+5V"]
        BUCK --> LDO33["ME6211 (U18)<br/>+3V3"]
        LDO33 --> LDOS["LDOs secundarios<br/>U8 (+1V8) · U14 (+3V0)<br/>U15 (+1V5) · U19 (+2V8*)"]
    end

    subgraph CORE["Módulo Core — SLOT1 (GW2A-18C)"]
        direction LR
        CLK["Oscilador 27 MHz<br/>Pin H11 (interno)"]
        FLASH["Flash SPI<br/>Arranque MSPI"]
        DDR["DDR3 128 MB<br/>BANK4 / BANK5 / BANK6"]
        CLK --- FLASH --- DDR
    end

    subgraph PERIPH["Periféricos en Placa Base Dock (Rev. 3713)"]
        direction LR
        HDMI["HDMI (J3)<br/>TMDS AC · U2/U3<br/>Q1–Q3 · D4/D5"]
        RGB["RGB LCD (J7 FPC40)<br/>TP J4 · LP3320 BL<br/>PMOD J5 / J6"]
        DVP["DVP CAM (J11 FPC24)<br/>U14/U15/U19*<br/>U20/Q4 · PMOD J12"]
        USB["USB HS (J8 USB-C)<br/>USB3317 (U6) 26 MHz<br/>ULPI 12-pin · SW2"]
        ETH["ETH RMII (J9 RJ45)<br/>RTL8201F (U9) 25 MHz<br/>comparte F10/F14/F16"]
        AUD["Audio (Jack J10)<br/>PT8211-S (U10)<br/>LPA4809 (U13) +5V"]
        USR["Interfaz Usuario<br/>5 Keys · SW3 DIP5<br/>6 LEDs · WS2812B<br/>MicArray (J15)"]
    end

    BL -- "JTAG: C6, A6, A7, B8<br/>UART1: M11 TX, T13 RX" --> CORE
    PWR -. "Rieles +5V / +3V3<br/>+1V8 / +1V5 / +2V8*" .-> CORE
    CORE --> HDMI
    CORE --> RGB
    CORE --> DVP
    CORE --> USB
    CORE --> ETH
    CORE --> AUD
    CORE --> USR

    classDef nodeStyle fill:#FFFFFF,stroke:#6C1D45,color:#2D2D2D,stroke-width:1.4px;
    classDef coreNodeStyle fill:#6C1D45,stroke:#4A102E,color:#FFFFFF,stroke-width:1.6px;
    class CLK,FLASH,DDR coreNodeStyle;
    class USBC,BL,CFG,HDMI,RGB,DVP,USB,ETH,AUD,USR,DC,BUCK,LDO33,LDOS nodeStyle;
    style HOST fill:#FAF6F8,stroke:#6C1D45,stroke-width:1.6px,color:#4A102E
    style CORE fill:#F3E8EE,stroke:#6C1D45,stroke-width:2.2px,color:#4A102E
    style PERIPH fill:#FAF6F8,stroke:#6C1D45,stroke-width:1.6px,color:#4A102E
    style PWR fill:#F5F6F8,stroke:#2D2D2D,stroke-width:1.4px,color:#2D2D2D
```

*Nota al pie (`U19`):* **`U19`** figura como **`LN6206P282` (`+2V8`)** en el esquemático `3713` (pág. 8), y como **`LN6206P152`** en el `iBOM Rev. 3709` (ver Sección 1.4 / 5.1).

---

## 2. Arquitectura de Bancos I/O en `GW2A-18` (`UG289` y `TN662`)

La familia **Arora (`GW2A-18`/`GW2A-18C`)** organiza sus pines en **8 bancos independientes (`BANK0`–`BANK7`)**, dos por cada lado del dado `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 18 | Origen: Local]` `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 11 | Origen: Local]`.

### 2.1 Reglas Eléctricas y Estándares Soportados

- **Voltaje único por banco (`VCCIO`):** Cada banco admite **un solo voltaje de alimentación `VCCO`** simultáneo `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 17 | Origen: Local]`. No existen requisitos de secuencia de encendido/apagado entre voltaje de núcleo y `VCCO`; en chips en blanco, los GPIO inician en alta impedancia con *pull-up* débil `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 18 | Origen: Local]`.
- **Estándares soportados:** Buffers de terminación única y diferenciales: **`LVCMOS`**, **`PCI`**, **`LVTTL`**, **`LVDS`**, **`SSTL`** y **`HSTL`** (p. ej., `LVCMOS33`, `LVCMOS25`, `LVCMOS18`, `LVCMOS15`, `SSTL15`, `SSTL15D`, `LVDS25`) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 15 | Origen: Local]`.
- **Referencia `VREF` para `SSTL`/`HSTL`:** Cada banco dispone de una única señal `VREF` (`VCCO/2`), ya sea por un pin externo o mediante el **generador interno** (`VREF=INTERNAL`), nunca ambos a la vez `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 18 | Origen: Local]`.
- **Pares diferenciales verdaderos y emulados:** Cada par GPIO se etiqueta `A` (*True*, `T`) y `B` (*Comp*, `C`). **Todos los bancos** de `GW2A` soportan salida diferencial **LVDS verdadera (`TLVDS`)** y emulada (`ELVDS` con red resistiva externa), mientras que solo **`BANK0` y `BANK1`** incluyen resistencia interna programable de terminación diferencial de **100 Ω** (`DIFF_RESISTOR=100`) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 18-19 | Origen: Local]`.
- **Atributos `.cst` clave (`UG289` §3.5):**
  - `IO_TYPE`: Estándar de nivel eléctrico (`LVCMOS33`, `LVCMOS25`, `LVCMOS15`, `SSTL15`, `SSTL15D`, `LVDS25`, etc.) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 21 | Origen: Local]`.
  - `PULL_MODE`: `UP`, `DOWN`, `KEEPER` (*bus-hold*) o `NONE` (alta impedancia) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 21 | Origen: Local]`.
  - `DRIVE`: Capacidad mínima de corriente en mA (p. ej., `4`, `8`, `12`, `16`, `24`; `3.5` en TMDS) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 21 | Origen: Local]`.
  - `OPEN_DRAIN`: `ON` / `OFF` (usado en `netrmii_mdio` `F16`) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 22 | Origen: Local]`.
  - `SLEW_RATE`: `SLOW` (bajo ruido) o `FAST` (alta velocidad) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 22 | Origen: Local]`.
  - `HYSTERESIS`: `NONE`, `H2L`, `L2H`, `HIGH` (deshabilitada en receptores diferenciales) `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 19 | Origen: Local]` `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 22 | Origen: Local]`.
  - `SINGLE_RESISTOR` / `Diff_RESISTOR`: `OFF` o `100` Ω `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 22 | Origen: Local]`.
- **Pines de propósito dual (*Dual-Purpose Pins*):** En `GW2A-18`, ciertos pines de configuración comparten función con GPIO regulares (`JTAG`, `SSPI`, `MSPI`, `READY`, `DONE`, `RECONFIG_N`, `FASTRD_N`) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 43 | Origen: Local]`. En la Dock se utilizan activamente **`C13` (`DONE`)**, **`A13` (`READY`)**, **`B10` (`RECFG`)** y **`R9` (`FASTRD`)** `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]`.

### 2.2 Tabla Maestra de Bancos I/O y Voltajes `VCCIO` (Dock `3713`)

| Banco | Single-End / Dif. / LVDS (`GW2A-18 PG256`) | Terminación 100 Ω Dif. | `VCCIO` en Dock / Core | Periféricos Conectados (Esquemático `3713`) | Observaciones Críticas |
| :---: | :---: | :---: | :---: | :--- | :--- |
| **`BANK0`** | `29 / 14 / 10` | **Sí** | **3.3 V** *(o **2.5 V** en `Cam2HDMI`)* | HDMI `TXC/TX0/TX1`, HDMI `SDA/SCL`, Ethernet `TXD0/1/TXEN/RXD0/RXER`, USB `DATA0–3`, DVP `D6/D7/PCLK/XCLK/HREF/VSYNC` | Ver conflicto **`D-03`**: `Cam2HDMI` declara `BANK_VCCIO=2.5` para `cmos_*` y `TMDS`, mientras `Ethernet`/`USB`/`Cam2lcd` declaran `3.3 V`. |
| **`BANK1`** | `20 / 10 / 10` | **Sí** | **3.3 V** *(o **2.5 V** en `Cam2HDMI`)* | HDMI `TX2/HPD/CEC`, Audio `PT8211` (`R16/P15/P16/N15`), LEDs `2–5` (`N16/N14/L14/L16`), USB `NXT/DIR/STP`, DVP `D4/D5/RST`, LCD `VSYNC/DE` | `Cam2HDMI` declara `LEDs 2–5` y `hdmi_hpd` en `LVCMOS25` (`VCCIO=2.5`), pero `HDMI`/`Ethernet`/`Litex` usan `LVCMOS33`. |
| **`BANK2`** | `20 / 10 / 7` | No | **3.3 V (FIJO)** | **JTAG BL702** (`C6/A7/A6/B8`), UART (`M11/T13`), USB `CLK/DATA4–7`, DVP `D0–D3` | Nota literal en esquemático: *"`BANK2 VOLTAGE is locked to 3V3(JTAG IO) 3.3V default (Not recommended to change)`"* `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 2 | Origen: Local]`. |
| **`BANK3`** | `29 / 13 / 10` | No | **3.3 V** | Botón **`S0` (`T10`)**, `SW1` (`B10`), LEDs `0–1` (`C13`/`A13`), `WS2812B` (`T9`), MicArray (`P9/T7/R8/P8/T8/L8/P6/T6`), LCD `R0–R4/G3–G4/CLK`, ETH `CRS`, DVP `PWDN` | Contiene pines dual-purpose **`C13` (`DONE`)**, **`A13` (`READY`)**, **`B10` (`RECFG`)** y **`R9` (`FASTRD`)** — ver error **`PR2017`** (`D-06`). |
| **`BANK4`** | `36 / 18 / 12` | No | **1.5 V (FIJO)** | **DDR3** (`SSTL15`), botones **`S1` (`T3`)**, **`S2` (`T2`)**, **`S3` (`D7`)**, **`S4` (`C7`)** y switches **`SW2` (`E9`)**, **`SW3` (`E8`)**, **`SW4` (`T4`)**, **`SW5` (`T5`)** | **¡Crítico!** Todo pin de este banco lleva sufijo **`_1V5`** en `3713` p. 1 y pull-ups a **`+1V5`** en p. 9. Usar **`LVCMOS15`**, nunca `LVCMOS33` (`D-02`). |
| **`BANK5`** | `36 / 18 / 11` | No | **1.5 V (FIJO)** | **DDR3** (`SSTL15`, `SSTL15D`, `VREF=INTERNAL`) en el módulo Core | Reservado internamente en el módulo Core para DDR3 `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 14 | Origen: Local]`. |
| **`BANK6`** | `18 / 9 / 8` | No | **1.5 V (FIJO)** | **DDR3** (`SSTL15`, `SSTL15D`, `VREF=INTERNAL`) en el módulo Core | Reservado internamente en el módulo Core para DDR3 `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 14 | Origen: Local]`. |
| **`BANK7`** | `16 / 7 / 5` | No | **3.3 V** | LCD `G0–G2/G5/B0–B4/HSYNC/BL`, ETH `RXD1` (`C9`), `CLK50M` (`A9`), **`PHY_RST`/`USB_RST` (`F10`)** | *Nota:* La p. 5 de `3713` se titula `"USB 2.0 PHY-IN BANK7"`, pero solo `F10` (`USB_RESET`) reside en `BANK7`; datos y control USB residen en `BANK0/1/2`. |

*Fuentes:* conteo de pines por banco de `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 12 | Origen: Local]`; terminación 100 Ω de `[UG289-1.9.2E_Gowin Programmable IO User Guide.pdf | Página 18 | Origen: Local]`; asignación y sufijos `_1V5` de `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]`.

> [!CAUTION]
> **Alerta crítica de `BANK4` (`+1V5`) y `T3` / `T5`:** En la placa Dock **`3713`**, los botones **`S1–S4`** (`T3`, `T2`, `D7`, `C7`) y los interruptores DIP **`SW2–SW5`** (`E9`, `E8`, `T4`, `T5`) comparten **`BANK4`**, cuya alimentación `VCCIO` está fijada a **1.5 V** por la interfaz DDR3. Declarar `LVCMOS33` en cualquiera de estos pines (como ocurre aún en **`UART/UART_HELLO/src/uart_Hello.cst`** para `T5`) es **eléctricamente incorrecto** respecto al banco real. Usa siempre **`IO_TYPE=LVCMOS15`** (o reasigna `rst_n` a **`T10`** / `S0`, que sí está en `BANK3` a 3.3 V; **nota:** `practicas/01_blink/blink_dock.cst` ya fue corregido migrando `rst_n` de `T3` a `T10`).

---

## 3. Tablas Maestras de Pinout por Periférico

### 3.1 Reloj Maestro, JTAG y Puente USB-UART (`BL702C_A0-Q2I`)

| Señal (Esquemático `3713`) | Pin FPGA | Banco / Sitio | Dirección | `IO_TYPE` Recomendado | `Archivo .cst / Referencia` | Notas / Discrepancias |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| `clk` (oscilador Core 27 MHz) | **`H11`** | Interno Core *(no sale por SODIMM)* | Input | `LVCMOS33` *(o `LVCMOS25` en `Cam2HDMI`)* | Todos los 21 `.cst`, `README.md` | Ver **`D-03`**: `Cam2HDMI` declara `LVCMOS25`; el resto `LVCMOS33`. |
| `BL702_UART1_RX` (`FPGA_TXD`) | **`M11`** | `2/IOR27B` | Output | `LVCMOS33` | `DDR-test`, `UART`, `Litex`, `Lite-bottom`, `rocket` | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1-2 | Origen: Local]`. |
| `BL702_UART1_TX` (`FPGA_RXD`) | **`T13`** | `2/IOR8B` | Input | `LVCMOS33` | `UART`, `Litex`, `README.md` | No existe en `Lite-bottom` (`led_o[98]`). |
| `BL702_JTAG_TDO` | **`C6`** | `2/IOR25A` | Output | `LVCMOS33` *(dedicado)* | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1-2 | Origen: Local]` | Puenteado por `RN2` (0Ω×4). Quitar `RN2` para JTAG externo. |
| `BL702_JTAG_TCK` | **`A7`** | `2/IOR26A` | Input | `LVCMOS33` *(dedicado)* | Ídem | `BANK2` fijado a 3.3 V `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 2 | Origen: Local]`. |
| `BL702_JTAG_TDI` | **`A6`** | `2/IOR26B` | Input | `LVCMOS33` *(dedicado)* | Ídem | Botón `SW1` (`702-BOOT`) actualiza firmware del `BL702`. |
| `BL702_JTAG_TMS` | **`B8`** | `2/IOR25B` | Input | `LVCMOS33` *(dedicado)* | Ídem | Header `J16` (puentear pines 2 y 3) apaga el `BL702`. |

### 3.2 Botones Pulsadores (`S0–S4`), DIP Switch (`SW3`) y LEDs de Usuario (`LED4–LED9`)

#### Botones Pulsadores (todos **activos en bajo**, con condensador antirrebote de `100 nF` y protección ESD `0402ESDA-05N`)

| Serigrafía Dock (`3709-Assembly`) | Designador `3713`/`iBOM` | Red Esquemático `3713` | Pin FPGA | Banco / Sitio | Pull-Up PCB | `IO_TYPE` Real | `Archivo .cst / Referencia` | Discrepancias |
| :---: | :---: | :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **`S0`** | `S1` | `Silicone Key_1` / `FPGA_RST` | **`T10`** | `3/IOR35B` | `R86` 10 kΩ → **`+3V3`** | **`LVCMOS33`** | `Cam2HDMI`, `Cam2lcd`, `Ethernet`, `HDMI`, `Litex` (`btn_n0`), `Lite-bottom` (`rst_n[0]`), `rocket`, **`practicas/01_blink`** | **`D-01`**: Pin recomendado para `rst_n` a 3.3 V (`01_blink` ya migrado aquí; **`D-02` resuelto**). |
| **`S1`** | `S2` | `Silicone Key_2` | **`T3`** | `4/IOB52B`* (`_1V5`) | `R87` 10 kΩ → **`+1V5`** | **`LVCMOS15`** | `Litex` (`btn_n1`), `Lite-bottom` (`user_key[1]`), `USB`, `PT8211` | **`D-01` / `D-02`**: `practicas/01_blink` ya migró `rst_n` a `T10` (`D-02` resuelto en `01_blink`). `PT8211` omite `IO_TYPE`. |
| **`S2`** | `S3` | `Silicone Key_3` | **`T2`** | `4/IOB48B`* (`_1V5`) | `R88` 10 kΩ → **`+1V5`** | **`LVCMOS15`** | `Litex` (`btn_n2`), `Lite-bottom` (`rst_n[1]`) | En `Lite-bottom` no especifica `IO_TYPE`. |
| **`S3`** | `S4` | `Silicone Key_4` | **`D7`** | `4/IOL53B` (`_1V5`) | `R89` 10 kΩ → **`+1V5`** | **`LVCMOS15`** | `Litex` (`btn_n3`) | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]`. |
| **`S4`** | `S5` | `Silicone Key_5` | **`C7`** | `4/IOL40B` (`_1V5`) | `R85` 10 kΩ → **`+1V5`** | **`LVCMOS15`** | `Litex` (`btn_n4`) | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]`. |

*\*Nota sobre simbología `3713` p. 1:* La etiqueta de pin en el símbolo `SLOT1` dice `4/IOB52B/T3` (y `4/IOB48B/T2`, `4/IOB45B/T4`, `4/IOB54B/T5`), mientras que la red eléctrica se llama `T3_IOR52B_1V5`. En ambos casos pertenece a **`BANK4` (1.5 V)**.

#### DIP Switch de 5 Posiciones (`SW3`)

| Posición | Red Esquemático `3713` | Pin FPGA | Banco / Sitio | Red Resistiva (`3713` p. 9) | `IO_TYPE` Real | `Archivo .cst / Referencia` | Discrepancias |
| :---: | :--- | :---: | :---: | :--- | :---: | :--- | :--- |
| **`SW1`** | `B10_IOR31B_RECFG` | **`B10`** | `3/IOR31B` | `R93` **165 Ω** → **`+3V3`** / `R98` **510 Ω** → GND | **`LVCMOS33`** | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]` | Pin dual-purpose **`RECFG`**. Ver diferencia de valores `R93/R98` vs `iBOM 3709` (Sección 5.1). |
| **`SW2`** | `E9_IOL38B_1V5` | **`E9`** | `4/IOL38B` | `R94` 1.5 kΩ → **`+1V5`** / `R99` 13 kΩ → GND | **`LVCMOS15`** | `Lite-bottom` (`user_key[4]`) | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]`. |
| **`SW3`** | `E8_IOL45B_1V5` | **`E8`** | `4/IOL45B` | `R95` 1.5 kΩ → **`+1V5`** / `R100` 13 kΩ → GND | **`LVCMOS15`** | `Lite-bottom` (`user_key[3]`) | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]`. |
| **`SW4`** | `T4_IOR45B_1V5` | **`T4`** | `4/IOB45B` | `R96` 1.5 kΩ → **`+1V5`** / `R101` 13 kΩ → GND | **`LVCMOS15`** | `Lite-bottom` (`user_key[2]`) | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]`. |
| **`SW5`** | `T5_IOR54B_1V5` | **`T5`** | `4/IOB54B` | `R97` 1.5 kΩ → **`+1V5`** / `R102` 13 kΩ → GND | **`LVCMOS15`** | `UART/UART_HELLO` (`rst_n`) | **`D-01` / `D-02`**: `UART_HELLO` usa `T5` como `rst_n` con **`LVCMOS33`**, pero es `SW5` en **`BANK4` (1.5 V)**. |

#### LEDs de Usuario Naranja (6 LEDs — **activos en bajo**, ánodo a `+3V3`, resistor serie `510 Ω`)

| Serigrafía Dock (`3709-Assembly`) | Designador `3713`/`iBOM` | Red `3713` p. 9 | Pin FPGA | Banco / Sitio | Dual-Purpose | `Ethernet` / `Cam2HDMI` | `HDMI` / `Cam2lcd` / `Litex` | Notas (`D-07`) |
| :---: | :---: | :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| **`0`** | `LED4` (`R79`) | `Orange_LED0` | **`C13`** | `3/IOR32B` | **`DONE`** | `led[0]` / `state_led[0]` | `led5` (`Litex`) / `led` (`blink`) | **Activar `DONE` como GPIO** si hay error `PR2017` (`D-06`). |
| **`1`** | `LED5` (`R80`) | `Orange_LED1` | **`A13`** | `3/IOR32A` | **`READY`** | `led[1]` / `state_led[1]` | `led4` (`Litex`) | **Activar `READY` como GPIO** si hay error `PR2017` (`D-06`). |
| **`2`** | `LED7` (`R81`) | `Orange_LED2` | **`N16`** | `1/IOT52A` | — | `led[2]` / `state_led[2]` | `O_led[3]` / `state_led[3]` / `led3` | `Cam2HDMI` declara `LVCMOS25`; otros `LVCMOS33`. |
| **`3`** | `LED6` (`R82`) | `Orange_LED3` | **`N14`** | `1/IOT52B` | — | `led[3]` / `state_led[3]` | `O_led[2]` / `state_led[2]` / `led2` | Ídem. |
| **`4`** | `LED8` (`R83`) | `Orange_LED4` | **`L14`** | `1/IOT34B` | — | `led[4]` / `state_led[4]` | `O_led[1]` / `state_led[1]` / `led1` | Ídem. |
| **`5`** | `LED9` (`R84`) | `Orange_LED5` | **`L16`** | `1/IOT34A` | — | `led[5]` / `state_led[5]` | `O_led[0]` / `led` (`PT8211`) / `led0` | Índice invertido entre proyectos (**`D-07`**). |

*Nota física:* En `[Tang_Primer_20K_Dock_3709-Assembly.pdf | Página 1 | Origen: Local]`, el orden vertical de abajo hacia arriba en el borde derecho es `0 (LED4), 1 (LED5), 2 (LED7), 3 (LED6), 4 (LED8), 5 (LED9)`. Además, `LED1/LED2` pertenecen al `BL702`, `LED3` es `PWR` (`+5V` USB-C) y `LED10` indica salida `+5V` del Buck `DC-IN` `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 2, 5, 9 | Origen: Local]`.

### 3.3 Conectores PMOD (`J5`, `J6`, `J12`, `J14` — `Conn_02x06_Odd_Even`)

Los 4 conectores PMOD de 2×6 pines (2.54 mm, alimentación `+3V3` en pines 1–2 y `GND` en pines 3–4) se **comparten en paralelo** con los buses LCD RGB, Cámara DVP y MicArray `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 4, 8, 9 | Origen: Local]`.

| Conector (Serigrafía `3709`) | Pines Impares (5, 7, 9, 11) | Pines Pares (6, 8, 10, 12) | Bus Compartido |
| :--- | :--- | :--- | :--- |
| **`J5`** (`DISPLAY`) | `RGB_LCD_R0` (**`L9`**), `R2` (**`N9`**), `R4` (**`N6`**), `G1` (**`A11`**) | `RGB_LCD_R1` (**`N8`**), `R3` (**`N7`**), `G0` (**`D11`**), `G2` (**`B11`**) | `J7` FPC40 RGB LCD `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 4 | Origen: Local]` |
| **`J6`** (`DISPLAY`) | `RGB_LCD_B0` (**`B12`**), `B2` (**`B13`**), `B4` (**`B14`**), `VSYNC` (**`D14`**) | `RGB_LCD_B1` (**`C12`**), `B3` (**`A14`**), `HSYNC` (**`A15`**), `DE` (**`E15`**) | `J7` FPC40 RGB LCD `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 4 | Origen: Local]` |
| **`J12`** (`CAM`) | `DVP_D7` (**`J14`**), `D5` (**`M14`**), `D0` (**`T12`**), `D1` (**`T11`**) | `DVP_D6` (**`J16`**), `D4` (**`M15`**), `D3` (**`R11`**), `D2` (**`P11`**) | `J11` FPC24 DVP CAM `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 8 | Origen: Local]` |
| **`J14`** (`GPIO` / MicArray) | `MIC_LED_CLK` (**`P9`**), `DAT1` (**`R8`**), `DAT2` (**`P8`**), `BCK` (**`P6`**) | `MIC_LED_DAT` (**`T9`**), `DAT0` (**`T7`**), `DAT3` (**`T8`**), `WS` (**`L8`**) | `J15` FPC10 MicArray + `U17` (`T9`) `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 9 | Origen: Local]` |

> [!NOTE]
> **Verificación de mapeo `DVP_D4..D7` (`3713` p. 1 vs. p. 8 vs. `.cst`):** El esquemático `3713` p. 1 y el header `J12` (p. 8) coinciden con `Cam2HDMI`, `Cam2lcd` y `README.md`: `J14`=`DVP_D7` (`cmos_db[7]`), `J16`=`DVP_D6` (`cmos_db[6]`), `M14`=`DVP_D5` (`cmos_db[5]`) y `M15`=`DVP_D4` (`cmos_db[4]`). Aun así, revisa siempre la orientación del pin 1 en el header `J12` antes de cablear sensores externos al PMOD `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 8 | Origen: Local]`.

### 3.4 HDMI (`J3` HDMI-A, `P004_HDMI`)

Acoplamiento en AC (`100 nF`) con *pull-ups* de `49.9 Ω` a `HDMI_3V3` (diodo `D4` `1N5819WS`), protección ESD `U2`/`U3` (`RCLAMP0524P`) y `U4` (`SRV05-4`), y trasladores de nivel MOSFET `Q1–Q3` (`2N7002`) para `CEC`, `SDA`, `SCL` `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 3 | Origen: Local]`.

| Señal (`3713` p. 1) | Par FPGA (`P, N`) | Banco / Sitio | Dirección | Atributos en `.cst` | `Archivo .cst / Referencia` | Notas |
| :--- | :---: | :---: | :---: | :--- | :--- | :--- |
| `HDMI_TXC_P/N` | **`G16, H15`** | `0/IOT16A,B` | Output | `DRIVE=3.5 PULL_MODE=NONE` | `HDMI` (`O_tmds_clk_p`), `Cam2HDMI` (`tmds_clk_p`) | `Cam2HDMI` agrega `BANK_VCCIO=2.5` (ver `D-03`). |
| `HDMI_TX0_P/N` | **`H14, H16`** | `0/IOT20A,B` | Output | `DRIVE=3.5 PULL_MODE=NONE` | `HDMI`, `Cam2HDMI` | TMDS Canal 0. |
| `HDMI_TX1_P/N` | **`J15, K16`** | `0/IOT24A,B` | Output | `DRIVE=3.5 PULL_MODE=NONE` | `HDMI`, `Cam2HDMI` | TMDS Canal 1. |
| `HDMI_TX2_P/N` | **`K14, K15`** | `1/IOT30A,B`* | Output | `DRIVE=3.5 PULL_MODE=NONE` | `HDMI`, `Cam2HDMI` | *En `3713` p. 1 aparece como `1/IOT30A,B` y `1/IOT4A,B`. |
| `HDMI_HPD` | **`J11`** | `1/IOT32A` | Input | `LVCMOS25 PULL_MODE=NONE` | `Cam2HDMI` (`hdmi_hpd`) | Divisor `R32`/`R31` + `C33` (`2.2 uF`) en `3713` p. 3. |
| `HDMI_CEC` | **`L12`** | `1/IOT32B` | Inout | — | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 3 | Origen: Local]` | Traslador `Q1` (`2N7002`). |
| `HDMI_SDA` | **`F14`** | `0/IOT9A` | Inout | — | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 3 | Origen: Local]` | **Compartido (`D-08`)** con `DVP_SCL` y `ETH_MDC`. |
| `HDMI_SCL` | **`F16`** | `0/IOT9B` | Inout | — | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 3 | Origen: Local]` | **Compartido (`D-08`)** con `DVP_SDA` y `ETH_MDIO`. |

### 3.5 RGB LCD 40 pines (`J7`, `P006_LCD`) y Touch Panel (`J4`)

Backlight elevado mediante boost **`LP3320`** (`U5`, `I ≈ 20 mA` = `250 mV / R35(13 Ω)`) controlado por `RGB_LCD_BL` (`E10`) `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 4 | Origen: Local]`.

| Señal (`3713` p. 1, 4) | Pin FPGA | Banco / Sitio | `Archivo .cst / Referencia` | Notas / Discrepancias (`D-10`) |
| :--- | :---: | :---: | :--- | :--- |
| `RGB_LCD_R0..R4` | **`L9, N8, N9, N7, N6`** | `3/IOR40B,40A,36B,47B,51A` | `RGB_lcd/*`, `Cam2lcd/*`, `README.md` | RGB565 (R = 5 bits). `LVCMOS33`. |
| `RGB_LCD_G0..G5` | **`D11, A11, B11, P7, R7, D10`** | `7/IOL22A,15A,13A`, `3/IOR49B,49A`, `7/IOL17A` | `RGB_lcd/*`, `Cam2lcd/*`, `README.md` | RGB565 (G = 6 bits). |
| `RGB_LCD_B0..B4` | **`B12, C12, B13, A14, B14`** | `7/IOL7B,7A,8A,8B,2A` | `RGB_lcd/*`, `Cam2lcd/*`, `README.md` | RGB565 (B = 5 bits). |
| `RGB_LCD_CLK` | **`R9`** | `3/IOR35A` (`FASTRD`) | `RGB_lcd/*` (`lcd_dclk`/`lcd_clk`), `Cam2lcd/*` | Pin dual-purpose **`FASTRD`**. |
| `RGB_LCD_HSYNC` | **`A15`** | `7/IOL2B` | `RGB_lcd/*` (`lcd_hs`/`lcd_hsync`), `Cam2lcd/*` | Ver `D-10`. |
| `RGB_LCD_VSYNC` | **`D14`** | `1/IOT44A` | `RGB_lcd/*` (`lcd_vs`/`lcd_vsync`), `Cam2lcd/*` | Ver `D-10`. |
| `RGB_LCD_DE` | **`E15`** | `1/IOT44B` | `RGB_lcd/*`, `Cam2lcd/*` | Data Enable. |
| `RGB_LCD_BL` | **`E10`** | `7/IOL17B` | `RGB_lcd/rgb_lcd_5inch_colorbar` | Omitido en los otros 3 proyectos `RGB_lcd` (`D-10`). |
| `TP_SDA` / `TP_SCL` | **`F14`** / **`F16`** | `0/IOT9A,B` | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 4 | Origen: Local]` | **Compartidos** con HDMI DDC / DVP I2C / ETH MDIO (`D-08`). |
| `TP_INT` / `TP_RST` | **`C11`** / **`A12`** | `7/IOL15B,13B` | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 4 | Origen: Local]` | Conector **`J4`** (FPC 6P 0.5 mm). |

### 3.6 SPI LCD 1.14" (`SPI_lcd/spi_lcd/src/lcd114_test.cst`)

| Señal `.cst` | Pin FPGA | Dirección | `PULL_MODE` / `DRIVE` | `Archivo .cst / Referencia` | Notas |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `lcd_bl` | **`P12`** | Output | `UP` / `8` | `SPI_lcd`, `README.md` | **Compartido (`D-08`)** con `onboard_pin[1]` de `Lite-bottom`. |
| `lcd_data` | **`L15`** | Output | `UP` / `8` | `SPI_lcd`, `README.md` | Sin `IO_TYPE` explícito en `.cst` (`D-10`). |
| `lcd_rs` | **`J13`** | Output | `UP` / `8` | `SPI_lcd`, `README.md` | Data/Command select. |
| `lcd_cs` | **`C16`** | Output | `UP` / `8` | `SPI_lcd`, `README.md` | Chip Select. |
| `lcd_clk` | **`F12`** | Output | `UP` / `8` | `SPI_lcd`, `README.md` | Reloj SPI. |
| `lcd_resetn` | **`G13`** | Output | `UP` / `8` | `SPI_lcd`, `README.md` | Reset activo en bajo. |

### 3.7 Cámara DVP (`J11` FPC 24P, `P008_Carmera`)

Reguladores locales en la Dock (`3713` p. 8): **`U14`** (`LN6206P302`, **`+3V0`** → `AVDD`), **`U15`** (`LN6206P152`, **`+1V5`** → `DVDD`) y **`U19`** (**`LN6206P282`**, **`+2V8`** → `DOVDD` en `3713`; ver discrepancia contra `iBOM 3709` en Sección 5.1). Incluye traductor `U20` para `DVP_XCLK` (`3.3 V ↔ 2.8 V`) y traductor I2C `Q4` (`2N7002KD`, *pull-ups* `R116/R117` 5.1 kΩ a `+2V8`). Nota textual en el plano: **`NOTICE: DOVDD refers to I/O Bank voltage`** `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 8 | Origen: Local]`.

| Señal (`3713` p. 1, 8) | Pin FPGA | Banco / Sitio | Dirección | `Cam2HDMI` `IO_TYPE` | `Cam2lcd` `IO_TYPE` | Discrepancias |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| `cmos_db[0..3]` | **`T12, T11, P11, R11`** | `2/IOR17B,24A,24B,17A` | Input | `LVCMOS25 (VCCIO=2.5)` | `LVCMOS33` | **`D-03`**: `BANK2` fijado a 3.3 V en `3713` p. 2. |
| `cmos_db[4..5]` | **`M15, M14`** | `1/IOT40B,40A` | Input | `LVCMOS25 (VCCIO=2.5)` | `LVCMOS33` | **`D-03`** (`DOVDD` 2.5 V vs 3.3 V). |
| `cmos_db[6..7]` | **`J16, J14`** | `0/IOT22A,22B` | Input | `LVCMOS25 (VCCIO=2.5)` | `LVCMOS33` | **`D-03`**. |
| `cmos_pclk` / `cmos_xclk` | **`F13`** / **`G12`** | `0/IOR7A`* | In / Out | `LVCMOS25 (VCCIO=2.5)` | `LVCMOS33` | *Ambos etiquetados `0/IOR7A` en el símbolo de `3713` p. 1. |
| `cmos_href` / `cmos_vsync` | **`G14`** / **`G15`** | `0/IOT13B,13A` | Input | `LVCMOS25 (VCCIO=2.5)` | `LVCMOS33` | **`D-03`**. |
| `cmos_rst_n` / `cmos_pwdn` | **`L13`** / **`C10`** | `1/IOT38B` / `3/IOR39A` | Output | `LVCMOS25` / **`LVCMOS33`** | `LVCMOS33` | `cmos_pwdn` permanece `LVCMOS33` incluso en `Cam2HDMI`. |
| `cmos_scl` / `cmos_sda` | **`F14`** / **`F16`** | `0/IOT9A,9B` | Inout | `LVCMOS25 (VCCIO=2.5)` | `LVCMOS33` | **Compartidos (`D-08`)** con ETH `MDC/MDIO`, HDMI y TP. |

### 3.8 Ethernet RMII 100M (`RTL8201F-VB-CG` `U9`, `J9` HR911105A, `P005`)

| Señal (`README`/`.cst`) | Red `3713` p. 1, 6 | Pin FPGA | Banco / Sitio | Dirección | `IO_TYPE` / Extras (`ddr_18k.cst`) | Discrepancias |
| :--- | :--- | :---: | :---: | :---: | :--- | :--- |
| `phyrst` | `RTL_PHY_RST` | **`F10`** | `7/IOL11A` | Output | `LVCMOS33 PULL_MODE=UP DRIVE=24` | **Compartido (`D-08`)** con `ulpi_rst` (USB). |
| `netrmii_clk50m` | `RTL_PHY_TXCLK` | **`A9`** | `7/IOL27A` | Input | `LVCMOS33 PULL_MODE=UP` | **`D-11`**: comilla extra en `README.md` (`netrmii_clk50m"`). |
| `netrmii_txd[0..1]` | `RTL_PHY_TXD0..1` | **`D16, E14`** | `0/IOT4A,4B` | Output | `LVCMOS33 PULL_MODE=UP DRIVE=8` | Resistencias serie `RN6/RN8` (`22 Ω×4`). |
| `netrmii_txen` | `RTL_PHY_TXEN` | **`E16`** | `0/IOT6A` | Output | `LVCMOS33 PULL_MODE=UP DRIVE=24` | Cristal PHY `X2` = `25 MHz 18 pF`. |
| `netrmii_rxd[0..1]` | `RTL_PHY_RXD0..1` | **`F15, C9`** | `0/IOT6B` / `7/IOL27B` | Input | `LVCMOS33 PULL_MODE=UP` | — |
| `netrmii_rx_crs` | `RTL_PHY_CRS` | **`M6`** | `3/IOR44A` | Input | `LVCMOS33 PULL_MODE=UP` | — |
| `netrmii_mdc` | `RTL_PHY_MDC` | **`F14`** | `0/IOT9A` | Output | `LVCMOS33 PULL_MODE=UP DRIVE=24` | **Compartido (`D-08`)** con `cmos_scl` / HDMI / TP. |
| `netrmii_mdio` | `RTL_PHY_MDIO` | **`F16`** | `0/IOT9B` | Inout | `LVCMOS33 PULL_MODE=UP DRIVE=24 OPEN_DRAIN=ON` | **Compartido (`D-08`)** con `cmos_sda` / HDMI / TP. |

### 3.9 USB 2.0 High-Speed ULPI (`USB3317` `U6`, `J8` USB-C, `P002_USB PHY`)

Oscilador **`U7` = `26 MHz`** (3.3 V), regulador **`U8` = `LN6206P182`** (`+1V8`) e interruptor **`SW2`** (`DEVICE`/`HOST`, `USB_ID` con diodo `D10`) `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 5 | Origen: Local]`.

| Señal (`usb_example.cst`) | Pin FPGA | Banco / Sitio | Dirección | `IO_TYPE` / `PULL_MODE` | Notas / Discrepancias |
| :--- | :---: | :---: | :---: | :--- | :--- |
| `ulpi_clk` | **`T15`** | `2/IOR7A` (`RPLL1_T_in`) | Input | `LVCMOS33 NONE` | Reloj ULPI 60 MHz (`CLKO_60`). |
| `ulpi_data[0..3]` | **`G11, H12, J12, H13`** | `0/IOT14A,14B,18B,18A` | Inout | `LVCMOS33 NONE DRIVE=8` | Resistencia serie `RN5` (`22 Ω×4`). |
| `ulpi_data[4..7]` | **`T14, R13, P13, R12`** | `2/IOR20B,20A,11B,11A` | Inout | `LVCMOS33 NONE DRIVE=8` | Resistencia serie `RN4` (`22 Ω×4`). |
| `ulpi_dir` / `ulpi_nxt` | **`K12`** / **`K13`** | `1/IOT36B,36A` | Input | `LVCMOS33 NONE` | Resistencia serie `RN3` (`22 Ω×4`). |
| `ulpi_stp` | **`K11`** | `1/IOT38A` | Output | `LVCMOS33 NONE DRIVE=8` | Stop signal. |
| `ulpi_rst` | **`F10`** | `7/IOL11A` | Output | `LVCMOS33 NONE DRIVE=8` | **Compartido (`D-08`)** con `phyrst` (Ethernet). |
| `rst_n` | **`T3`** | `4/IOB52B` (`_1V5`) | Input | **`LVCMOS15 NONE`** | Correcto en `usb_example.cst` (botón `S1`). |

### 3.10 Audio Estéreo DAC (`PT8211-S` `U10` + `LPA4809MSF` `U13`, `P003_Audio`)

Incluye filtros paso bajos `U11`/`U12` (`LMV321`) alimentados a `+5V` y amplificador de audífonos `U13` (`LPA4809MSF`) a `+5V` hacia el conector 3.5 mm **`J10`** `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 7 | Origen: Local]`.

| Señal (`PT8211/src/pinmap.cst`) | Pin FPGA | Banco / Sitio | Dirección | Notas |
| :--- | :---: | :---: | :---: | :--- |
| `PA_EN` | **`R16`** | `1/IOT54B` | Output | Habilita el amplificador `LPA4809MSF` (¡volumen alto!, ver Cap. 06). |
| `HP_DIN` | **`P15`** | `1/IOT54A` | Output | Datos serie de audio (`PT8211` pin 3). |
| `HP_WS` | **`P16`** | `1/IOT48B` | Output | Word Select / LRCK (`PT8211` pin 2). |
| `HP_BCK` | **`N15`** | `1/IOT48A` | Output | Bit Clock (`PT8211` pin 1). |

*Nota:* `PT8211/src/pinmap.cst` omite `IO_TYPE` (`D-10`) y asigna `rst_n` a `T3` (`D-01`) y `led` a `L16` (`D-07`).

### 3.11 MicroSD / SDIO (`README.md` y `Lite-bottom`)

> [!NOTE]
> La placa base **Dock (`3713`) no monta ranura MicroSD** `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]` `[Tang_Primer_20K_Dock_3709_ibom.html | BOM Rev. 3709 | Origen: Local]`. Los pines listados abajo provienen de `README.md` §SD card/SDIO (presente en la placa **Lite** o en expansores conectados a pines compatibles):

| Señal | `CLK` | `CMD` | `DAT0` | `DAT1` | `DAT2` | `DAT3` | `DET_A` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Pin FPGA** | `N10` | `R14` | `M8` | `M7` | `M10` | `N11` | `D15` |
| **Dirección** | Output | Input | Inout | Inout | Inout | Inout | Input |

### 3.12 Memoria DDR3 (Integrada en el Módulo Core — `BANK4/5/6`, `SSTL15`, `VCCIO=1.5 V`)

| Grupo | Señales → Pines FPGA | Estándar (`DDR-test`, `Cam2lcd`, `Litex`) | Discrepancias |
| :--- | :--- | :--- | :--- |
| **Bancos** | `ddr_bank[0..2]` → **`H4, D3, H5`** | `SSTL15 (VCCIO=1.5) PULL_MODE=NONE DRIVE=8` | Consistente en los 6 `.cst` con DDR3. |
| **Direcciones** | `ddr_addr[0..13]` → **`F7, A4, D6, F8, C4, E6, B1, D8, A5, F9, K3, B7, A3, C8`** | `SSTL15 (VCCIO=1.5) PULL_MODE=NONE DRIVE=8` | **`D-09`**: `ddr_addr[13]` (`C8`) está **comentado** en `Cam2HDMI` (1 Gbit vs 2 Gbit). |
| **Control** | `cke` **`J2`**, `we` **`L2`**, `cas` **`R6`**, `ras` **`R4`**, `cs` **`P5`**, `odt` **`R3`**, `reset_n` **`B9`** | `SSTL15 (VCCIO=1.5) PULL_MODE=NONE DRIVE=8` | — |
| **Reloj / Strobes** | `ddr_ck` **`J1,J3`**, `ddr_dqs[0]` **`G2,G3`**, `ddr_dqs[1]` **`J5,K6`** | **`SSTL15D`** `(VCCIO=1.5) PULL_MODE=NONE DRIVE=8` | Pares diferenciales en `DQ5`/`DQ6` (`TN662`, p. 13–14). |
| **Máscaras** | `ddr_dm[0..1]` → **`G1, K5`** | `SSTL15 (VCCIO=1.5) PULL_MODE=NONE DRIVE=8` | — |
| **Datos (`DQ`)** | `dq[0..7]` → **`G5, F5, F4, F3, E2, C1, E1, B3`**<br>`dq[8..15]` → **`M3, K4, N2, L1, P4, H3, R1, M2`** | `SSTL15 (VCCIO=1.5)` **`VREF=INTERNAL`** `NONE DRIVE=8` | `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 13-14 | Origen: Local]`. |

### 3.13 LED RGB `WS2812B` (`U17`) y Matriz de Micrófonos (`J15` FPC 10P, `P007_Things`)

| Señal (`3713` p. 1, 9) | Pin FPGA | Banco / Sitio | Periférico | `Archivo .cst / Referencia` | Notas |
| :--- | :---: | :---: | :--- | :--- | :--- |
| `WS2812-DAT` (`LED_DAT`) | **`T9`** | `3/IOR38A` | `U17` (`WS2812B`, `+5V`, `R91=100 Ω`, `R92=10 kΩ`) | `WS2812/src/top.cst` | **Compartido (`D-08`)** con `MIC_LED_DAT` (`sk9822_da`). |
| `MIC_LED_CLK` / `MIC_LED_DAT` | **`P9`** / **`T9`** | `3/IOR38B,38A` | `J15` FPC10 (`SK9822`) | `Micarray/SK9822_RGB_LED/src/top.cst` | `RN10` = `22 Ω×4`. |
| `MIC_DAT0..DAT3` | **`T7, R8, P8, T8`** | `3/IOR29A,29B,42A,42B` | `J15` FPC10 (`I2S Mic`) | `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1, 9 | Origen: Local]` | También expuestos en `J14`. |
| `MIC_BCK` / `MIC_WS` | **`P6`** / **`L8`** | `3/IOR53A` / `3/IOR44B` | `J15` FPC10 (`I2S Mic`) | Ídem | `RN11` = `22 Ω×4`, `+5V` en pin 9. |

---

## 4. Diferencias de Revisión (`Rev. 3708 / 3709 / 3711 / 3713`)

### 4.1 Historial Oficial del Esquemático (`Tang_Primer_20K_Dock-3713_Schematics.pdf` p. 1)

| Versión | Fecha | Nota de Cambio Oficial (`3713` p. 1) | Evidencia Cruzada en `3709-Assembly` y `3709_ibom.html` |
| :---: | :---: | :--- | :--- |
| **`3708`** | `2022/07/21` | *First release version.* | El plano **`Tang_Primer_20K_Dock_3709-Assembly.pdf`** conserva la serigrafía **`v3708`** impresa en el centro (bajo `SLOT1`) `[Tang_Primer_20K_Dock_3709-Assembly.pdf | Página 1 | Origen: Local]`. |
| **`3709`** | `2022/09/01` | *Change the DOVDD of DVP from 3.3V to 2.5V.* | Exportación iBOM del `2022-09-05` (`334` footprints, `89` grupos ensamblados, `0` Bottom, `22` omitidos/mecánicos `HOLE1/2`, `TP1/2`, `kibuzzard-*`) `[Tang_Primer_20K_Dock_3709_ibom.html | BOM Rev. 3709 | Origen: Local]`. |
| **`3711`** | `2022/10/30` | *Fixed footprint issue for WS2812C.* | En `3709` iBOM figura `U17 = WS2812B` (`LED_WS2812_2020`) junto a `HOLE2`; en `3711` se corrige el *footprint* mecánico del LED RGB `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]` `[Tang_Primer_20K_Dock_3709_ibom.html | BOM Rev. 3709 | Origen: Local]`. |
| **`3713`** | `2023/09/12` | *Anniversary Version, fixed PMOD spacing issue.* | Reajusta el espaciado mecánico entre los 4 headers PMOD `2×6` (`J5`, `J6`, `J12`, `J14`) respecto a `3709-Assembly` `[Tang_Primer_20K_Dock-3713_Schematics.pdf | Página 1 | Origen: Local]`. |

### 4.2 Discrepancias Puntuales entre `iBOM Rev. 3709` y `Esquemático Rev. 3713`

Al contrastar componente por componente la lista de materiales exportada el `2022-09-05` contra las hojas esquemáticas `3713` (`2023-09-12`), se detectan **cinco diferencias relevantes** que no aparecen resumidas en el historial de la página 1:

| Ref. | `iBOM Rev. 3709` (`2022-09-05`) | `Esquemático Rev. 3713` (`2023-09-12`) | Impacto Práctico |
| :---: | :--- | :--- | :--- |
| **`U19`** | **`LN6206P152`** (LDO **1.5 V**, SOT-23-3) | **`LN6206P282`** (LDO **`+2V8`**, p. 8) | **¡Crítico!** El historial de `3709` dice `DOVDD` = **2.5 V**, el iBOM `3709` lista un LDO de **1.5 V** (posible error de BOM en exportación `3709`), y el esquemático `3713` implementa **`+2V8`**. Verifica físicamente la serigrafía de `U19` antes de ajustar `VCCIO`. |
| **`U20`** | **`SN74AXCH1T45DCKR`** (SC-70-6) | **`74LVC1T45DW-7`** (p. 8) | Sustitución funcional de traductor de nivel unidireccional para `DVP_XCLK` (`+3V3` ↔ `+2V8`). |
| **`R93` / `R98`** | **`1.5K` / `13K`** (igual que `SW2–SW5`) | **`165R` / `510R`** (p. 9, rama `SW1` a `+3V3`) | Divisor de voltaje diferente en **`SW1` (`B10`)** para garantizar nivel lógico válido a 3.3 V frente a `SW2–SW5` (1.5 V). |
| **`J10`** | **`PJ-342`** (`AUDIO-SMD_PJ-342_C920236`) | **`PJ-3200`** (etiqueta en p. 7) | Revisión de código de huella del jack de audio 3.5 mm. |
| **`kibuzzard-*`** | 22 ítems *skipped/DNP* (2 `TP`, 2 `HOLE`, gráficos `G***` y etiquetas `kibuzzard-*` en cara B) | No aplican como componentes eléctricos | Confirma que la **cara trasera (`Bottom`) no lleva componentes electrónicos ensamblados** en `Rev. 3709` `[Tang_Primer_20K_Dock_3709_ibom.html | BOM Rev. 3709 | Origen: Local]`. |

> [!TIP]
> **Qué se conservó sin cambios entre `3709` y `3713`:** La asignación lógica de los **106 registros de pin/banco** en `SLOT1A/SLOT1B`, el `BL702C_A0-Q2I` (`U1`), el PHY Ethernet `RTL8201F-VB-CG` (`U9`), el PHY USB `USB3317` (`U6`), el DAC `PT8211-S` (`U10`) + amplificador `LPA4809MSF` (`U13`), el Buck `EUP3458VIR1` (`U16`) y los **6 LEDs + 5 botones + DIP switch `SW3`**. Los archivos `.fs` y `.cst` funcionalmente válidos en `3709` son compatibles en pinout con `3713`, siempre que respeten `VCCIO` reales.

---

## 5. Consolidado de Inconsistencias del Repositorio (`D-01` – `D-12`)

Tabla derivada íntegramente de la auditoría de los 21 archivos `.cst` y 20 `.gprj` del repositorio (`.rag_cache/repo_cst_and_examples_audit.md`):

| ID | Severidad | Categoría | Hallazgo Exacto | Resolución Recomendada |
| :---: | :---: | :--- | :--- | :--- |
| **`D-01`** | **ALTA** | Reset (`rst_n`) | `rst_n` apunta a **3 pines distintos** en el repo oficial: **`T10`** (7 proyectos + `README.md` + `practicas/01_blink` ya corregido), **`T3`** (`PT8211`, `USB`) y **`T5`** (`UART/UART_HELLO`). | Estandarizar en **`T10`** (`S0`, `BANK3`, 3.3 V) para diseños generales de laboratorio. |
| **`D-02`** | **RESUELTO** *(01_blink)* / **ALTA** *(UART_HELLO)* | Voltaje (`T3`, `T5`) | **`practicas/01_blink/blink_dock.cst` (RESUELTO):** `rst_n` fue reasignado de `T3` (`BANK4`, `1.5 V`) a **`T10`** (`S0`, `BANK3`, `3.3 V`, `LVCMOS33`). **Residual en repo oficial (ALTA):** `UART/UART_HELLO/src/uart_Hello.cst` aún declara `T5` (`SW5`, `BANK4`, `1.5 V`) como **`LVCMOS33`** (y `PT8211` omite `IO_TYPE` en `T3`). | `T3` y `T5` pertenecen a **`BANK4` (`+1V5`)** en `3713`. Para el repo oficial: usar **`LVCMOS15 PULL_MODE=NONE`** en `T3`/`T5`, o migrar `rst_n` a **`T10`** (`LVCMOS33`). |
| **`D-03`** | **ALTA** | Voltaje DVP / `H11` / LEDs | `Cam2HDMI` declara `clk` (`H11`), 15 pines `cmos_*`, 4 LEDs y `hdmi_hpd` como **`LVCMOS25` (`BANK_VCCIO=2.5`)**; `Cam2lcd`, `HDMI`, `Ethernet`, `Litex`, `UART`, `USB` y `01_blink` los declaran **`LVCMOS33`**. | Verificar `VCCIO` físico (`U19` y nota *`BANK2` locked to 3V3*) antes de mezclar restricciones de `Cam2HDMI` con otros proyectos. |
| **`D-04`** | **ALTA** | `IO_LOC` faltante | `Lite-bottom_test_project/test_board/src/ddr3.cst` línea 255 define `IO_PORT "led_o[31]" IO_TYPE=LVCMOS33;` **sin `IO_LOC`**. | Corregir o eliminar esa línea si se reutiliza el archivo en prueba de fábrica. |
| **`D-05`** | **ALTA** | Silicio (`.gprj`) | **`PT8211/pt8211.gprj`** selecciona **`GW2A-18` (`gw2a18-002`)** en lugar de **`GW2A-18C` (`gw2a18c-011`)** usado por los otros 19 `.gprj`. `rgb_lcd_5inch_colorbar` conserva `//Device: GW2A-18` en comentario de `.cst`. | Cambiar el dispositivo a **`GW2A-18C` (`GW2A-LV18PG256C8/I7`)** antes de recompilar para módulos Core `Rev. C`. |
| **`D-06`** | **MEDIA** | Error **`PR2017`** | Uso de pines multifunción (`DONE`=`C13`, `READY`=`A13`, `RECFG`=`B10`, `FASTRD`=`R9`, `MSPI`, `SSPI`) provoca error **`PR2017`** (titulado por errata `RP2017` en `README.md`). | En Gowin IDE: *Project → Configuration → Dual-Purpose Pin*, habilitar los pines requeridos (`DONE`, `READY`, `SSPI`, `MSPI`) como GPIO regulares. |
| **`D-07`** | **MEDIA** | Orden de LEDs | `Ethernet`/`Cam2HDMI` indexan `[0..5]=C13,A13,N16,N14,L14,L16` (igual que serigrafía `0..5` en `3709-Assembly`); `HDMI`/`Cam2lcd`/`Litex` invierten el índice (`[0]=L16..[5]=C13`). | Guiarse por la serigrafía física `0=C13` hasta `5=L16` y la Tabla 3.2. |
| **`D-08`** | **MEDIA** | Pines compartidos | Periféricos mutuamente excluyentes: **`F10`** (`ulpi_rst` ↔ `phyrst`), **`F14`** (`cmos_scl` ↔ `netrmii_mdc` ↔ `HDMI_SCL`/`TP_SDA`), **`F16`** (`cmos_sda` ↔ `netrmii_mdio` ↔ `HDMI_SDA`/`TP_SCL`), **`T9`** (`WS2812` ↔ `sk9822_da`), **`P12`** (`lcd_bl` SPI ↔ `onboard_pin[1]`). | No instanciar simultáneamente periféricos en conflicto en el mismo *top-level*. |
| **`D-09`** | **MEDIA** | `ddr_addr[13]` (`C8`) | Comentado en `Cam2HDMI`, activo en `Cam2lcd/*_DDR3`, `DDR-test`, `Lite-bottom`, `Litex` y `README.md`. | Mantenerlo activo para módulos con DDR3 de 2 Gbit; verificar capacidad real montada en tu módulo Core. |
| **`D-10`** | **BAJA** | Nomenclatura LCD | `rgb_lcd_5inch_colorbar` añade `lcd_bl` (`E10`) y usa `lcd_clk`/`lcd_hsync`/`lcd_vsync` (los otros 3 usan `lcd_dclk`/`lcd_hs`/`lcd_vs` sin `lcd_bl`). `PT8211`, `SPI_lcd` y `rgb_lcd_5inch_colorbar` omiten `IO_TYPE`. | Declarar siempre `IO_TYPE=LVCMOS33` explícito en nuevos proyectos. |
| **`D-11`** | **BAJA** | Erratas `README.md` | Comilla extra `netrmii_clk50m"`, errata `RP2017`, 2 enlaces relativos rotos (`Lite-bottom`, `DDR-test`), nombre heredado `ddr_18k.cst` en `Ethernet`. | Usar rutas verificadas en el Capítulo 06. |
| **`D-12`** | **BAJA** | `Lite-bottom` vs `Dock` | `Lite-bottom_test_project` mapea 162 señales (`led_o[0..103]`, `T3/T4/E8/E9`) para pruebas de la tarjeta **Lite**; `rocket/` aporta solo `.fs` compilado para **Lite** (pico RAM PnR `39 725 MB`). | **No usar `Lite-bottom` como plantilla directa de `.cst` para la Dock** sin eliminar colisiones. |
