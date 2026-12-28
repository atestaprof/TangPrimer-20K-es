# Programación, Depuración en Hardware y Periféricos de Alta Velocidad

Este capítulo integra los mecanismos de configuración y arranque de la familia **Arora (`GW2A-18C`)**, la depuración interna mediante **GAO (*Gowin Analyzer Oscilloscope*)**, la taxonomía de errores de Gowin EDA, y las guías de ingeniería de hardware para **DDR3** y **MIPI D-PHY** en la **Sipeed Tang Primer 20K Dock**.

> [!NOTE]
> Cada especificación técnica cita su fuente exacta con `[Archivo | Página X | Origen: Local]` a partir de `UG290`, `SUG114`, `SUG937`, `TN662` y `TN100`. Cuando un código o comportamiento proviene del repositorio (`README.md`) o de notas de integración del módulo Core de Sipeed en lugar de los PDFs de Gowin, se aclara de forma explícita.

---

## 1. Arquitectura de Configuración y Modos de Arranque (`UG290`)

En la terminología de Gowin, **Program** significa grabar el *bitstream* en la Flash interna (en dispositivos no volátiles) o en una Flash SPI externa; **Configure** significa cargar dicho *bitstream* en la SRAM de configuración de la FPGA `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 12 | Origen: Local]`.

### 1.1 Modos de Configuración de la Familia **Arora (`GW2A-18C`)**

La familia Arora (al ser basada en SRAM volátil sin Flash embebida) implementa los siguientes modos según el muestreo de `MODE[2:0]` en el flanco de subida de `READY` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 66 | Origen: Local]`:

| Modo | `MODE[2:0]` | Descripción operativa |
| :--- | :---: | :--- |
| **`JTAG`** | `XXX` *(independiente)* | Un host externo configura la FPGA mediante interfaz JTAG (`TCK`, `TMS`, `TDI`, `TDO`) `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |
| **`MSPI`** | `000` | Como **maestro**, la FPGA lee el *bitstream* desde una Flash SPI externa (`MCLK`, `MCS_N`, `MI`, `MO`) `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 23 | Origen: Local]` |
| **`SSPI`** | `001` | Un host externo configura la FPGA como esclavo vía SPI `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |
| **`SERIAL`** | `101` | Configuración serie desde host externo por `DIN` y `SCLK` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |
| **`CPU`** | `111` | Configuración paralela desde host externo vía bus `DBUS` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]` |

> [!IMPORTANT]
> **Diferencia Arora vs. LittleBee®:** Los modos **`AUTO BOOT`**, **`DUAL BOOT`** e **`I2C`** (y los pines `MODE` de la Tabla 3-1 como `MSPI = 010`) pertenecen a la familia **LittleBee®**, que integra Flash interna `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 15 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 5 | Origen: Local]`. Para **`GW2A-18C` (Arora)** en la Tang Primer 20K, el arranque persistente se realiza en modo **`MSPI` (`000`)** desde la Flash SPI externa del módulo Core, y la carga volátil rápida durante laboratorio se hace por **`JTAG`**. *(Nota: las variantes Dual/Quad SPI no aparecen detalladas en la Tabla 3-2 de `UG290-2.3E`.)*

### 1.2 Secuencia de Encendido y Pines de Control

- **`RECONFIG_N`:** entrada con *pull-up* débil interno; activa en bajo para reiniciar la configuración. Debe mantenerse en alto durante el encendido hasta que la alimentación se estabilice por **1 ms**; un pulso bajo ≥ **25 ns** dispara la recarga (`GowinCONFIG`) según `MODE[2:0]` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 20 | Origen: Local]`. Si se reutiliza como GPIO, solo opera como **salida** (inicialízalo en alto).
- **`READY`:** alto indica que el dispositivo puede programarse/configurarse; bajo inhibe la configuración `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 66 | Origen: Local]`. En su flanco de subida se muestrean `MODE[2:0]`.
- **`DONE`:** salida que sube a alto al completar exitosamente la configuración y permanece en bajo si falló o mientras `RECONFIG_N`/`READY` estén en bajo. En configuración SRAM por JTAG no es necesario monitorear `DONE` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 21 | Origen: Local]`.
- **`MCLK` (modo MSPI):** reloj de salida generado por el oscilador interno en el rango **2.5 MHz – 125 MHz** (**2.5 MHz** por defecto; MSPI no soporta 125 MHz). Configurable en `Project > Configuration > BitStream > Download Speed` `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 23 | Origen: Local]`.
- **`JTAGSEL_N`:** cuando `JTAG PORT` se configura como *Set as GPIO*, poner `JTAGSEL_N = 0` conserva los 4 pines JTAG para configuración; con `JTAGSEL_N = 1` se liberan como GPIO tras la configuración `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 19 | Origen: Local]`.

### 1.3 Formato `.fs`/`.bin`, Tamaño, Compresión y Seguridad

Gowin genera el *bitstream* en formato **Texto ASCII (`.fs`)** —donde las líneas que comienzan con `//` son anotaciones— o en formato **Binario (`.bin`)** sin anotaciones `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 87 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]`.

| Capacidad del dispositivo (LUTs) | Tamaño máximo binario (sin comprimir) | Referencia |
| :---: | :---: | :--- |
| `1,152` | `84 KBytes` | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]` |
| `4,608` | `217 KBytes` | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]` |
| `8,640` | `435 KBytes` | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]` |
| **`20,736` (`GW2A-18` / `18C`)** | **`887 KBytes`** | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]` |
| `54,720` (`GW2A-55`) | `2269 KBytes` | `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]` |

Opciones de integridad y seguridad integradas en `Project > Configuration > BitStream`:

- **CRC por defecto:** verificación en tiempo real durante la carga; si falla, `DONE` se mantiene bajo y el dispositivo no arranca `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 79 | Origen: Local]`.
- **Compresión y dirección de arranque Flash:** admite compresión de *bitstream* (tasa dependiente del diseño) y ajuste de `ADDR[23:12]` en Flash SPI (los 12 bits inferiores son inválidos) `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 79 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 88 | Origen: Local]`.
- **Bit de seguridad (*Security Bit*):** impide la lectura inversa (*readback*) tras la configuración `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 79 | Origen: Local]`.
- **Cifrado AES-128 (exclusivo de la familia Arora):** permite cifrar el *bitstream* con una llave de **128 bits** grabada en el área eFuse interna (`Program Key`, comando `0x29`) y bloquearla permanentemente (`Lock AES Key`, comando `0x23`); al activar cifrado se fuerza automáticamente el *Security Bit* `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 80 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 81 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 86 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 87 | Origen: Local]`.

---

## 2. Depuración en Chip con **GAO (*Gowin Analyzer Oscilloscope*)** (`SUG114`)

**GAO** es el analizador lógico embebido de Gowin; consta de un **Control Core** (comunicación JTAG con el PC) y uno o varios **AO Cores** (*Analyzer Oscilloscope Cores*, hasta **16 cores** simultáneos) que detectan disparos, capturan y almacenan muestras dentro de la FPGA `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 11 | Origen: Local]`, `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 14 | Origen: Local]`.

### 2.1 Modos **Standard** vs. **Lite** y Archivos `.rao` / `.gao`

Ambos modos soportan dos tipos de archivo de configuración `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 11 | Origen: Local]`, `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 31 | Origen: Local]`:

- **`.rao` (*For RTL Design*):** captura señales RTL **antes de síntesis** (más intuitivo; preserva nombres HDL).
- **`.gao` (*For Post-Synthesis Netlist*):** captura señales del *netlist* **después de síntesis**.

| Característica | **GAO Standard** | **GAO Lite** |
| :--- | :--- | :--- |
| **Propósito** | Depuración avanzada con disparos multinivel y múltiples cores | Captura rápida y ligera con mínima área |
| **Núcleos AO** | Hasta **16** (`Core0`–`Core15`) `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 14 | Origen: Local]` | Configuración simplificada centrada en *Capture Options* `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 33 | Origen: Local]` |
| **Unidades de disparo (*Match Units*)** | Hasta **16** en modo `Static` (`M0`–`M15`) o **10** en modo `Dynamic` (`M0`–`M9`) `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 24 | Origen: Local]` | Sin editor avanzado de expresiones multinivel |
| **Expresiones lógicas** | Hasta **16 niveles** (`Expression 0`–`15`) usando `&`, `\|`, `!` y `()` (ej. `!M4&(M3\|M6)`) `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 24 | Origen: Local]`, `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 25 | Origen: Local]` | Disparo básico / inmediato |

### 2.2 Reloj de Muestreo, Profundidad de Buffer y Uso de BSRAM

- **Reloj de muestreo (*Sample Clock*):** puede seleccionarse cualquier reloj del diseño (soporta captura por flanco de subida o de bajada) `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 26 | Origen: Local]`.
- **Buffer de captura y ventanas:** las profundidades seleccionables alcanzan `1024`, `2048`, `4096`, `8192`, `16384`, `32768` o `65536` muestras, divisibles en **1 a 8 ventanas** (*Windows Number*) con posición configurable de disparo (*Trigger Position*) `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 28 | Origen: Local]`.
- **Consumo de BSRAM en disparo dinámico:** al habilitar la casilla **`Dynamic`** en expresiones de disparo, cada nivel de disparo (`Trigger Level = N`) consume **`N` bloques BSRAM** adicionales `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 25 | Origen: Local]`.
- **Sesión JTAG y guardado:** GAO puede descargar directamente el *bitstream* (`Enable Programmer`) con `IRCode = 8` para dispositivos Gowin (admite cadenas JTAG mixtas) y guardar la configuración de vista en `*.analyzer_prj` `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 40 | Origen: Local]`, `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 41 | Origen: Local]`.

### 2.3 Exportación de Formas de Onda y Consejos con Relojes Generados

- **Formatos soportados:** **`CSV`**, **`VCD`** y **`PRN`** (`CSV`/`PRN` importables en MATLAB; `VCD` importable en ModelSim o GTKWave) `[SUG114-2.5E_Gowin Analyzer Oscilloscope User Guide.pdf | Página 52 | Origen: Local]`.
- **Consejos prácticos para relojes generados (`rPLL`/`CLKDIV`):**
  1. Asegúrate de que el reloj de muestreo sea síncrono al dominio observado y esté estable (`LOCK == 1`) antes de armar la captura; de lo contrario, el puerto JTAG no recibirá muestras válidas.
  2. Si sintetizas señales combinacionales que la optimización de GowinSynthesis fusiona, márcalas con `/* synthesis syn_keep = 1 */` (o `syn_preserve = 1` en registros) `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 47 | Origen: Local]`, `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 53 | Origen: Local]` para evitar errores **`PR1011`** al instrumentar GAO `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 100 | Origen: Local]`.

---

## 3. Diagnóstico de Errores y Mensajes de Gowin EDA (`SUG937`)

### 3.1 Taxonomía Oficial de Prefijos (`SUG937-1.01E`)

En el manual oficial de mensajes de Gowin EDA aparecen los siguientes **9 prefijos de código** `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 4 | Origen: Local]`, `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 8 | Origen: Local]`, `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 9 | Origen: Local]`:

| Prefijo | Etapa / Subsistemas | Ejemplo en `SUG937` |
| :---: | :--- | :--- |
| **`AG`** | GowinSynthesis — análisis de grafo / lazos combinacionales | `AG0100`, `AG0101` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 10 | Origen: Local]` |
| **`CK`** | GowinSynthesis — chequeo de relojes / restricciones | `CK0013`, `CK2027` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 4 | Origen: Local]` |
| **`CT`** | GowinSynthesis — chequeo de contexto/tipos | `CT1000`, `CT1003` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 6 | Origen: Local]` |
| **`CV`** | GowinSynthesis — validación de código HDL | `CV0003`, `CV0005` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 4 | Origen: Local]` |
| **`EX`** | GowinSynthesis — elaboración/extracción RTL | `EX2664`, `EX3628` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 5 | Origen: Local]`, `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 6 | Origen: Local]` |
| **`IF`** | GowinSynthesis — inferencia / interfaz | `IF0003` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 6 | Origen: Local]` |
| **`PA`** | *Place & Route* — análisis/parseo de *netlist* y pines | `PA1010`, `PA2056` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 82 | Origen: Local]`, `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 95 | Origen: Local]` |
| **`PR`** | *Place & Route* — colocación, ruteo, relojes y GAO | `PR0026`–`PR0029`, `PR1011`, `PR1014`, `PR2061`–`PR2070` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 100 | Origen: Local]`, `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 104 | Origen: Local]` |
| **`TA`** | *Timing Analyzer* (STA) — validación de `.sdc` | `TA1001`, `TA1004`, `TA1006` `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 106 | Origen: Local]` |

### 3.2 Análisis del Error **`PR2017`** (*Dual-Purpose Pin*)

> [!IMPORTANT]
> **Nota de trazabilidad:** El código **`PR2017`** **no** figura en la edición `SUG937-1.01E` del índice local (que cubre los mensajes de síntesis y *Place & Route* hasta `PR2070` sin entrada para `PR2017`). Sin embargo, sí está documentado en el **`README.md`** del repositorio (`When you meet error code PR2017, just enable corresponding IO as regular IO.`) y en versiones posteriores de Gowin EDA.

- **Causa raíz:** un puerto de usuario está asignado mediante `IO_LOC` en el `.cst` a un pin físico dedicado de configuración (`READY`, `DONE`, `RECONFIG_N`, `SSPI`, `MSPI`, `JTAG`, etc.) sin haber autorizado su reutilización `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 19 | Origen: Local]`.
- **Acción correctiva:** en Gowin EDA abre **`Project > Configuration > Dual Purpose Pin`** y activa la casilla **`Use <pin> as regular IO`** para el grupo correspondiente (`DONE`, `READY`, `MSPI`, `SSPI`, `JTAG` o `RECONFIG_N`), luego vuelve a ejecutar *Place & Route* `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 20 | Origen: Local]`.

### 3.3 Tabla de Mensajes Frecuentes Verificados (`SUG937`)

| Código | Severidad | Causa raíz verificada | Acción correctiva | Fuente |
| :--- | :---: | :--- | :--- | :--- |
| **`AG0100`** | WARN | Lazo lógico combinacional (una señal se realimenta a sí misma sin registro) | Reescribe la lógica rompiendo el lazo combinacional o inserta un flip-flop | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 10 | Origen: Local]` |
| **`EX2664`** | WARN | Variable leída antes de ser asignada en `always @*` / `always_comb` (riesgo de *mismatch* simulación/síntesis) | Asigna un valor por omisión al inicio del bloque combinacional | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 29 | Origen: Local]` |
| **`PA1010`** | WARN | Pin de una instancia primitiva desconectado (*dangling pin*) | Conecta la señal correspondiente o ignora solo si se dejó sin usar a propósito | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 82 | Origen: Local]` |
| **`PA2056`** | ERROR | Nombre de pin inexistente en una instancia primitiva (ej. `I4` en una `LUT4`) | Corrige el mapeo de puertos conforme a la librería de primitivas Gowin | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 95 | Origen: Local]` |
| **`PR0027` / `PR0028`** | ERROR | Instancia no soportada conectada a `CLKIN` o `CLKFB` de un PLL/DLL | Conecta `CLKIN`/`CLKFB` solo a fuentes válidas (`IBUF` dedicado o realimentación permitida) | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 100 | Origen: Local]` |
| **`PR1011`** | ERROR | GAO no puede capturar una señal porque no existe ruta física disponible (ej. acarreo interno `COUT`) | Captura señales equivalentes del nivel anterior/posterior o agrega `syn_keep` en una señal enrutable | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 100 | Origen: Local]`, `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 101 | Origen: Local]` |
| **`PR1014`** | WARN | Una señal de reloj usa ruteo genérico por una restricción, causando *delay* o *skew* excesivo | Reasigna el pin de entrada a un pin GCLK dedicado o corrige `CLOCK_LOC` | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 102 | Origen: Local]` |
| **`PR2064` / `PR2065`** | ERROR | El buffer que alimenta `DHCENC` o `DLLDLY` no está ubicado en un pin `GCLK` | Reubica el buffer de reloj en un pin `GCLK` válido | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 104 | Origen: Local]` |
| **`PR2066`** | ERROR | Los `IOLOGIC` en un lado del chip requieren más de dos redes `HCLK` | Redistribuye los pines de alta velocidad o comparte fuente `HCLK` | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 104 | Origen: Local]`, `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 105 | Origen: Local]` |
| **`TA1001`** | WARN | Falta `-name` u objeto fuente en `create_clock` | Añade `-name <clk>` y `[get_ports {<clk>}]` al `.sdc` | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 106 | Origen: Local]` |
| **`TA1004` / `TA1006`** | WARN | Los flancos de `-waveform` exceden `-period` o no son monótonamente crecientes | Corrige `-waveform {rise fall}` dentro de `[0, period)` y con `rise < fall` | `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 106 | Origen: Local]` |

---

## 4. Diseño e Integración de Memoria **DDR3** (`TN662`)

La tarjeta de referencia de Gowin `TN662` está basada exactamente en **`GW2A-18 PG256`** conectado a una memoria DDR3 **`MT41J128M16`** (16 bits de datos, encapsulado FBGA de 96 pines) `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 12 | Origen: Local]`, lo cual coincide con la **DDR3 integrada en el módulo Core de la Tang Primer 20K**.

### 4.1 Requisitos Eléctricos, Bancos y Modo 1:4

- **Pines requeridos:** **47 E/S** (46 si `CS#` se fija a tierra) `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 12 | Origen: Local]`, distribuidos en `DQ[15:0]`, `LDQS/LDQS#`, `LDM`, `UDQS/UDQS#`, `UDM`, `CK/CK#`, `CKE`, `A[13:0]`, `BA[2:0]`, `CS#`, `RAS#`, `CAS#`, `WE#`, `ODT` `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 13 | Origen: Local]`.
- **Modo 1:4 de alta velocidad:** con reloj interno de **100 MHz** y reloj de E/S de **400 MHz**, cada línea opera a **800 Mbps**. Todos los pines DDR3 (tanto *single-ended* como diferenciales) ocupan un par diferencial en la FPGA (44 pares en **`Bank4`, `Bank5` y `Bank6`**) `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 14 | Origen: Local]`.
- **Voltajes:** núcleo FPGA a **`1.0 V`**; **`Bank4`, `Bank5` y `Bank6` a `1.5 V`** (`SSTL15`); **`VREFCA`, `VREFDQ` y terminación `VTT` a `0.75 V`** `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 15 | Origen: Local]`, `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 16 | Origen: Local]`.
- **Terminación e impedancia (`ODT`):**
  - Bus `DQ/DQS`: utiliza **ODT interno** de la DDR3 (no requiere resistencia externa). En **escritura**, `ODT = 60 Ω`; en **lectura**, ODT se desactiva y se selecciona impedancia de manejo de **`34 Ω` o `40 Ω`** `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 31 | Origen: Local]`.
  - Líneas `ADDR/CMD/CNTRL`: se recomienda terminación a `VTT` de **`49.9 Ω`** (rango 40–60 Ω) para mejorar integridad de señal `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 19 | Origen: Local]`, `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 31 | Origen: Local]`.
  - Reloj diferencial `CK/CK#`: terminación diferencial de **`100 Ω`** `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 19 | Origen: Local]`.

### 4.2 Desacoplo, Ruteo y Emparejamiento de Longitud

- **Desacoplo:** condensadores de **`100 nF` a `1 µF`** para `VDD/VSS` y `VDDQ/VSSQ` colocados en las cuatro esquinas lo más cerca posible del encapsulado, con vías cortas (< **8 mil**) y trazos de alimentación anchos (**20 mil** recomendados) `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 25 | Origen: Local]`, `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 26 | Origen: Local]`.
- **Espaciado y plano de referencia:** plano de referencia continuo sin ranuras ni huecos; espaciado intra-grupo **S1 = 12 mil** promedio (8 mil mín.) e inter-grupo **S2 = 20 mil** (8 mil mín.) `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 29 | Origen: Local]`, `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 31 | Origen: Local]`.
- **Longitud y emparejamiento (*Equal Length*):** longitud total ideal ≤ **1000 mil** (~2.5 cm; diseño de referencia ~**1200 mil**). Para 800 MHz (periodo 625 ps, retardo ~165 ps/pulgada), mantener tolerancia intra-grupo dentro del **1 % del periodo** (`6.25 ps ≈ 40 mil`, es decir **`±20 mil`**) usando el mismo número y parámetros de vías `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 29 | Origen: Local]`, `[TN662-1.1E_Gowin FPGA-based DDR2&DDR3 Hardware Design Reference Manual.pdf | Página 30 | Origen: Local]`.

### 4.3 Consideraciones para la Tang Primer 20K y Checklist PCB/RTL

En la **Tang Primer 20K**, la memoria DDR3 de **128 MB** ya viene ruteada sobre el módulo Core (conectada a los bancos correspondientes del `GW2A-18C`), por lo que el usuario **no** requiere diseñar el PCB de alta velocidad pero **sí** debe respetar las restricciones del controlador **DDR3 Memory Interface (`DDR3MI`)**:

- [ ] **Toolchain propietario:** los proyectos con DDR3 (`DDR-test/`, `Cam2HDMI/`) dependen del IP cifrado de Gowin (`DDR3MI`), no soportado por `yosys`/`nextpnr-himbaechel`.
- [ ] **Reloj de memoria (`rPLL`):** verifica que `mem_pll` / `gowin_rpll` genere ~400 MHz (`398.25 MHz` en `DDR-test/LicheeTang20K_DDR_Test/src/gowin_rpll/gowin_rpll.v`) y espera `pll_lock` antes de liberar reset al controlador.
- [ ] **Pines y estándares fijos:** no reasignes ningún pin de los bancos de DDR3 en el `.cst` ni cambies `IO_TYPE` o `VREF` generados por el IP Core.
- [ ] **Dominio de usuario:** opera la interfaz de aplicación a **100 MHz** (relación 1:4) e incluye sincronización FIFO si transfieres píxeles/datos desde dominios externos (como cámara o HDMI).
- [ ] **Calibración `init_calib_complete`:** bloquea lecturas/escrituras hasta confirmar que la calibración de inicialización DDR3 terminó.
- [ ] **Verificación en PCB propio (si diseñas carrier/placa):** valida `VDD/VDDQ = 1.5 V`, `VREF/VTT = 0.75 V`, `49.9 Ω` en `ADDR/CMD`, `100 Ω` en `CK/CK#`, desacoplo `100 nF` y tolerancia `±20 mil`.

---

## 5. Interfaces y Acoplamiento **MIPI D-PHY** (`TN100`)

La capa física **MIPI D-PHY** (usada en **CSI** para cámaras y **DSI** para pantallas) alterna entre dos modos eléctricos `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 1 | Origen: Local]`:

- **Modo HS (*High-Speed*):** baja excursión diferencial (**~200 mV** nominal) para transmisión de datos de alta velocidad.
- **Modo LP (*Low-Power*):** alta excursión *single-ended* (**1.2 V** nominal) para señales de control.

### 5.1 Parámetros DC Oficiales y Compatibilidad en FPGAs Gowin

Gowin resuelve el acoplamiento externo combinando pines **`LVCMOS12`** (modo LP) y **`LVDS25`** (modo HS mediante red resistiva externa) `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 2 | Origen: Local]`:

| Parámetro / Modo | Mínimo | Nominal | Máximo | Unidades | Fuente |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **LP TX `Voh` / `Vol`** | `1.1` / `-50 mV` | `1.2` / — | `1.3` / `50 mV` | V / mV | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 2 | Origen: Local]` |
| **LP TX `Zolp`** | — | `110` | — | Ω | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 2 | Origen: Local]` |
| **HS TX `Vcmtx` (modo común)** | `150` | `200` | `250` | mV | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 2 | Origen: Local]` |
| **HS TX `Vod` (diferencial)** | `140` | `200` | `270` | mV | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 2 | Origen: Local]` |
| **HS RX `Vcmrx` (modo común)** | `70` | — | `330` | mV | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 3 | Origen: Local]` |
| **HS RX `Vidth` / `Vidtl`** | `-70` (`Vidtl`) | — | `70` (`Vidth`) | mV | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 3 | Origen: Local]` |
| **HS RX `Zid` (impedancia dif.)** | `80` | `100` | `125` | Ω | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 3 | Origen: Local]` |
| **Gowin `LVCMOS12` `Vil_max` / `Vih_min`** | `0.42` (`Vil_max`) | — | `0.78` (`Vih_min`) | V | `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 3 | Origen: Local]` |

### 5.2 Topología de Emparejamiento Resistivo y Aplicabilidad en `GW2A-18`

Cuando la FPGA actúa como **transmisor MIPI**, `TN100` recomienda la siguiente red resistiva dual cerca del receptor `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 4 | Origen: Local]`:

- Un par **`LVDS25`** (corriente diferencial de `3.5 mA`) se acopla al receptor mediante resistencias serie/terminación de **`100 Ω`** en cada línea (generando una excursión diferencial de `0 mV ~ 400 mV` antes de la atenuación del PCB).
- Dos pines **`LVCMOS12`** se conectan a las mismas líneas:
  - En **modo HS:** `LVDS25` transmite los datos diferenciales y `LVCMOS12` mantiene salida constante en **`0`**.
  - En **modo LP:** `LVDS25` pasa a **alta impedancia** y los pines `LVCMOS12` controlan las transiciones de `1.2 V`.
- La propia red de **`100 Ω`** actúa también como terminación de alta velocidad; colócala **lo más cerca posible de los terminales** y ajústala según la impedancia real del PCB `[TN100-1.0E_MIPI Interface Matching Solutions Based on GOWINSEMI FPGA.pdf | Página 4 | Origen: Local]`.

> [!WARNING]
> **Aplicabilidad en la Tang Primer 20K Dock (`GW2A-18C`):** `GW2A-18C` **no** dispone de transceptores D-PHY nativos dedicados en el silicio PG256; por ello, las cámaras incluidas en los ejemplos del repositorio (`Cam2HDMI/`) utilizan interfaz paralela **DVP** (OV5640) o requieren una red externa pasiva conforme a `TN100` con bancos configurados a **`1.2 V`** (para `LVCMOS12`) y **`2.5 V`** (para `LVDS25`). Verifica en el esquemático de la Dock el voltaje real (`VCCIO`) de los bancos expuestos en los conectores **FPC/PMOD** antes de conectar un sensor CSI o pantalla DSI.
