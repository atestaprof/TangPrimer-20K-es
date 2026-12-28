# Glosario Técnico y Convenciones Terminológicas

Este glosario consolida la terminología de hardware, diseño RTL, síntesis lógica, restricciones físicas, temporización estática, depuración en chip y periféricos empleada a lo largo del manual de la **Sipeed Tang Primer 20K Dock (`GW2A-LV18PG256C8/I7`)**.

## 1. Criterios Editoriales y Uso de Extranjerismos

Con el objetivo de mantener rigor académico y legibilidad técnica en español, este manual adopta las siguientes convenciones ortotipográficas:

1. **Extranjerismos crudos en cursiva:** Los vocablos técnicos ingleses sin adaptación gráfica recogida en el *Diccionario de la lengua española* (DLE) de la RAE se escriben en cursiva en su primera mención o en prosa técnica: *bitstream*, *latch*, *clock*, *pinout*, *slack*, *testbench*, *skew*, *netlist*, *endpoint*, *floorplanning*, *pull-up*, *pull-down*, *frame buffer* y *place and route*.
2. **Equivalentes españoles normalizados:** Cuando existe un término español asentado en ingeniería y aceptado por la RAE —como *síntesis*, *latencia*, *restricción*, *sincronización*, *osciloscopio*, *impedancia*, *depuración*, *periférico*, *conmutación* o *acoplamiento*—, se prefiere en redacción continua y se emplea en redonda.
3. **Siglas, acrónimos, primitivas e identificadores de hardware:** Los acrónimos técnicos en mayúsculas (`FPGA`, `FSM`, `CDC`, `STA`, `WNS`, `TNS`, `LVCMOS`, `SSTL15`) y los nombres literales de pines, archivos, comandos o primitivas (`H11`, `IO_LOC`, `rPLL`, `nextpnr-himbaechel`, `PR2017`) se escriben en tipografía monoespaciada o redonda según corresponda, conservando siempre su grafía exacta de herramienta o fabricante.

---

## 2. Verificación Léxica y Normativa (DLE - RAE)

La siguiente tabla registra los términos clave consultados directamente en el **DLE de la RAE** mediante el servidor MCP `rae` (`definir_palabra`). Las acepciones se transcriben fielmente sin alteraciones; cuando el término no figura en el diccionario o posee una acepción general ajena al uso electrónico, se indica explícitamente para justificar la convención editorial del manual.

| Término consultado | Estatus DLE (RAE) | Acepción fiel recuperada del DLE | Aplicación editorial en este manual |
| :--- | :---: | :--- | :--- |
| **acoplamiento** | Registrado | **1.a.** m. Acción y efecto de acoplar o acoplarse. **1.c.** m. Mecánica: Dispositivo que sirve para unir los extremos de dos ejes u otros elementos mecánicos. | Se emplea en redonda en sentido técnico de interconexión eléctrica o adaptación de interfaces (p. ej., *acoplamiento* MIPI D-PHY o desacoplo de alimentación). |
| ***bitstream*** | **No registrado** | *Sin entradas en el DLE de la RAE para «bitstream».* | Se mantiene en **cursiva** como extranjerismo crudo (*bitstream*); alternativamente puede explicarse como *flujo de bits de configuración* (`.fs` / `.bin`). |
| **conmutación** | Registrado | **1.** f. Acción y efecto de conmutar. *(El DLE recoge la forma general y la retórica, sin acepción específica de electrónica digital).* | Se usa en redonda para referir la transición lógica `0 ↔ 1` en entradas/salidas o en etapas de potencia y periféricos. |
| **depuración** | Registrado | **1.** f. Acción y efecto de depurar. | Se usa en redonda como equivalente natural del inglés *debugging* (p. ej., depuración en chip mediante GAO). |
| **impedancia** | Registrado | **1.b.** f. Electricidad/electrónica: Relación entre la tensión alterna aplicada a un circuito y la intensidad de la corriente producida, y que se mide en ohmios. | Se emplea en redonda en análisis de líneas de transmisión DDR3 (`ODT`, `34 Ω`/`40 Ω`/`60 Ω`) y terminación diferencial MIPI/LVDS (`100 Ω`). |
| **latencia** | Registrado | **1.d.** f. Informática: Tiempo que transcurre entre una instrucción y la respuesta correspondiente. | Se utiliza en redonda para expresar ciclos de espera en memorias DDR3, canalizaciones (*pipelines*) y buses síncronos. |
| **osciloscopio** | Registrado | **1.** m. Electricidad/electrónica: Aparato provisto de una pantalla y que sirve para representar en ella magnitudes físicas que varían rápidamente. | Se usa en redonda al describir instrumentación y analizadores lógicos internos como **GAO** (*Gowin Analyzer Oscilloscope*). |
| **periférico** | Registrado | **2.** m. Informática: Aparato auxiliar e independiente conectado a la unidad central de una computadora u otro dispositivo electrónico. | Se emplea en redonda para nombrar los subsistemas externos de la placa Dock (HDMI, Ethernet, USB, cámara, audio, MicroSD). |
| **restricción** | Registrado | **1.a.** f. Acción y efecto de restringir. **1.b.** f. Limitación o reducción impuesta... | Se usa en redonda como traducción consolidada de *constraint* para archivos físicos (`.cst`) y de temporización (`.sdc`). |
| **sincronización** | Registrado | **1.** f. Acción y efecto de sincronizar. | Se utiliza en redonda para técnicas de alineación con el dominio de reloj receptor (p. ej., doble *flip-flop* en CDC y antirrebote). |
| **síntesis** | Registrado | **1.** f. Composición de un todo por la reunión de sus partes. **3.** f. Química: Proceso de obtención de un compuesto a partir de sustancias más sencillas. | Se emplea en redonda en el sentido de ingeniería digital (transformación de HDL a *netlist* de compuertas y primitivas Gowin). |

> [!NOTE]
> **Nota de rigor léxico:** Los términos **arquitectura** y **sincronizar** no se incluyen en esta tabla debido a limitación temporal de tasa (*HTTP 429*) en la consulta externa al servicio RAE durante la compilación de este capítulo; ninguna definición ha sido inferida ni redactada fuera de las respuestas verificadas.

---

## 3. Glosario Alfabético Técnico

El siguiente catálogo reúne **73 términos técnicos** ordenados alfabéticamente y referenciados al capítulo principal donde se detallan dentro de este manual.

| Término / Acrónimo | Equivalente / Inglés | Definición Técnica | Capítulo / Ref. |
| :--- | :--- | :--- | :--- |
| **Arora** | *Gowin Arora Family (`GW2A`)* | Familia de FPGAs Gowin de gama media basada en celdas SRAM volátiles (sin Flash embebida), que incluye el dispositivo `GW2A-18C` de la Tang Primer 20K Dock. | Cap. 01, 02, 05 (`UG290`) |
| ***Bitstream*** | *Configuration Bitstream* | Secuencia binaria (`.fs` o `.bin` en Gowin; hasta 887 KBytes sin comprimir en `GW2A-18C`) que configura la matriz de LUTs, enrutamiento, registros y bloques I/O de la FPGA. | Cap. 01, 02, 05 (`UG290`) |
| **BL702** | *Bouffalo Lab `BL702C_A0-Q2I`* | Microcontrolador USB-C integrado (`U1`) en la placa Dock que actúa como puente **USB-JTAG** (programación/depuración) y **USB-UART** hacia la FPGA. | Cap. 01, 02, 06 |
| **BSRAM** | *Block Static RAM* | Bloques dedicados de memoria estática sincrónica embebida en la FPGA, utilizados para búferes FIFO, memorias de video, ROMs y captura de muestras en **GAO**. | Cap. 01, 03, 05 |
| **CDC** | *Clock Domain Crossing* | Cruce de señales entre dos dominios de reloj asíncronos o no relacionados en fase; requiere técnicas de sincronización (como doble *flip-flop* o FIFO asíncrona) para evitar metaestabilidad. | Cap. 02, 03, 04 |
| **CLKDIV / CLKDIV2** | *High-Speed Clock Divider* | Primitivas hardware de `GW2A-18C` que dividen relojes de alta velocidad sobre redes **`HCLK`** (p. ej., división entre 2 en `CLKDIV2`, o división configurable con `CALIB`/`RESETN` en `CLKDIV`). | Cap. 01, 03, 04 (`UG286`) |
| **CST** | *Gowin Physical Constraints (`.cst`)* | Archivo de texto de restricciones físicas usado por Gowin EDA y `nextpnr-himbaechel` para asignar pines (`IO_LOC`), atributos eléctricos (`IO_PORT`), ubicación de primitivas y redes de reloj. | Cap. 01, 04, 06 (`SUG935`) |
| **DAC** | *Digital-to-Analog Converter* | Conversor digital-analógico. En la Tang Primer 20K Dock se implementa con el circuito estéreo `PT8211-S` (`U10`) acompañado del amplificador `LPA4809MSF` (`U13`). | Cap. 01, 06 |
| **DCS** | *Dynamic Clock Switch* | Primitiva multiplexora de reloj libre de *glitches* en `GW2A-18C` que selecciona dinámicamente entre hasta 4 fuentes de reloj (`CLK0`–`CLK3`) mediante `CLKSEL[3:0]`. | Cap. 03, 04 (`UG286`) |
| **DDR3** | *Double Data Rate 3 SDRAM* | Memoria dinámica síncrona de doble tasa de transferencia. El módulo Core integra **128 MB** (bus de 16 bits, 47 señales en `BANK4/5/6`, estándar `SSTL15`, modo 1:4). | Cap. 01, 05, 06 (`TN662`) |
| **DONE** | *Configuration Done Pin* | Pin dedicado de salida de estado de configuración; sube a nivel lógico alto cuando la carga del *bitstream* finaliza correctamente (con CRC válido) y permanece bajo si falla. | Cap. 01, 05 (`UG290`) |
| **DOVDD** | *Digital I/O Supply Voltage* | Riel de alimentación de las entradas/salidas digitales del sensor de cámara **DVP** (`J11`), regulado localmente por `U19` en la Dock (nota de revisión `3709`/`3713`: 2.5 V vs. 2.8 V vs. 3.3 V). | Cap. 01, 06 (Rev. `3713`) |
| **DQCE** | *Dynamic Clock Enable* | Primitiva de control dinámico de habilitación (*clock gating* libre de *glitches*) sobre redes globales `GCLK0`–`GCLK5` en `GW2A-18C`, con entrada `CE` activa en alto. | Cap. 03, 04 (`UG286`) |
| **DRIVE** | *Output Drive Strength* | Atributo de `IO_PORT` en archivos `.cst` que fija la capacidad de corriente de salida del pin en miliamperios (p. ej., `4`, `8`, `12`, `16`, `24 mA` según estándar I/O y banco). | Cap. 01, 04 (`SUG935`) |
| **DSP** | *Digital Signal Processing Block* | Bloques aritméticos dedicados dentro de la FPGA (multiplicadores/acumuladores hardware) diseñados para acelerar filtrado digital, multiplicaciones y operaciones matriciales. | Cap. 01, 02, 03 |
| ***Dual-Purpose Pin*** | Pin de propósito dual / multifunción | Pin físico dedicado por defecto a tareas de configuración o JTAG (`DONE`, `READY`, `RECONFIG_N`, `MSPI`, `SSPI`, `JTAG`) que puede habilitarse como E/S de usuario tras la configuración. | Cap. 01, 02, 05 (`UG290`) |
| **DVI TX** | *Digital Visual Interface Transmitter* | Núcleo IP propietario de Gowin (`dvi_tx`) o módulo RTL que serializa señales RGB y sincronismos de video mediante codificación **TMDS** hacia el conector HDMI `J3`. | Cap. 02, 06 |
| **DVP** | *Digital Video Port* | Interfaz paralela de cámara CMOS de 8 bits más señales de sincronismo (`PCLK`, `VSYNC`, `HREF`, `XCLK`, SCCB/I2C) expuesta en el conector FPC de 24 pines `J11`. | Cap. 01, 06 |
| **Flash SPI** | *Serial Peripheral Interface Flash* | Memoria no volátil externa conectada a la FPGA Arora para almacenar de forma persistente el *bitstream* que la FPGA lee automáticamente al encender en modo **`MSPI`**. | Cap. 01, 02, 05 (`UG290`) |
| **`FloorPlanner`** | Editor gráfico de ubicación | Herramienta gráfica de Gowin EDA que permite asignar y visualizar visualmente puertos, bloques I/O, primitivas y regiones lógicas antes de generar el archivo `.cst`. | Cap. 02, 04 |
| **FSM** | *Finite State Machine* | Máquina de estados finitos (Moore o Mealy) descrita en HDL; el manual recomienda el estilo de dos procesos (registro secuencial y lógica combinacional) para evitar *latches*. | Cap. 02, 03 (`SUG949`) |
| **GAO** | *Gowin Analyzer Oscilloscope* | Analizador lógico embebido (modos *Standard* y *Lite*, archivos `.rao`/`.gao`) que inserta sondas y búferes en **BSRAM** dentro del propio silicio para capturar señales reales por JTAG. | Cap. 02, 05 (`SUG114`) |
| **GCLK** | *Global Clock Network* | Red de distribución de reloj de baja capacitancia y bajo *skew*; `GW2A-18C` dispone de **4 cuadrantes** (`BL`, `BR`, `TL`, `TR`) con **8 redes `GCLK`** por cuadrante (`PCLK`/`SCLK`). | Cap. 01, 03, 05 (`UG286`) |
| **GHDL** | *GHDL VHDL Simulator* | Compilador y simulador abierto de VHDL compatible con el estándar IEEE 1076-1993 (`--std=93`) incluido en **OSS CAD Suite** (integrable con Yosys mediante plugin). | Cap. 02 |
| **`gowin_pack`** | Empaquetador de *bitstream* abierto | Utilidad de **Project Apicula** (en OSS CAD Suite) que convierte el diseño enrutado en JSON por `nextpnr-himbaechel` al formato binario `.fs` descargable en FPGAs Gowin. | Cap. 02, 06 |
| **GTKWave** | Visor de formas de onda | Herramienta gráfica libre para inspeccionar archivos de simulación digital (`.vcd`, `.fst`, `.ghw`) generados por `iverilog` o `GHDL`. | Cap. 02, 05 |
| **`GW2A-18C`** | *Gowin `GW2A-LV18PG256C8/I7`* | Dispositivo FPGA de la familia Arora montado en el módulo Core SODIMM-204 de la Tang Primer 20K (encapsulado `PBGA256`, **20 736 LUT4**, **207 User I/O máx.**, grado `C8/I7`). | Cap. 01–06 (`UG290`) |
| **`gw_sh`** | *Gowin Shell (Tcl CLI)* | Intérprete de línea de comandos de Gowin EDA que permite automatizar flujos completos de síntesis, *Place & Route* y generación de *bitstream* mediante guiones Tcl. | Cap. 02 (`SUG100`) |
| **HCLK** | *High-Speed Clock Network* | Red de reloj dedicada de muy alta velocidad en `GW2A-18C` que alimenta lógica `IOLOGIC`, serializadores/deserializadores y primitivas **`CLKDIV`** / **`CLKDIV2`**. | Cap. 01, 03, 04 (`UG286`) |
| **HDL** | *Hardware Description Language* | Lenguaje de descripción de hardware (Verilog-2001, SystemVerilog, VHDL-93/2008) empleado para modelar circuitos digitales sintetizables y bancos de pruebas. | Cap. 02, 03, 05 |
| **`INS_LOC`** | *Instance Location Constraint* | Directiva de archivo `.cst` que fija la coordenada física interna de una primitiva o instancia específica dentro de la matriz lógica (p. ej., `rPLL`, `BSRAM` o `DSP`). | Cap. 04 (`SUG935`) |
| **`IO_LOC`** | *I/O Pin Location Constraint* | Directiva fundamental de `.cst` que enlaza un puerto lógico de nivel superior con un pad/pin físico concreto del encapsulado `PBGA256` (admite lista candidata y `exclusive`). | Cap. 01, 04, 06 (`SUG935`) |
| **`IO_PORT`** | *I/O Port Attribute Constraint* | Directiva de `.cst` que define parámetros eléctricos de un puerto físico: `IO_TYPE`, `PULL_MODE`, `DRIVE`, `OPEN_DRAIN`, `SLEW_RATE` y similares. | Cap. 01, 04, 06 (`SUG935`) |
| **`IO_TYPE`** | *I/O Electrical Standard* | Atributo de `IO_PORT` que establece el estándar de señalización eléctrica compatible con el `VCCIO` del banco (p. ej., `LVCMOS33`, `LVCMOS25`, `LVCMOS18`, `LVDS25`, `SSTL15`). | Cap. 01, 04, 06 (`UG289`) |
| **IP Core** | *Intellectual Property Core* | Bloque funcional prevalidado y parametrizable (controlador DDR3, `rPLL`, DVI TX, Video Frame Buffer) generado con *Gowin IP Core Generator* o escrito en RTL abierto. | Cap. 02, 03 (`SUG284`) |
| **`iverilog`** | *Icarus Verilog* | Compilador y simulador abierto de Verilog (`-g2001 -Wall`) incluido en OSS CAD Suite; genera un ejecutable intermedio `.vvp` ejecutado con `vvp`. | Cap. 02, 06 |
| **JTAG** | *Joint Test Action Group (IEEE 1149.1)* | Interfaz estándar de 4 hilos (`TCK`, `TMS`, `TDI`, `TDO`) empleada en la Dock a través del puente `BL702` para programar la SRAM/Flash y operar **GAO**. | Cap. 01, 02, 05 |
| ***Latch*** | Cerrojo transparente por nivel | Elemento de memoria sensible al nivel (no al flanco de reloj) inferido accidentalmente en síntesis al omitir asignaciones en ramas `if`/`case`; genera rutas difíciles de temporizar. | Cap. 03, 04, 06 (`SUG949`) |
| **LiteX** | *LiteX SoC Builder* | Entorno de código abierto en Python que construye sistemas en chip (*SoC*) completos (CPU, bus Wishbone, DDR3, UART, Ethernet) sintetizables sobre la Tang Primer 20K. | Cap. 01, 02, 06 |
| **LUT4** | *4-Input Look-Up Table* | Unidad lógica combinacional básica de `GW2A-18C` capaz de implementar cualquier función booleana de hasta 4 entradas; la FPGA ofrece **20 736 LUTs**. | Cap. 01, 05 (`UG290`) |
| **LVCMOS** | *Low-Voltage CMOS* | Familia de estándares eléctricos de terminación única (*single-ended*) definidos por tensión de alimentación (`LVCMOS33`, `LVCMOS25`, `LVCMOS18`, `LVCMOS15`, `LVCMOS12`). | Cap. 01, 04, 05 (`UG289`) |
| **LVDS** | *Low-Voltage Differential Signaling* | Estándar de señalización diferencial de alta velocidad y bajo consumo (`LVDS25`, impedancia típica `100 Ω`), empleado en pares diferenciales y soluciones `MIPI D-PHY`. | Cap. 01, 04, 05 (`UG289`) |
| **MIPI D-PHY** | *Mobile Industry Processor Interface D-PHY* | Capa física serial empleada por cámaras (CSI) y pantallas (DSI) que alterna entre modo de bajo consumo (**LP**, `LVCMOS12`) y alta velocidad diferencial (**HS**, `LVDS25` con red resistiva). | Cap. 05 (`TN100`) |
| **MSPI** | *Master SPI Configuration Mode* | Modo de arranque (`MODE[2:0] = 000` en Arora) donde la FPGA actúa como maestro SPI y lee su *bitstream* desde la Flash externa usando `MCLK` (2.5 MHz por defecto). | Cap. 01, 02, 05 (`UG290`) |
| **`nextpnr-himbaechel`** | Herramienta abierta de *Place & Route* | Motor abierto de colocación y enrutamiento dentro de OSS CAD Suite con soporte nativo para familias Gowin (`himbaechel`), sustituto de PnR propietario en flujos abiertos. | Cap. 02, 04, 06 |
| **ODT** | *On-Die Termination* | Terminación resistiva integrada dentro del silicio de la memoria DDR3 (p. ej., `60 Ω` en escritura sobre `DQ/DQS`) para minimizar reflexiones sin añadir resistores externos en PCB. | Cap. 01, 05 (`TN662`) |
| **`openFPGALoader`** | Programador universal abierto | Utilidad de línea de comandos multiplataforma (Linux, macOS, Windows) empleada para cargar *bitstreams* `.fs` en SRAM volátil o grabarlos en Flash SPI externa vía `BL702`. | Cap. 02, 06 |
| **PMOD** | *Peripheral Module Interface* | Estándar de conectores de expansión Digilent de 12 pines (`Conn_02x06`: 8 señales I/O, alimentación `+3V3` y `GND`). La Dock incluye cuatro encabezados (`J5`, `J6`, `J12`, `J14`). | Cap. 01, 05 |
| **PnR** | *Place & Route* | Etapa posterior a la síntesis que asigna cada celda lógica del *netlist* a una ubicación física en la matriz (`Place`) y traza las interconexiones metálicas (`Route`) respetando `.cst` y `.sdc`. | Cap. 01, 02, 04 |
| **PR2017** | *Gowin Error Code `PR2017`* | Error de *Place & Route* que ocurre al asignar un puerto de usuario a un pin de propósito dual sin habilitar su reutilización en `Project > Configuration > Dual Purpose Pin`. | Cap. 01, 02, 05, 06 |
| **PT8211** | *Audio Stereo DAC `PT8211-S`* | Conversor digital-analógico de audio estéreo de 16 bits (`U10` en la Dock) con interfaz serial de datos/reloj (`BCK`, `WS`, `DIN`) acoplado al amplificador `LPA4809MSF`. | Cap. 01, 02, 06 |
| **`PULL_MODE`** | *Internal Pull Resistor Mode* | Atributo de `IO_PORT` en `.cst` que habilita la resistencia interna de polarización del pin: `UP`, `DOWN`, `KEEPER` o `NONE`. | Cap. 01, 04, 06 (`SUG935`) |
| **READY** | *Configuration Ready Pin* | Pin dedicado que habilita la configuración cuando está en alto e inhibe la programación en bajo; en su flanco de subida la FPGA Arora muestrea `MODE[2:0]`. | Cap. 01, 05 (`UG290`) |
| **RECONFIG_N** | *Reconfiguration Pin (Active Low)* | Entrada activa en bajo con *pull-up* débil interno que reinicia la configuración de la FPGA. Debe permanecer en alto durante el arranque hasta estabilizarse la alimentación. | Cap. 01, 05 (`UG290`) |
| **RMII** | *Reduced Media Independent Interface* | Interfaz Ethernet de 100 Mbps con bus reducido (50 MHz). En la Dock enlaza la FPGA con el transceptor PHY `RTL8201F-VB-CG` (`U9`) y el conector magnético RJ45 `J9`. | Cap. 01, 06 |
| **Rocket Chip** | *RISC-V Rocket SoC* | Generador de procesadores RISC-V de código abierto de 64 bits disponible como proyecto de demostración avanzado dentro del repositorio de la Tang Primer 20K. | Cap. 01, 02, 06 |
| **rPLL** | *Configurable Phase-Locked Loop* | Primitiva analógica/digital de `GW2A-18C` para multiplicar/dividir frecuencia y ajustar fase del reloj maestro de **27 MHz** mediante parámetros `IDIV_SEL`, `FBDIV_SEL` y `ODIV_SEL`. | Cap. 01, 03, 04 (`UG286`) |
| **RTL** | *Register-Transfer Level* | Nivel de abstracción de diseño digital que modela el flujo de datos entre registros síncronos y la lógica combinacional que los transforma en cada ciclo de reloj. | Cap. 01, 03, 05 |
| **SDC** | *Synopsys Design Constraints (`.sdc`)* | Formato de archivo de restricciones de temporización basado en Tcl (`create_clock`, `set_input_delay`, `set_false_path`, etc.) interpretado por el **Timing Analyzer** (STA). | Cap. 02, 04, 06 (`SUG940`) |
| **Setup / Hold** | Tiempos de establecimiento y retención | Ventana mínima antes (*setup*) y después (*hold*) del flanco activo del reloj durante la cual un dato debe mantenerse estable en la entrada de un *flip-flop* para capturarse sin error. | Cap. 04 (`SUG940`) |
| ***Slack*** | Margen de temporización | Diferencia `Data Required Time - Data Arrival Time` reportada por el STA. Un *slack* positivo indica cumplimiento; un valor negativo señala una violación de temporización. | Cap. 03, 04 (`SUG940`) |
| **SODIMM-204** | *Small Outline DIMM (204-pin)* | Factor de forma mecánico DDR3 empleado en el zócalo `SLOT1` de la Dock para alojar el módulo Core desmontable con FPGA `GW2A-18C`, DDR3 y oscilador de 27 MHz. | Cap. 01, 06 |
| **SSPI** | *Slave SPI Configuration Mode* | Modo de configuración (`MODE[2:0] = 001` en Arora) donde un microcontrolador o *host* externo actúa como maestro SPI y descarga el *bitstream* hacia la FPGA como esclavo. | Cap. 01, 02, 05 (`UG290`) |
| **SSRAM** | *Shadow SRAM* | Memoria estática distribuida implementada reutilizando las propias tablas **LUT** de la matriz lógica para crear pequeños registros o FIFOs distribuidas sin consumir **BSRAM**. | Cap. 01, 02, 04 |
| **SSTL15** | *Stub Series Terminated Logic 1.5 V* | Estándar eléctrico de 1.5 V con referencia `VREF` empleado por las señales de la memoria **DDR3** integrada en los bancos `BANK4`, `BANK5` y `BANK6` del módulo Core. | Cap. 01, 04, 05 (`TN662`) |
| **STA** | *Static Timing Analysis* | Análisis estático que verifica matemáticamente todas las rutas (`I2R`, `R2R`, `R2O`, `I2O`) del diseño bajo los peores casos de proceso, voltaje y temperatura sin requerir vectores de prueba. | Cap. 04 (`SUG940`) |
| ***Testbench*** | Banco de pruebas HDL | Módulo no sintetizable (en Verilog o VHDL) que genera estímulos, relojes y *resets* y verifica automáticamente las salidas del diseño bajo prueba (*DUT*) en simulación. | Cap. 02, 06 |
| **TMDS** | *Transition-Minimized Differential Signaling* | Codificación diferencial 8b/10b de alta velocidad utilizada por las interfaces HDMI/DVI (conector `J3` en la Dock) para transmitir video y reloj con baja interferencia electromagnética. | Cap. 01, 02, 06 |
| **ULPI** | *UTMI+ Low Pin Interface* | Bus de 12 señales para USB 2.0 *High-Speed* (480 Mbps) que conecta la FPGA con el transceptor físico `USB3317` (`U6`) y el conector USB-C `J8`. | Cap. 01, 06 |
| **VCCIO** | *I/O Bank Supply Voltage* | Tensión de alimentación independiente de cada banco I/O (`BANK0`–`BANK7` en `GW2A-18C`). Todos los pines de un mismo banco deben respetar estándares compatibles con su `VCCIO`. | Cap. 01, 04, 05 (`UG289`) |
| **WNS / TNS** | *Worst / Total Negative Slack* | Métricas globales del STA: **WNS** es el *slack* más negativo (la peor ruta crítica violada) y **TNS** es la suma acumulada de todos los *slacks* negativos en los *endpoints* violados. | Cap. 04 (`SUG940`) |
| **WS2812B** | LED RGB direccionable | Diodo emisor de luz RGB con controlador serie integrado de un solo hilo (`U17` en la Dock), manejado mediante pulsos de temporización precisa en microsegundos/nanosegundos. | Cap. 01, 06 |
| **Yosys** | *Yosys Open SYnthesis Suite* | Sintetizador RTL de código abierto que compila código Verilog hacia un *netlist* JSON usando el comando `synth_gowin`, antes del proceso de *Place & Route* con `nextpnr-himbaechel`. | Cap. 02, 06 |

---

## 4. Abreviaturas Frecuentes de Documentos y Prefijos de Error

| Prefijo / Código | Origen / Significado | Referencia |
| :--- | :--- | :--- |
| **`D-01` – `D-12`** | Etiquetas internas de este manual para inconsistencias detectadas entre archivos `.cst`/BOM heredados y el esquemático oficial **`Tang_Primer_20K_Dock-3713_Schematics.pdf`**. | Cap. 01, Sección 5 |
| **`DS` / `UG` / `SUG` / `TN`** | Series oficiales de documentación Gowin: *Datasheet* (`DS`), *User Guide* (`UG`), *Software User Guide* (`SUG`) y *Technical Note* (`TN`). | Cap. 01–05 |
| **`AG` / `EX` / `IF` / `PA` / `PR` / `TA`** | Prefijos de mensajes y diagnósticos de Gowin EDA (`AG`/`EX`/`IF` síntesis; `PA`/`PR` *Place & Route* y GAO; `TA` *Timing Analyzer*). | Cap. 05, Sección 3 (`SUG937`) |
| **`R2R` / `I2R` / `R2O` / `I2O`** | Clasificación de rutas de temporización en STA: registro-registro, entrada-registro, registro-salida y entrada-salida combinacional. | Cap. 04, Sección 2 (`SUG940`) |
