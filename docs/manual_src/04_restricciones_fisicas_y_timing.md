# Restricciones Físicas (`.cst`) y de Temporización (`.sdc`)

Este capítulo detalla la sintaxis oficial y las buenas prácticas para restringir la colocación física (`.cst`), los atributos eléctricos de E/S, la asignación de relojes y el **Análisis Estático de Temporización (STA)** mediante archivos `.sdc` en la tarjeta **Sipeed Tang Primer 20K Dock (FPGA Gowin `GW2A-LV18PG256C8/I7`)**.

> [!NOTE]
> Las referencias `[Archivo | Página X | Origen: Local]` remiten directamente a los manuales oficiales de Gowin (`SUG935`, `SUG940`, `SUG113`, `UG290` y `SUG100`) en el índice documental local. Los ejemplos con `H11`, `T10` y `C13` provienen del archivo corregido y verificado `practicas/01_blink/blink_dock.cst` del propio repositorio (`D-02` resuelto).

---

## 1. Restricciones Físicas (`.cst`) (`SUG935`)

El archivo **`.cst`** (*Constraints*) asigna puertos de nivel superior a pines físicos del encapsulado, define sus propiedades eléctricas (`IO_PORT`), ubica primitivas internas (`INS_LOC`, `GROUP`) y fuerza redes de reloj global (`CLOCK_LOC`) `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 69 | Origen: Local]`.

### 1.1 Restricciones de Ubicación de Pines: `IO_LOC`

**Sintaxis oficial** `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 69 | Origen: Local]`:

```tcl
IO_LOC "<obj_name>" <obj_location> [exclusive];
```

- **`obj_name`:** nombre del puerto *top-level* o buffer (`IBUF`/`OBUF`). Si es un identificador escapado (comienza con `\` y termina con espacio), debe ir entre comillas dobles `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 69 | Origen: Local]`.
- **`obj_location`:** uno o varios pines separados por comas (en caso de lista, *Place & Route* elige uno disponible) `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 70 | Origen: Local]`.
- **`exclusive` (opcional):** reserva el o los pines indicados exclusivamente para `obj_name` `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 69 | Origen: Local]`.

```tcl
IO_LOC "clk"   H11;                 // Pin único fijo
IO_LOC "io_1"  A1, B14, A15;        // Lista candidata (PnR escoge uno)
IO_LOC "rst_n" T10 exclusive;       // Pin reservado exclusivamente para rst_n (S0, BANK3, 3.3 V)
```

### 1.2 Atributos Eléctricos de Puerto: `IO_PORT`

**Sintaxis oficial** (permite múltiples pares `atributo = valor` separados por espacios en una misma línea) `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 70 | Origen: Local]`:

```tcl
IO_PORT "<port_name>" <atributo>=<valor> [<atributo>=<valor> ...];
```

Atributos verificados en `SUG935` y `SUG113`:

| Atributo | Función | Ejemplos / Valores documentados | Fuente |
| :--- | :--- | :--- | :--- |
| **`IO_TYPE`** | Estándar eléctrico del pin (convierte `IBUF` a `TLVDS_IBUF` si se asigna `LVDS25`) | `LVTTL33`, `LVCMOS33`, `LVCMOS18D`, `LVDS25`, `SSTL25_I`, `SSTL15` | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 70 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 71 | Origen: Local]`, `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 21 | Origen: Local]` |
| **`PULL_MODE`** | Resistencia interna de polarización | `UP`, `DOWN`, `KEEPER`, `NONE` | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 71 | Origen: Local]`, `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 21 | Origen: Local]` |
| **`DRIVE`** | Corriente/capacidad de manejo de salida | `8`, `12` (según estándar de E/S y datasheet) | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 70 | Origen: Local]`, `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 21 | Origen: Local]` |
| **`SLEW_RATE`** | Pendiente de transición de salida | `FAST`, `SLOW` | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 71 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 43 | Origen: Local]` |
| **`OPEN_DRAIN`** | Salida en drenador abierto (*open drain*) | `ON` / `OFF` (editable desde menú contextual en FloorPlanner) | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 43 | Origen: Local]` |
| **`HYSTERESIS`** | Histéresis (*Schmitt trigger*) en entrada | Configurado en FloorPlanner (`Hysteresis`) | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 43 | Origen: Local]` |
| **`PCI_CLAMP`** | Diodo de sujeción de protocolo PCI | Configurado en FloorPlanner (`PCI Clamp`) | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 43 | Origen: Local]` |
| **`VREF`** | Voltaje de referencia para estándares SSTL/HSTL | Asociado a un pin declarado con `USE_VREF_DRIVER` | `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 78 | Origen: Local]` |
| **`Diff_RESISTOR`** | Resistencia diferencial interna de terminación | `OFF` o `ON` (100 Ω) | `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 22 | Origen: Local]` |

> [!NOTE]
> `BANK_VCCIO` se gestiona como propiedad de banco físico en **FloorPlanner** / `UG289` (*Programmable IO User Guide*) más que como atributo listado en el Apéndice A.2 de `SUG935-1.3E`. Consulta siempre el esquema eléctrico de la Tang Primer 20K Dock para confirmar el voltaje real (`VCCIO`) de cada banco antes de fijar `IO_TYPE`.

### 1.3 Restricciones de Primitivas, Grupos, `VREF` y Redes de Reloj

#### Ubicación de primitivas: `INS_LOC`

Permite fijar instancias de `LUT`, `BSRAM`, `SSRAM`, `DSP`, `PLL`, `DQS`, `DCS`/`DQCE` y `CLKDIV`/`DLLDLY` `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 71 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 72 | Origen: Local]`:

```tcl
// LUT / rango de grilla (RxCy[0-3][A-B])
INS_LOC "lut7_name"  R5C15;
// PLL izquierda / derecha
INS_LOC "pll_inst"   PLL_L[0];
// BSRAM y DSP
INS_LOC "ram_inst"   BSRAM_R10[0];
INS_LOC "mult_name"  DSP_R19[1][A];
// Cuadrantes para DCS / DQCE en familia Arora (4 cuadrantes)
INS_LOC "dcs_name"   TOPLEFT;      // TOPLEFT | TOPRIGHT | BOTTOMLEFT | BOTTOMRIGHT
// Lados HCLK para CLKDIV / DLLDLY
INS_LOC "clkdiv_0"   TOPSIDE[0];   // TOPSIDE[0-1] | BOTTOMSIDE[0-1] | LEFTSIDE[0-1] | RIGHTSIDE[0-1]
```

*(Sintaxis verificada en `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 72 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 74 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 79 | Origen: Local]` — nota sobre cuadrantes Arora — y `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 81 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 82 | Origen: Local]`.)*

#### Agrupación de primitivas: `GROUP` y `GRP_LOC`

Útil para agrupar bloques críticos de un mismo dominio o módulo y confinarlos a una región rectangular `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 75 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 76 | Origen: Local]`:

```tcl
GROUP grp_ctrl = { "ins_1" "ins_2" "ins_3" } exclusive;
GROUP grp_ctrl += { "io_1" "io_2" };
GRP_LOC grp_ctrl R[1:3]C[1:4] exclusive;
```

#### Referencia externa: `USE_VREF_DRIVER`

Requerida al utilizar entradas *single-ended* o bidireccionales con estándar `SSTL`/`HSTL` (el pin elegido debe contar con recurso `IOLOGIC`) `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 78 | Origen: Local]`:

```tcl
USE_VREF_DRIVER vref_pin;
IO_PORT "port_1" IO_TYPE=SSTL25_I VREF=vref_pin;
```

#### Asignación a redes de reloj global: `CLOCK_LOC` / `NET_LOC`

Controla si una red usa uno de los **8 `BUFG`** (`BUFG[0-7]`), **`BUFS`** o ruteo local (`LOCAL_CLOCK`) y sobre qué tipo de *fanout* (`CLK`, `CE`, `SR`, `LOGIC`) `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 80 | Origen: Local]`, `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 81 | Origen: Local]`:

```tcl
CLOCK_LOC "sys_clk"  BUFG[0] = CLK;
CLOCK_LOC "rst_net"  BUFG    = CLK|CE;
CLOCK_LOC "ce_net"   BUFS    = CE;
CLOCK_LOC "slow_net" LOCAL_CLOCK;
```

> [!TIP]
> **Reserva de pines y `IOB_LOC`/`IOLOGIC`:** En `SUG935` puedes consultar también *Resource Reservation Constraints* (`LOC_RESERVE`, sección A.5) para migración de dispositivos `[SUG935-1.3E_Gowin Design Physical Constraints User Guide.pdf | Página 5 | Origen: Local]`, `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 23 | Origen: Local]`. Los elementos `IOBLOGIC` se agrupan e incluyen junto con buffers/LUTs dentro de `GROUP` o ubicaciones `INS_LOC` de `SUG935`.

### 1.4 Pines de Propósito Dual y Compatibilidad con `nextpnr-himbaechel`

En la familia **Arora (`GW2A-18C`)**, los pines de configuración (`MODE[2:0]`, `READY`, `DONE`, `RECONFIG_N`, `SSPI`, `MSPI`, `JTAG`, `CPU` y `SERIAL`) pueden reutilizarse como GPIO tras la configuración `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 16 | Origen: Local]`, `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 19 | Origen: Local]`:

- **En Gowin EDA:** habilita la casilla correspondiente en `Project > Configuration > Dual Purpose Pin` para evitar errores de colocación como **`PR2017`** (ver Capítulo 5) `[UG290-2.3E_Gowin FPGA Products Programming and Configuration Guide.pdf | Página 20 | Origen: Local]`.
- **Diferencias prácticas con `nextpnr-himbaechel` (OSS CAD Suite):** el flujo abierto (`nextpnr-himbaechel --vopt cst=<archivo.cst>`) consume un subconjunto limpio del formato `.cst` orientado principalmente a `IO_LOC` y `IO_PORT` (como en `practicas/01_blink/blink_dock.cst` y `practicas/01_blink/Makefile`).

```tcl
// Ejemplo real corregido y verificado en practicas/01_blink/blink_dock.cst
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

> [!WARNING]
> Las directivas avanzadas exclusivas de Gowin (`GROUP`/`GRP_LOC`, `CLOCK_LOC`, `USE_VREF_DRIVER` o ciertos atributos `IO_PORT` poco comunes) no siempre tienen soporte equivalente en `nextpnr-himbaechel`. Mantén archivos `.cst` portables (solo `IO_LOC`/`IO_PORT` estándar) cuando necesites compilar el mismo proyecto en ambas herramientas, y verifica el soporte de pines duales de la familia `GW2A-18C` en la versión instalada de *OSS CAD Suite*.

---

## 2. Restricciones de Temporización (`.sdc`) (`SUG940`)

El lenguaje `.sdc` (*Synopsys Design Constraints*) de Gowin permite describir relojes base y generados, retardos externos en E/S y excepciones de trayectoria `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 64 | Origen: Local]`. Admite comodines `?` (un carácter) y `*` (cero o más caracteres).

### 2.1 Fundamentos de Análisis Estático de Temporización (STA)

En el modelo básico de STA, un registro emisor (`REG1`) lanza datos en el **`launch edge`** y el registro receptor (`REG2`) los captura en el **`latch edge`** `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 13 | Origen: Local]`. Se evalúan cuatro tipos de rutas `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 14 | Origen: Local]`:

1. **`I2R`:** puerto de entrada → celda secuencial.
2. **`R2R`:** celda secuencial → celda secuencial.
3. **`R2O`:** celda secuencial → puerto de salida.
4. **`I2O`:** puerto de entrada → puerto de salida (combinacional pura).

Comprobaciones principales ejecutadas por el STA de Gowin `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 15 | Origen: Local]`:

- **Setup time:** tiempo mínimo que el dato debe permanecer estable **antes** del flanco activo.
- **Hold time:** tiempo mínimo que el dato debe permanecer estable **después** del flanco activo.
- **Recovery time:** tiempo mínimo estable **antes** del flanco activo al liberar un set/reset asíncrono.
- **Removal time:** tiempo mínimo estable **después** del flanco activo al liberar un set/reset asíncrono.
- **MPW (*Minimum Pulse Width*):** ancho mínimo de pulso alto/bajo reconocible por el flip-flop.

### 2.2 Lectura del Reporte de Timing Analyzer

El reporte HTML se organiza en **Timing Summaries** y **Timing Details** `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 47 | Origen: Local]`:

- **STA Tool Run Summary:** conteo de *endpoints* de subida/bajada y número de *endpoints* violados en Setup y Hold `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 48 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 49 | Origen: Local]`.
- **Clock Summary:** relojes base y generados (periodo y frecuencia). *Por defecto, si falta `.sdc`, Gowin asume **100 MHz** para la familia Arora* `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 49 | Origen: Local]`.
- **Max Frequency Summary:** frecuencia máxima alcanzable y nivel lógico (*Logic Level*) de la ruta crítica `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 50 | Origen: Local]`.
- **Total Negative Slack Summary (TNS):** suma del *slack* negativo de todos los *endpoints* que incumplen tiempo por reloj y tipo de análisis (Setup/Hold) `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 50 | Origen: Local]`.
- **Path Slacks Table:** lista por defecto hasta **25 rutas** con peor *slack* (`Path Slack = Data Required Time - Data Arrival Time`; un valor negativo indica violación) `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 50 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 52 | Origen: Local]`. El **WNS** (*Worst Negative Slack*) corresponde al *slack* más negativo reportado en esa tabla.

### 2.3 Referencia de Comandos SDC Verificados (`SUG940`)

| Comando | Parámetros clave verificados | Propósito | Página |
| :--- | :--- | :--- | :--- |
| **`create_clock`** | `-period <ns> [-name <clk>] [-waveform {r f}] <objects> [-add]` | Define un reloj primario (periodo en ns; `-add` permite múltiples relojes en un mismo puerto) | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 64 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 65 | Origen: Local]` |
| **`create_generated_clock`** | `[-name <clk>] -source <pin> [-divide_by N] [-multiply_by N] [-duty_cycle %] [-phase deg] [-invert] [-edges {...}] <objects>` | Declara relojes derivados de `rPLL`, `CLKDIV` o divisores internos | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 66 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 68 | Origen: Local]` |
| **`set_clock_groups`** | `[-asynchronous \| -exclusive] -group [get_clocks {...}] ...` | Declara dominios sin relación de fase o mutuamente excluyentes | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 71 | Origen: Local]` |
| **`set_input_delay`** | `-clock <clk> [-clock_fall] [-rise\|-fall] [-max\|-min] [-add_delay] <ns> <port_list>` | Modela el retardo externo de llegada hacia entradas (`I2R`) | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 71 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 72 | Origen: Local]` |
| **`set_output_delay`** | `-clock <clk> [-clock_fall] [-rise\|-fall] [-max\|-min] [-add_delay] <ns> <port_list>` | Modela el tiempo requerido externo desde salidas (`R2O`) | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 73 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 74 | Origen: Local]` |
| **`set_false_path`** | `[-from ...] [-to ...] [-through ...] [-setup\|-hold]` | Excluye rutas estáticas, de reset asíncrono o CDC del análisis STA | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 77 | Origen: Local]` |
| **`set_multicycle_path`** | Parámetros `-start/-end`, `-setup/-hold`, `-from/-to/-through`, `<N>` | Relaja Setup/Hold en rutas que operan en más de 1 ciclo de reloj | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 77 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 78 | Origen: Local]` |
| **`set_max_delay` / `set_min_delay`** | `[-from ...] [-to ...] [-through ...] <ns>` | Fija cota superior (afecta Setup) o inferior (afecta Hold) de retardo | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 74 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 75 | Origen: Local]` |
| **`set_clock_uncertainty`** | `<ns> [-from/-rise_from/-fall_from] [-to/-rise_to/-fall_to] [-setup\|-hold]` | Añade margen de *jitter*/incertidumbre entre relojes | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 70 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 71 | Origen: Local]` |
| **`set_clock_latency`** | `-source [-rise\|-fall] [-late\|-early] [-clock <clk>] <ns> <objects>` | Modela la latencia de la fuente de reloj externa | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 68 | Origen: Local]`, `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 69 | Origen: Local]` |
| **`report_timing`** | `[-setup\|-hold\|-recovery\|-removal] [-max_paths N]` | Genera el reporte detallado para depurar rutas específicas | `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 80 | Origen: Local]` |

> [!CAUTION]
> **Errores frecuentes en `create_clock`:** siempre especifica el objeto fuente (`[get_ports {clk}]`) y verifica que `-waveform {rise fall}` esté dentro de un solo periodo y en orden estrictamente creciente; de lo contrario, el analizador emite las advertencias **`TA1001`**, **`TA1004`** o **`TA1006`** `[SUG937-1.01E_Gowin Software User Messages Reference.pdf | Página 106 | Origen: Local]`.

### 2.4 Plantilla `.sdc` Lista para la Tang Primer 20K Dock

Esta plantilla parte del reloj maestro real de **27 MHz** (pin `H11`, periodo `1 / 27 MHz = 37.037 ns`, consistente con `HDMI/src/dk_video.sdc` que redondea a `37.04 ns`) y contempla un `rPLL` ejemplo (`27 MHz → 99 MHz` = `11/3 × 27 MHz`) junto con un dominio asíncrono externo.

```tcl
// =========================================================================
// Plantilla de restricciones de temporización (.sdc)
// Tarjeta: Sipeed Tang Primer 20K Dock (GW2A-LV18PG256C8/I7)
// Basada en la sintaxis oficial de Gowin SUG940-1.3E
// =========================================================================

// 1. Reloj maestro de placa: 27.000 MHz en pin H11 (periodo = 37.037 ns)
create_clock -name sys_clk -period 37.037 -waveform {0 18.518} [get_ports {clk}]

// 2. Reloj generado por rPLL interno (ejemplo: 27 * 11 / 3 = 99.000 MHz)
create_generated_clock -name pll_99m \
    -source [get_ports {clk}] \
    -multiply_by 11 -divide_by 3 \
    [get_pins {u_pll/rpll_inst/CLKOUT}]

// 3. Reloj externo asíncrono opcional (ej. PCLK de cámara o bus periférico)
// create_clock -name ext_pclk -period 41.667 [get_ports {cam_pclk}]

// 4. Grupos de relojes asíncronos (evita análisis falso entre dominios CDC)
// set_clock_groups -asynchronous \
//     -group [get_clocks {sys_clk pll_99m}] \
//     -group [get_clocks {ext_pclk}]

// 5. Incertidumbre de reloj (margen de jitter para el reloj generado)
set_clock_uncertainty 0.200 -setup -to [get_clocks {pll_99m}]
set_clock_uncertainty 0.100 -hold  -to [get_clocks {pll_99m}]

// 6. Retardos de entrada/salida (ajustar según datasheet del periférico)
// set_input_delay  -clock sys_clk -max 4.000 [get_ports {din[*]}]
// set_input_delay  -clock sys_clk -min 1.000 [get_ports {din[*]}]
// set_output_delay -clock sys_clk -max 4.000 [get_ports {dout[*]}]
// set_output_delay -clock sys_clk -min 0.500 [get_ports {dout[*]}]

// 7. Falsos caminos para señales humanas/asíncronas (pulsadores, LEDs, reset)
set_false_path -from [get_ports {rst_n}]
set_false_path -to   [get_ports {led*}]
```

> [!TIP]
> Para generar el reporte de rutas específicas tras *Place & Route*, ejecuta `report_timing -setup -max_paths 25` o consulta directamente el archivo `impl/pnr/<proyecto>.tr.html` desde el panel *Process* de Gowin EDA `[SUG940-1.3E_Gowin Design Timing Constraints User Guide.pdf | Página 52 | Origen: Local]`.
