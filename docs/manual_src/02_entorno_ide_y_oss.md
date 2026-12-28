# Entorno de Desarrollo Dual: Gowin EDA y OSS CAD Suite

Este capítulo documenta la configuración, el flujo de compilación y la programación de la tarjeta **Sipeed Tang Primer 20K Dock (FPGA Gowin `GW2A-LV18PG256C8/I7`, familia Arora `GW2A-18C`)** empleando dos cadenas de herramientas complementarias:

1. **Gowin EDA** (flujo propietario oficial: *Standard Edition* o *Education Edition* en Windows/Linux).
2. **OSS CAD Suite** (flujo de código abierto multiplataforma basado en `yosys`, `nextpnr-himbaechel`, `gowin_pack` y `openFPGALoader`).

> [!NOTE]
> Las citas con formato `[Archivo | Página X | Origen: Local]` provienen del índice documental local de la tarjeta y los manuales oficiales de Gowin Semiconductor. Los procedimientos de instalación por sistema operativo (Omarchy Linux, macOS y Windows 11) y reglas USB para el puente `BL702` se distinguen como guías prácticas complementarias, ya que `SUG100`/`UG290` no cubren el depurador integrado de Sipeed.

---

## 1. Comparativa Estratégica: Gowin EDA vs. OSS CAD Suite

| Criterio | Gowin EDA (Standard / Education) | OSS CAD Suite (`yosys` + `nextpnr-himbaechel`) |
| :--- | :--- | :--- |
| **Licencia y costo** | Propietaria; *Education* sin licencia de pago (funciones limitadas), *Standard* requiere archivo de licencia `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 14 | Origen: Local]` | 100 % código abierto (ISC / MIT / GPL) |
| **Sistemas operativos** | Nativo en **Windows** (instalador) y **Linux** (archivo comprimido) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 13 | Origen: Local]`. No nativo en macOS | Nativo en **Linux**, **macOS** (Intel y Apple Silicon) y **Windows** (MSYS2/WSL2) |
| **Lenguajes HDL** | Verilog-95/2001, SystemVerilog-2017, VHDL-1993/2008 `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 53 | Origen: Local]` | Verilog-2001/2005 sólido; VHDL vía GHDL/`yosys-ghdl-plugin`; SystemVerilog parcial |
| **IP Cores propietarios** | Acceso completo a **IP Core Generator** (DDR3 MI, DVI TX, Video Frame Buffer, PLL/rPLL, etc.) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 63 | Origen: Local]` | No soporta IPs cifrados de Gowin (p. ej., `DDR3MI` en `Cam2HDMI/` o `DDR-test/`) |
| **Herramientas gráficas** | *FloorPlanner*, *Timing Constraints Editor*, *Schematic Viewer*, *GAO* y *GPA* `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 11 | Origen: Local]` | Línea de comandos + **GTKWave** para formas de onda |
| **Automatización CI/Git** | Scriptable mediante `gw_sh` y Tcl (`run syn`, `run pnr`) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 82 | Origen: Local]` | Ideal para `Makefile`, integración continua y flujos reproducibles (`practicas/01_blink/Makefile`) |
| **Consumo de recursos** | Moderado en diseños pequeños; elevado en netlists grandes (p. ej., **39 725 MB** de RAM pico reportados en `rocket/README.md`) | Ligero y rápido en prácticas RTL y FSMs |
| **Simulación integrada** | No incluye simulador propio; exporta modelos funcionales/post-PnR (`prim_sim.v`, `.vo`, `.sdf`) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 78 | Origen: Local]` | Incluye **`iverilog`/`vvp`**, **`ghdl`** y **`gtkwave`** |

> [!TIP]
> **Estrategia recomendada para el curso y proyectos:** Usa **OSS CAD Suite** para prácticas de laboratorio, HDL puro, simulación con *testbench* y compilación ágil en Omarchy Linux/macOS/Windows. Cambia a **Gowin EDA** cuando necesites IPs propietarios (DDR3, HDMI DVI TX, PLLs complejos), *Gowin Analyzer Oscilloscope* (GAO) o análisis estático de tiempos con reportes `.tr.html`.

---

## 2. Flujo Propietario: Gowin EDA (Paso a Paso)

El entorno integrado de Gowin organiza el trabajo en tres paneles principales: **Project Area (Design)**, **Process Area (Process)** y **Hierarchy Area (Hierarchy)** (con soporte para Verilog, VHDL y SystemVerilog) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 19 | Origen: Local]`.

### 2.1 Instalación y Licencia Inicial

- **Windows:** Ejecutar el instalador oficial y seguir el asistente; se crea un acceso directo en el escritorio por defecto `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 13 | Origen: Local]`.
- **Linux:** Descomprimir el paquete de distribución oficial en una ruta sin espacios ni caracteres especiales `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 13 | Origen: Local]`.
- Al iniciar Gowin Software por primera vez, se debe configurar el archivo de licencia (en *Standard Edition*); los detalles de activación remiten a `SUG501` `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 14 | Origen: Local]`.

> [!WARNING]
> Gowin advierte respetar los límites de longitud de ruta del sistema operativo (**260 caracteres en Windows** y **4096 caracteres en Linux**) para evitar fallos al copiar, mover o eliminar archivos de proyecto `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 28 | Origen: Local]`.

### 2.2 Creación del Proyecto y Selección del Silicio

Desde `Start Page > Quick Start > New Project` `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 12 | Origen: Local]`, asigna nombre y carpeta, y en el selector de dispositivo configura `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 28 | Origen: Local]`:

- **Series:** `GW2A`
- **Device:** **`GW2A-18C`** (verifica la revisión **`C`** en el encapsulado y en los `.gprj` del repositorio)
- **Package:** `PBGA256`
- **Speed:** `C8/I7`
- **Part Number:** **`GW2A-LV18PG256C8/I7`**

Al finalizar el asistente, el IDE genera automáticamente las carpetas **`src/`** (archivos fuente) e **`impl/`** (resultados de síntesis y *Place & Route*) `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 12 | Origen: Local]`.

> [!IMPORTANT]
> **Auditoría del repositorio (`GW2A-18` vs. `GW2A-18C`):** De los 20 proyectos `.gprj` del repositorio, 19 apuntan a `GW2A-18C` (`gw2a18c-011`). La excepción es `PT8211/pt8211.gprj`, configurado como `GW2A-18` (`gw2a18-002`). Si compilas para la Tang Primer 20K Dock actual, confirma siempre que el *Device* coincida exactamente con el silicio montado en tu módulo Core.

### 2.3 Síntesis con `GowinSynthesis®`

En la pestaña **Process**, configura y ejecuta **Synthesize** (`doble clic` o `clic derecho > Run`) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 53 | Origen: Local]`. `GowinSynthesis®` admite SystemVerilog-2017, Verilog-2001, Verilog-95, VHDL-1993 y VHDL-2008 `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 53 | Origen: Local]`.

- La salida se almacena en `impl/gwsynthesis/` `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 18 | Origen: Local]`.
- El reporte principal **`*_syn.rpt.html`** detalla: mensajes de síntesis, módulo *top*, tiempo y pico de memoria, uso de recursos y resumen preliminar de frecuencias máximas `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 73 | Origen: Local]` `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 74 | Origen: Local]`.
- Las directivas/atributos HDL para controlar la optimización (como `/* synthesis syn_keep=1 */`) se documentan en `SUG550` `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 17 | Origen: Local]`.

### 2.4 Restricciones Físicas (`FloorPlanner`) y de Tiempo (`Timing Constraints Editor`)

1. **Restricciones físicas (`.cst`):** Desde `Process > User Constraints > FloorPlanner` (o `Tools > FloorPlanner`), puedes arrastrar puertos desde *Netlist*/*I/O Constraints* hacia las vistas **Chip Array** o **Package View** y guardar el archivo `.cst` `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 60 | Origen: Local]` `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 19 | Origen: Local]`. El detalle de sintaxis reside en `SUG935`.
2. **Restricciones de tiempo (`.sdc`):** Desde `Process > User Constraints > Timing Constraints Editor`, se definen relojes (`Create Clock`), retardos de I/O, excepciones de ruta y reportes (`Report Timing`) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 62 | Origen: Local]` `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 21 | Origen: Local]`. El detalle reside en `SUG940`.

### 2.5 Configuración de Pines Multifunción (*Dual-Purpose Pins*) y `Place & Route`

Antes de ejecutar **Place & Route**, abre `Process > Place & Route > Configuration` (o `Project > Configuration`) `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 30 | Origen: Local]`:

- **Unused Pin:** Por defecto `As input tri-stated with pull-up` (o `As open drain driving ground`) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 43 | Origen: Local]`.
- **Dual-Purpose Pin:** Permite liberar como GPIO regulares los pines dedicados de configuración: `JTAG` (`TCK, TMS, TDI, TDO`), `SSPI` (`SCLK, CLKHOLD_N, SI, SO, SSPI_CS_N`), `MSPI` (`MCLK, MCS_N, MI, MO`), `READY`, `DONE` y `RECONFIG_N` `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 43 | Origen: Local]`. En el `README.md` del repositorio se documenta que habilitar el pin correspondiente resuelve el error **`PR2017`** (p. ej., en `Lite-bottom_test_project/test_board/impl/bottom_board_test_process_config.json` se habilitan `DONE`, `MSPI`, `READY` y `SSPI`).
- **Bitstream:** Permite activar `Enable CRC Check` (activado por defecto) y `Enable Compress` (desactivado por defecto) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 44 | Origen: Local]`.
- **Ejecución:** `doble clic` en `Place & Route` (`Run`, `Rerun`, `Rerun All`, `Clean & Rerun All`) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 55 | Origen: Local]`. Revisa `*.rpt.html` (recursos, memoria, tiempos de colocación y enrutado) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 74 | Origen: Local]` y el **Timing Report** (*setup*, *hold*, *recovery/removal*, ancho mínimo de pulso, *fanout* y congestión) `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 76 | Origen: Local]`.

### 2.6 Automatización con Tcl (`gw_sh`)

Tanto en Windows como en Linux, los proyectos pueden compilarse sin GUI usando `gw_sh` (referenciado en `rocket/README.md`) y comandos Tcl estándar `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 82 | Origen: Local]` `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 46 | Origen: Local]`:

```tcl
set_device -name GW2A-18C GW2A-LV18PG256C8/I7
set_option -synthesis_tool gowinsynthesis
set_option -top_module top
set_option -use_sspi_as_gpio 1
set_option -use_mspi_as_gpio 1
set_option -use_ready_as_gpio 1
set_option -use_done_as_gpio 1
run syn
run pnr
```
*(Las opciones `-use_*_as_gpio <0|1>` están documentadas en `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 87 | Origen: Local]`.)*

---

## 3. Flujo Abierto: OSS CAD Suite

El repositorio ya incluye un flujo mínimo funcional en `practicas/01_blink/Makefile`. Las etapas que sustituyen al IDE propietario son:

### 3.1 Síntesis (`yosys` + `synth_gowin`)

Traduce Verilog-2001 a una netlist JSON mapeada a primitivas de la arquitectura Gowin:

```bash
yosys -p "read_verilog src/blink.v; synth_gowin -top blink -json build/blink.json"
```

> [!NOTE]
> Como documenta `rocket/README.md`, al sintetizar diseños externos con `yosys` para Gowin, evita nombrar módulos de usuario como `ALU`, ya que colisiona con la primitiva homónima de la biblioteca Gowin en Yosys.

### 3.2 Place & Route (`nextpnr-himbaechel`)

Coloca y enruta la netlist respetando el archivo `.cst` para la familia **`GW2A-18C`**:

```bash
nextpnr-himbaechel \
  --json build/blink.json \
  --write build/blink_pnr.json \
  --device GW2A-LV18PG256C8/I7 \
  --vopt family=GW2A-18C \
  --vopt cst=blink_dock.cst
```

- `--device GW2A-LV18PG256C8/I7` coincide exactamente con los 19 proyectos oficiales `GW2A-18C` del repositorio.
- `--vopt family=GW2A-18C` selecciona la base de datos de enrutado de Project Apicula / Himbaechel para la revisión `C` (distinta de `GW2A-18`).

### 3.3 Empaquetado de Bitstream (`gowin_pack`)

Convierte la netlist enrutada a formato `.fs` compatible con `openFPGALoader` y Gowin Programmer:

```bash
gowin_pack -d GW2A-18C -o build/blink.fs build/blink_pnr.json
```

### 3.4 Simulación RTL (`iverilog`, `ghdl`, `gtkwave`)

Antes de sintetizar o cargar a la tarjeta, verifica funcionalmente tu diseño con un *testbench* auto-verificable:

```bash
# Verilog-2001
iverilog -g2001 -Wall -o build/sim.vvp src/blink.v sim/blink_tb.v
vvp build/sim.vvp

# VHDL-93 (opcional, requiere entidades VHDL)
ghdl -a --std=93 src/mi_modulo.vhd sim/mi_modulo_tb.vhd
ghdl -e --std=93 mi_modulo_tb
ghdl -r --std=93 mi_modulo_tb --wave=build/ondas.ghw

# Visualización gráfica de formas de onda
gtkwave build/ondas.ghw   # o build/ondas.vcd
```

---

## 4. Programación y Modos de Configuración (`UG290`)

En la terminología de Gowin, **Configure** significa cargar el bitstream a la **SRAM** interna (volátil), mientras que **Program** significa grabarlo en memoria **Flash** (no volátil) `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 12 | Origen: Local]`.

### 4.1 Modos Soportados por la Familia Arora (`GW2A-18C`)

A diferencia de la familia **LittleBee®** (`GW1N`/`GW1NR`/`GW1NS`), que integra Flash embebida para `AUTO BOOT` y `DUAL BOOT` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 15 | Origen: Local]`, la familia **Arora (`GW2A`) no posee Flash embebida**; solo soporta SRAM interna y Flash SPI externa `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 26 | Origen: Local]`.

| Modo | `MODE[2:0]` | Descripción en Familia Arora (`GW2A`) |
| :--- | :---: | :--- |
| **`JTAG`** | `XXX` (independiente) | Configuración directa por host externo vía interfaz JTAG `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |
| **`MSPI`** | `000` | Como maestro, la FPGA lee el bitstream desde la **Flash SPI externa** tras encender `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |
| **`SSPI`** | `001` | Host externo configura la FPGA vía interfaz SPI esclava `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |
| **`SERIAL`** | `101` | Host externo configura vía interfaz serie `DIN` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |
| **`CPU`** | `111` | Host externo configura vía bus `DBUS` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |

> [!IMPORTANT]
> **Parámetros clave del bitstream en `GW2A-18/18C`:**
> - El archivo `.fs` es texto ASCII con comentarios que inician con `//`; el binario sin anotaciones tiene un tamaño máximo sin comprimir de **`887 KBytes`** para dispositivos de **20 736 LUTs** `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 87 | Origen: Local]` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]`.
> - En modo **`MSPI`**, la FPGA lee por defecto a **`2.5 MHz`** (1 bit por ciclo); el reloj de lectura puede subir hasta **`125 MHz`** con comando *Fast Read SPI* (`0x0B`) poniendo `FASTRD_N` a tierra (si la frecuencia es menor a `30 MHz`, `FASTRD_N` puede quedar flotante) `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 67 | Origen: Local]` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 89 | Origen: Local]`.
> - Para grabar la Flash externa mediante JTAG (**`JTAG-SPI`**), la FPGA convierte protocolo JTAG a SPI usando la instrucción `0x16` (`TDI/TCK/TMS/TDO` ↔ `MCLK/MCS_N/MI/MO`) `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 52 | Origen: Local]`. Evita *Boundary Scan* para programación cotidiana, ya que es significativamente más lento `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 95 | Origen: Local]`.

### 4.2 `SRAM` Volátil vs. `Flash` Externa No Volátil

| Característica | SRAM (`Configure`) | Flash SPI Externa (`Program`) |
| :--- | :--- | :--- |
| **Persistencia al apagar** | **No** (se pierde al cortar energía) | **Sí** (la FPGA recarga automáticamente en modo `MSPI`) |
| **Velocidad de carga** | Muy rápida (ideal para iterar y depurar) | Más lenta (borrado + escritura + verificación SPI) |
| **Gowin Programmer** | `Process > Program Device` → *SRAM Mode* → *Program/Configure* `[SUG918-1.3E_Gowin Software Quick Start Guide.pdf | Página 36 | Origen: Local]` | Seleccionar *External Flash Mode* (vía JTAG-SPI) |
| **`openFPGALoader`** | `openFPGALoader -b tangprimer20k build/blink.fs` | `openFPGALoader -b tangprimer20k -f build/blink.fs` |

> [!NOTE]
> El depurador USB integrado en la placa base Tang Primer 20K Dock es un microcontrolador **`BL702C_A0-Q2I`** (`U1` en la lista de materiales) que provee simultáneamente el puente **USB-JTAG** y **USB-UART** `[Tang_Primer_20K_Dock_3709_ibom.html | BOM Rev. 3709 | Sección: Índice Rápido de Designadores Clave (U, J, P, S, SW, D, LED, Y) | Origen: Local]`. Si `openFPGALoader` o Gowin Programmer fallan al verificar el `ID CODE`, el dispositivo se rechaza antes de iniciar la carga `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 92 | Origen: Local]`.

---

## 5. Guías de Instalación y Permisos USB/JTAG por Sistema Operativo

> [!NOTE]
> Esta sección complementa a `SUG100`/`UG290` con pasos operativos específicos para el puente USB **BL702 / FTDI** en las tres plataformas de desarrollo usadas con este repositorio.

### 5.1 Omarchy Linux (Arch-based)

1. **Dependencias base y OSS CAD Suite:**
   ```bash
   sudo pacman -S --needed base-devel make git libusb libftdi hidapi usbutils gtkwave
   ```
   Descarga la *release* más reciente de `oss-cad-suite-linux-x64-*.tgz`, extráela en `$HOME/tools/oss-cad-suite` y añade al `~/.bashrc` o `~/.zshrc`:
   ```bash
   export PATH="$HOME/tools/oss-cad-suite/bin:$PATH"
   ```
2. **Reglas `udev` para BL702 (Sipeed Tang Primer 20K) y FTDI:**
   Crea `/etc/udev/rules.d/99-tang-primer-20k.rules` para programar sin `sudo` (incluye VID:PID típicos de Sipeed BL702/Bouffalo y adaptadores FT2232/FT232 usados en depuración externa):
   ```udev
   # Sipeed / Bouffalo Lab BL702 (USB-JTAG + USB-UART)
   SUBSYSTEM=="usb", ATTR{idVendor}=="349b", ATTR{idProduct}=="6160", MODE="0666", GROUP="uucp"
   SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6010", MODE="0666", GROUP="uucp"
   SUBSYSTEM=="usb", ATTR{idVendor}=="0403", ATTR{idProduct}=="6014", MODE="0666", GROUP="uucp"
   # Acceso a puerto serie (/dev/ttyUSB*, /dev/ttyACM*)
   KERNEL=="ttyUSB[0-9]*|ttyACM[0-9]*", MODE="0660", GROUP="uucp"
   ```
   Aplica las reglas y agrega tu usuario al grupo `uucp`:
   ```bash
   sudo udevadm control --reload-rules && sudo udevadm trigger
   sudo usermod -aG uucp "$USER"
   ```
   *(Verifica el VID:PID exacto de tu tarjeta conectada con `lsusb` antes de fijar la regla; desconecta y reconecta el cable USB-C de depuración tras recargar `udev`.)*
3. **Verificación rápida:**
   ```bash
   openFPGALoader --detect
   ```

### 5.2 macOS (Apple Silicon / Intel)

1. **Dependencias y OSS CAD Suite:**
   ```bash
   brew install libusb libftdi make gtkwave
   ```
   Descarga el tarball correspondiente a tu arquitectura (`darwin-arm64` para Apple Silicon M1–M4 o `darwin-x64` para Intel) desde las *releases* de OSS CAD Suite, extráelo en `$HOME/tools/oss-cad-suite` y agrega:
   ```bash
   export PATH="$HOME/tools/oss-cad-suite/bin:$PATH"
   ```
   Si macOS bloquea la ejecución por Gatekeeper en la primera corrida:
   ```bash
   xattr -dr com.apple.quarantine "$HOME/tools/oss-cad-suite"
   ```
2. **Detección USB/JTAG (`openFPGALoader`):**
   - No se requieren reglas `udev` en macOS. Verifica la detección con `openFPGALoader --detect`.
   - En algunos equipos, si otro driver de puerto serie toma la interfaz JTAG, asegúrate de cerrar monitores serie (`screen`, `minicom`, `picocom`) antes de ejecutar `sram`/`flash`.
3. **Consideraciones para Gowin EDA:**
   - Gowin EDA **no cuenta con compilación nativa para macOS** `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 13 | Origen: Local]`. Para proyectos que dependan de IPs propietarios (DDR3, HDMI DVI TX), utiliza una **máquina virtual Linux x86_64** (con *passthrough* USB para el BL702) o un host Linux/Windows dedicado.

### 5.3 Windows 11

1. **Gowin EDA nativo:**
   - Instala la versión *Standard* o *Education* en una ruta corta (p. ej., `C:\Gowin\`) respetando el límite de 260 caracteres `[SUG100-2.6E_Gowin Software User Guide.pdf | Página 28 | Origen: Local]`.
2. **Drivers USB para BL702 (`WinUSB` vs. `CDC/UART`):**
   - El chip `BL702C_A0-Q2I` expone interfaces compuestas: **JTAG** (generalmente interfaz 0) y **UART** (interfaz 1, puerto `COMx`).
   - Con **Zadig**, selecciona *Options > List All Devices*, elige **únicamente la interfaz JTAG** (nunca la interfaz serie `COM` si deseas conservar el puerto UART para `DDR-test` o `UART_HELLO`) y reemplaza su controlador por **`WinUSB`** (requerido por `openFPGALoader`).
3. **OSS CAD Suite en MSYS2/CMD vs. WSL2 (`usbipd-win`):**
   - **Nativo Windows:** Extrae `oss-cad-suite-windows-x64-*.exe` en `C:\tools\oss-cad-suite\` y añade `C:\tools\oss-cad-suite\bin` y `C:\tools\oss-cad-suite\lib` al `PATH` (o ejecuta `environment.bat`).
   - **WSL2:** Si compilas dentro de Ubuntu/Arch en WSL2, comparte el dispositivo USB desde PowerShell como administrador usando `usbipd-win`:
     ```powershell
     usbipd list
     usbipd bind --busid <BUSID>
     usbipd attach --wsl --busid <BUSID>
     ```
     Luego configura las mismas reglas `udev` de la sección 5.1 dentro de WSL2.
4. **Higiene de saltos de línea (`.gitattributes`):**
   - El repositorio incluye un archivo `.gitattributes` con:
     ```gitattributes
     * text=auto eol=lf
     *.bat text eol=crlf
     ```
     Esto evita errores de sintaxis en `Makefile`, scripts Tcl y `.cst` al alternar entre Windows 11 y Omarchy Linux/macOS.

---

## 6. Plantilla Comentada de `Makefile` Multiplataforma

Esta plantilla evoluciona `practicas/01_blink/Makefile` para detectar automáticamente el sistema operativo y *shell* (**Omarchy Linux**, **macOS** y **Windows 11** vía CMD/PowerShell o MSYS2/WSL2), además de incorporar el objetivo `sim` para verificación previa con `iverilog`/`vvp`.

```makefile
# ==============================================================================
# Makefile multiplataforma — Sipeed Tang Primer 20K Dock (GW2A-LV18PG256C8/I7)
# Compatible con: Omarchy Linux | macOS | Windows 11 (MSYS2 / CMD / WSL2)
# ==============================================================================

TOP       ?= blink
DEVICE    ?= GW2A-LV18PG256C8/I7
FAMILY    ?= GW2A-18C
BOARD     ?= tangprimer20k
CST       ?= blink_dock.cst
SRC       ?= src/$(TOP).v
TB        ?= sim/$(TOP)_tb.v
BUILD_DIR ?= build

# Detección de sistema operativo / shell
ifeq ($(OS),Windows_NT)
    ifeq ($(MSYSTEM),)
        # Windows nativo (cmd.exe / PowerShell con make.exe)
        MKDIR_P = if not exist "$(BUILD_DIR)" mkdir "$(BUILD_DIR)"
        RM_RF   = if exist "$(BUILD_DIR)" rmdir /s /q "$(BUILD_DIR)"
        SEP     = \\
    else
        # MSYS2 / Git Bash / Cygwin
        MKDIR_P = mkdir -p $(BUILD_DIR)
        RM_RF   = rm -rf $(BUILD_DIR)/*.json $(BUILD_DIR)/*.fs $(BUILD_DIR)/*.vvp $(BUILD_DIR)/*.vcd $(BUILD_DIR)/*.ghw
        SEP     = /
    endif
    HOST_OS := Windows
else
    UNAME_S := $(shell uname -s)
    MKDIR_P := mkdir -p $(BUILD_DIR)
    RM_RF   := rm -rf $(BUILD_DIR)/*.json $(BUILD_DIR)/*.fs $(BUILD_DIR)/*.vvp $(BUILD_DIR)/*.vcd $(BUILD_DIR)/*.ghw
    SEP     := /
    ifeq ($(UNAME_S),Darwin)
        HOST_OS := macOS
    else
        HOST_OS := Linux
    endif
endif

# Binarios (pueden sobrescribirse por variable de entorno, ej. OSS_CAD_BIN=...)
OSS_PREFIX := $(if $(OSS_CAD_BIN),$(OSS_CAD_BIN)/,)
YOSYS      := $(OSS_PREFIX)yosys
NEXTPNR    := $(OSS_PREFIX)nextpnr-himbaechel
GOWIN_PACK := $(OSS_PREFIX)gowin_pack
LOADER     := $(OSS_PREFIX)openFPGALoader
IVERILOG   := $(OSS_PREFIX)iverilog
VVP        := $(OSS_PREFIX)vvp

.PHONY: all info sim synth pnr pack sram flash clean

all: pack

info:
	@echo "Host OS : $(HOST_OS)"
	@echo "Top     : $(TOP) | Device: $(DEVICE) ($(FAMILY))"
	@echo "CST     : $(CST)"

$(BUILD_DIR):
	$(MKDIR_P)

# 1. Simulación funcional previa (Verilog-2001, -Wall)
sim: $(BUILD_DIR)
	$(IVERILOG) -g2001 -Wall -o $(BUILD_DIR)/$(TOP)_sim.vvp $(SRC) $(TB)
	$(VVP) $(BUILD_DIR)/$(TOP)_sim.vvp

# 2. Síntesis lógica hacia netlist JSON de Gowin
synth: $(BUILD_DIR)
	$(YOSYS) -p "read_verilog $(SRC); synth_gowin -top $(TOP) -json $(BUILD_DIR)/$(TOP).json"

# 3. Colocación y enrutamiento (Place & Route) con restricciones .cst
pnr: synth
	$(NEXTPNR) \
		--json $(BUILD_DIR)/$(TOP).json \
		--write $(BUILD_DIR)/$(TOP)_pnr.json \
		--device $(DEVICE) \
		--vopt family=$(FAMILY) \
		--vopt cst=$(CST)

# 4. Empaquetado a bitstream Gowin (.fs)
pack: pnr
	$(GOWIN_PACK) -d $(FAMILY) -o $(BUILD_DIR)/$(TOP).fs $(BUILD_DIR)/$(TOP)_pnr.json

# 5. Carga volátil en SRAM (rápida para pruebas)
sram: pack
	$(LOADER) -b $(BOARD) $(BUILD_DIR)/$(TOP).fs

# 6. Grabación persistente en Flash SPI externa (modo MSPI)
flash: pack
	$(LOADER) -b $(BOARD) -f $(BUILD_DIR)/$(TOP).fs

# 7. Limpieza de artefactos generados
clean:
	$(RM_RF)
```

## 7. Generación de Núcleos IP con Gowin IP Core Generator (`SUG284`)

El **IP Core Generator** integrado en Gowin EDA (`Tools > IP Core Generator`) permite parametrizar e instanciar bloques de hardware dedicados y núcleos lógicos complejos sin escribir manualmente su RTL de bajo nivel `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 10-11 | Origen: Local]`.

> [!NOTE]
> El selector **`Target Device`** filtra automáticamente qué módulos están disponibles para la FPGA elegida: los compatibles aparecen resaltados y los no soportados se muestran en gris `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 12-13 | Origen: Local]`. Asegúrate de elegir **`GW2A-18C` (`GW2A-LV18PG256C8/I7`)** antes de generar cualquier IP.

### 7.1 Clasificación y Catálogo Clave para `GW2A-18C`

`SUG284` divide el catálogo en dos grandes categorías `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 11 | Origen: Local]`:

- **Hard Modules** (asociados directamente a primitivas físicas del silicio): *Block Memory*, *Shadow Memory*, *DSP*, *CLOCK*, *I3C*, *SPMI*, *BandGap* y *User Flash*.
- **Soft IP Cores** (módulos RTL/netlists parametrizables): *DSP and Mathematics*, *Interface and Interconnect*, *Memory Control*, *Microprocessor System* y *Multimedia* (documentados en sus guías específicas).

| Categoría | IP / Primitiva | Disponibilidad en `GW2A-18C` | Uso Típico en la Tang Primer 20K Dock | Referencia |
| :--- | :--- | :---: | :--- | :--- |
| **CLOCK (Hard)** | **`rPLL`** | **Sí** | Multiplicación/división y desfase desde `27 MHz` (`H11`), p. ej. `TMDS_rPLL` en `HDMI/` o reloj `6 MHz` en `PT8211/` | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 3, 39 | Origen: Local]` y `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 37 | Origen: Local]` |
| **CLOCK (Hard)** | **`CLKDIV` / `CLKDIV2`** | **Sí** | División entera (p. ej., `÷4` en `PT8211/src/gowin_clkdiv/`) o `÷2` para relojes de serializadores `OSER10` | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 3, 42-43 | Origen: Local]` |
| **CLOCK (Hard)** | **`OSC`**, `DCS`, `DHCEN`, `DLLDLY`, `DQCE` | **Sí** | Oscilador interno RC, multiplexor de relojes, habilitación/retardo de reloj global y dinámico | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 3, 5 | Origen: Local]` |
| **CLOCK (Hard)** | `PLLVR` | **No** *(solo `GW1NS/1NSR/1NSER`)* | No disponible en Arora `GW2A`; usar siempre **`rPLL`** | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 39 | Origen: Local]` |
| **Block Memory (Hard)** | **`SP` / `DP` / `SDP` / `pROM`** (`DPB`, `SDPB`, etc.) | **Sí** | Buffers de línea, tablas seno/lookup, ROM de fuentes e inicialización de microcontroladores | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 4, 8 | Origen: Local]` |
| **Shadow Memory (Hard)** | **`RAM16S` / `RAM16SDP` / `ROM16`** | **Sí** | Registros pequeños distribuidos y colas de baja latencia implementadas en LUT/SSRAM | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 3-4 | Origen: Local]` |
| **DSP (Hard)** | **`ALU54`, `MULT`, `MULTADDALU`, `MULTALU`, `PADD`** | **Sí** | Filtros FIR, mezcladores de audio y procesamiento de imagen | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 4, 35 | Origen: Local]` |
| **User Flash (Hard)** | `User Flash` | **No** *(Arora sin Flash embebida)* | La familia `GW2A` solo usa **Flash SPI externa** | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 26 | Origen: Local]` |
| **Soft IP Core** | **`DDR3 Memory Interface`** | **Sí** | Controlador DDR3 de 128 MB (`DDR-test`, `Cam2HDMI`, `Cam2lcd/*_DDR3`) | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 3, 11 | Origen: Local]` |
| **Soft IP Core** | **`FIFO HS` / `FIFO SC`** | **Sí** | Cruce de dominios de reloj (CDC) en cámara `OV5640` → LCD (`Cam2lcd/*_FIFO`) | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 11 | Origen: Local]` |
| **Soft IP Core** | **`DVI TX` / `DVI RX`** | **Sí** | Codificador TMDS 10:1 (`TLVDS`) en `HDMI/src/dvi_tx/` y `Cam2HDMI` | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 11 | Origen: Local]` |

### 7.2 Flujo de Generación, Reconfiguración e Instanciación

1. **Abrir el generador:** `Tools > IP Core Generator` (o icono en barra de herramientas) y confirmar `Target Device = GW2A-18C` `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 11-12 | Origen: Local]`.
2. **Parametrizar el módulo:** Doble clic en el IP deseado (p. ej., `rPLL`, `SP`, `CLKDIV`). En la pestaña **`File`** configura `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 15 | Origen: Local]`:
   - `Language`: **Verilog** o **VHDL** (determina la extensión `.v` o `.vhd` de salida).
   - `Module Name`: Identificador del wrapper generado (**no debe coincidir con el nombre de la primitiva**; de lo contrario el IDE reporta error).
   - `Create In`: Carpeta destino (p. ej., `src/gowin_rpll/`).
3. **Ajustar `Options` y revisar el diagrama de puertos:** El esquema de entradas/salidas se actualiza en tiempo real conforme cambian anchos de bus, registros de entrada/salida o factores de división (`IDIV`, `FBDIV`, `ODIV` en `rPLL`) `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 35 | Origen: Local]`.
4. **Reconfigurar un IP existente:** Usa el botón de abrir archivo `.ipc` dentro del generador para modificar parámetros; la ruta `Create In` no puede cambiarse al reabrir un `.ipc` `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 13-14 | Origen: Local]`.
5. **Instanciar en el HDL:** Copia la plantilla generada en `*_tmp.v` (o `*_tmp.vhd`) dentro de tu módulo *top-level* y verifica que los archivos fuente queden añadidos al árbol del proyecto.

### 7.3 Artefactos Generados por el IDE (Verificados en el Repositorio)

Al confirmar la generación de un *Hard Module*, `SUG284` genera **tres archivos base** `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 35, 39, 43 | Origen: Local]`. En versiones recientes del IDE y en *Soft IP Cores* se agregan artefactos adicionales observables directamente en este repositorio:

| Extensión | Función Exacta | Ejemplo Real en el Repositorio |
| :---: | :--- | :--- |
| **`.ipc`** | Archivo maestro de configuración INI del IP (permite reabrir y regenerar parámetros en GUI) | `HDMI/src/dvi_tx/dvi_tx.ipc`, `HDMI/src/gowin_rpll/TMDS_rPLL.ipc`, `PT8211/src/gowin_clkdiv/gowin_clkdiv.ipc` |
| **`.v` / `.vhd`** | Módulo HDL sintetizable completo que instancia la primitiva Gowin (`rPLL`, `CLKDIV`, `DPB`, etc.) | Generado junto al `.ipc` para *Hard Modules* `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 39 | Origen: Local]` |
| **`_tmp.v` / `_tmp.vhd`** | Plantilla rápida de instanciación (puertos y señales) para copiar al *top-level* | `[SUG284-2.1E_Gowin IP Core Generator User Guide.pdf | Página 39 | Origen: Local]` |
| **`.mod`** | Resumen legible de parámetros del *Hard Module* (`-series`, `-device`, `-idiv_sel`, `-division_factor`) | `HDMI/src/gowin_rpll/TMDS_rPLL.mod` (`idiv=4, fbdiv=55, odiv=2`), `PT8211/src/gowin_clkdiv/gowin_clkdiv.mod` (`÷4`) |
| **`.vo`** | Netlist Verilog post-síntesis/cifrada entregada por algunos *Soft IP Cores* propietarios | `HDMI/src/dvi_tx/dvi_tx.vo` |

> [!WARNING]
> Al versionar en Git proyectos que utilicen IP Core Generator, **conserva siempre el archivo `.ipc`** junto con el wrapper HDL (`.v`/`.vhd`) y, si aplica, el `.vo` o `.mod` requerido para compilar. Observa que `HDMI/src/gowin_rpll/TMDS_rPLL.mod` guarda una ruta absoluta de Windows (`-path Y:/0825/...`); eso es meramente informativo, pero los `.ipc` no deben moverse de carpeta sin actualizar el `.gprj`.

### 7.4 Portabilidad entre Gowin EDA y OSS CAD Suite (`yosys` / `nextpnr-himbaechel`)

Si deseas mantener tus prácticas compatibles tanto con Gowin EDA como con el flujo abierto (`yosys` + `nextpnr-himbaechel`):

1. **Memorias y lógica combinacional:** Prefiere **inferencia HDL estándar** (arreglos `reg [W-1:0] mem [0:D-1]` para BSRAM/SSRAM y multiplicaciones `*` para DSP) en lugar de wrappers `SP`/`DPB`/`MULT` propietarios; tanto `GowinSynthesis` como `yosys -p "synth_gowin"` infieren las primitivas óptimas y además simulan directamente en `iverilog`/`ghdl`.
2. **FIFOs y controladores sencillos:** Para UART, SPI, I2C, PWM, WS2812 o FIFOs de propósito general, usa RTL abierto en Verilog-2001/VHDL-93 en vez de *Soft IPs* cifrados `.vo`.
3. **Primitivas de reloj (`rPLL`, `CLKDIV`):** `yosys`/`nextpnr-himbaechel` **sí soportan las primitivas `rPLL` y `CLKDIV`** de Gowin cuando el wrapper `.v` es código legible. Para simularlas en `iverilog`, añade un modelo conductual `#ifdef SIMULATION` o un *stub* ligero en `sim/`.
4. **IPs cerrados / complejos (`DDR3 MI`, `DVI TX`):** **No son portables** al flujo abierto tal cual. Mantén el diseño de **DDR3** con el controlador de Gowin EDA o migra a un ecosistema abierto completo como **LiteX** (`Litex/`), y para HDMI básico sin HDCP considera un codificador TMDS abierto en Verilog (`OSER10` + `TLVDS_OBUF`).
