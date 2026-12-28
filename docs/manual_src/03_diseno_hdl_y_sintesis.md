# Diseño HDL, Síntesis y Arquitectura de Relojes

Este capítulo cubre los principios de diseño digital sintetizable, el motor de síntesis **GowinSynthesis®** y la arquitectura de relojes de la FPGA **Gowin `GW2A-LV18PG256C8/I7` (familia Arora `GW2A-18C`)** montada en la tarjeta **Sipeed Tang Primer 20K Dock**.

> [!NOTE]
> Todas las citas con formato `[Archivo | Página X | Origen: Local]` provienen del índice documental local de los manuales oficiales de Gowin (`SUG113`, `SUG949`, `SUG550` y `UG286`). Cuando se incluyen ejemplos tomados del propio repositorio o recomendaciones didácticas complementarias (como el sincronizador de 2 flip-flops frente al de 3 etapas sugerido por Gowin), se indica explícitamente.

---

## 1. Metodología de Diseño FPGA Gowin (`SUG113`)

El diseño exitoso en FPGAs Gowin parte de equilibrar estructura RTL, planificación física y cierre de temporización (*timing closure*) `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 8 | Origen: Local]`. La familia `GW2A-18` (y `GW2AR-18`) está explícitamente contemplada en esta guía `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 8 | Origen: Local]`.

### 1.1 Particionado Jerárquico y Estructura de Módulos

En diseños complejos es preferible emplear codificación jerárquica en lugar de un único archivo monolítico, ya que los bloques pequeños facilitan el mantenimiento y la reutilización `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 10 | Origen: Local]`. Recomendaciones clave:

- **Nivel superior (*Top-Level*):** debe limitarse a interconectar submódulos; la lógica de control conviene encapsularla en bloques subordinados `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 10 | Origen: Local]`.
- **Instanciación de E/S:** concentra cualquier primitiva de entrada, salida, bidireccional o buffer triestado en el *top-level* de la jerarquía `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 10 | Origen: Local]`.
- **Segmentación (*Pipelining*):** dividir rutas combinacionales largas en varias etapas registradas incrementa la frecuencia máxima de operación (*throughput*), asumiendo el costo de latencia adicional en ciclos de reloj `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 11 | Origen: Local]`.
- **Control de *fanout*:** las redes de reloj y reset de alto *fanout* utilizan redes dedicadas del silicio; evita abusar de `syn_maxfan` para no provocar replicación excesiva de lógica que consuma área y dificulte la verificación de rendimiento `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 16 | Origen: Local]`.

### 1.2 Selección de Estructuras de Control y Reset

| Aspecto | Recomendación técnica Gowin | Fundamento de hardware |
| :--- | :--- | :--- |
| **`if-then-else` vs. `case`** | Usa `case` para condiciones mutuamente excluyentes; reserva `if-then-else` cuando se requiera prioridad `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 11 | Origen: Local]` | `if-then-else` genera lógica codificada por prioridad (mayor profundidad); `case` genera lógica balanceada |
| **Prevención de *latches*** | Especifica siempre la rama `else` y `default:` / `when others =>` `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 11 | Origen: Local]` | Los *latches* se implementan con lazos de realimentación combinacional que aumentan el área y complican el STA |
| **Reset global (GSR) vs. local** | Aprovecha la red dedicada **GSR** (*Global Set/Reset*) para resets de alto *fanout*; usa ruteo común para resets locales pequeños `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 11 | Origen: Local]`, `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 13 | Origen: Local]` | Reduce congestión en los canales generales de interconexión |
| **Clock Enable (`CE`)** | Prefiere la entrada `CE` dedicada del flip-flop frente al *clock gating* `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 13 | Origen: Local]` | Todos los FFs tienen `CE` activo en alto (con mayor prioridad que el set/reset síncrono); un mismo CLS comparte una única señal `CE` `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 12 | Origen: Local]` |

> [!WARNING]
> **Nunca compuertas el reloj con lógica combinacional (*clock gating*):** en FPGA introduce *skew* inesperado y viola temporización. Emplea siempre el puerto `CE` síncrono de los flip-flops (o la primitiva `DQCE` para habilitar/deshabilitar una red `PCLK` completa) `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 13 | Origen: Local]`, `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 19 | Origen: Local]`.

### 1.3 Planificación de Recursos, Pines y Cierre de Temporización

1. **Planificación de pines:** asigna primero los pines dedicados (relojes de entrada, PLL, DDR), agrupa señales comunes por banco (*BANK*) y ejecuta la verificación **DRC** (*Design Rule Check*) antes de cerrar la tarjeta `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 22 | Origen: Local]`. Si se planea migrar entre dispositivos del mismo encapsulado, reserva pines incompatibles mediante `LOC_RESERVE` `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 23 | Origen: Local]`.
2. **Floorplanning y compromiso área/velocidad:** utiliza *FloorPlanner* para ubicar bloques críticos y reducir rutas largas `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 24 | Origen: Local]`. Recuerda el compromiso fundamental: mayor *pipeline* eleva el caudal (*throughput*) a costa de latencia; rutas combinacionales largas reducen latencia pero limitan la frecuencia máxima `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 19 | Origen: Local]`.
3. **Flujo de cierre de *timing*:**
   - Respeta las reglas de codificación RTL de Gowin `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 31 | Origen: Local]`.
   - Añade restricciones físicas (`.cst`) y de temporización (`.sdc`) precisas para guiar síntesis y *Place & Route* `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 31 | Origen: Local]`.
   - Si el reporte tras síntesis muestra incumplimiento de tiempo, corrige primero el estilo RTL (por ejemplo, recortando niveles lógicos o agregando registros) `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 31 | Origen: Local]`.
   - Inspecciona en el reporte los caminos con peor *slack* (`Data Required Time - Data Arrival Time`), *clock skew*, redes de alto *fanout* y congestión de ruteo `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 30 | Origen: Local]`, `[SUG113-1.1E_Gowin FPGA Design Guide.pdf | Página 31 | Origen: Local]`.

---

## 2. Codificación HDL Sintetizable Libre de *Latches* (`SUG949`)

Para evitar discrepancias entre simulación y síntesis (`simulation/synthesis mismatch`) `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 17 | Origen: Local]`:

- Incluye **todas** las señales leídas en la lista de sensibilidad (`always @(*)` en Verilog-2001).
- Usa **asignaciones bloqueantes (`=`)** para lógica combinacional y **no bloqueantes (`<=`)** para lógica secuencial.
- Evita compartir recursos si provocan congestión local de ruteo; si es necesario, desactiva el *resource sharing* global y aplícalo selectivamente con `/* synthesis syn_sharing = "on" */` `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 16 | Origen: Local]`.

### 2.1 Máquinas de Estados Finitos (FSM) en Dos Procesos

Gowin recomienda separar el registro de estado de la lógica de transición/salida en **dos procesos independientes** (o tres si se registra la salida) en lugar de un único bloque, mejorando legibilidad y evitando retardos innecesarios `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 16 | Origen: Local]`. Respecto a la codificación:

- **Binaria / Gray:** menos flip-flops, mayor lógica combinacional de decodificación `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 16 | Origen: Local]`.
- **One-Hot:** más flip-flops, pero compara un solo bit por estado, lo cual es ideal en FPGAs ricas en registros `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 16 | Origen: Local]`.

A continuación se presenta una **FSM de Moore** (detector de flanco/secuencia con salida `valid` dependiente únicamente del estado) escrita en ambos estándares de síntesis limpia.

#### Ejemplo en Verilog-2001 (`-g2001`)

```verilog
module fsm_moore_seq (
    input  wire clk,
    input  wire rst_n,   // Reset síncrono activo en bajo
    input  wire din,
    output reg  valid
);
    localparam [1:0] S_IDLE = 2'b00;
    localparam [1:0] S_SEEN = 2'b01;
    localparam [1:0] S_HIT  = 2'b10;

    reg [1:0] state, next_state;

    // 1. Registro secuencial con reset explícito
    always @(posedge clk) begin
        if (!rst_n) begin
            state <= S_IDLE;
        end else begin
            state <= next_state;
        end
    end

    // 2. Lógica combinacional de próximo estado y salida (cero latches)
    always @(*) begin
        next_state = S_IDLE;  // Valores por omisión obligatorios
        valid      = 1'b0;

        case (state)
            S_IDLE: begin
                if (din) next_state = S_SEEN;
            end
            S_SEEN: begin
                if (din) next_state = S_HIT;
                else     next_state = S_IDLE;
            end
            S_HIT: begin
                valid      = 1'b1;
                next_state = din ? S_HIT : S_IDLE;
            end
            default: begin
                next_state = S_IDLE;
                valid      = 1'b0;
            end
        endcase
    end
endmodule
```

#### Ejemplo equivalente en VHDL-93 (`--std=93`)

```vhdl
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL;

entity fsm_moore_seq is
    port (
        clk   : in  std_logic;
        rst_n : in  std_logic;  -- Reset síncrono activo en bajo
        din   : in  std_logic;
        valid : out std_logic
    );
end entity fsm_moore_seq;

architecture rtl of fsm_moore_seq is
    type state_t is (S_IDLE, S_SEEN, S_HIT);
    signal state, next_state : state_t;
begin
    -- 1. Registro secuencial con reset explícito
    process (clk)
    begin
        if rising_edge(clk) then
            if rst_n = '0' then
                state <= S_IDLE;
            else
                state <= next_state;
            end if;
        end if;
    end process;

    -- 2. Lógica combinacional de próximo estado y salida (cero latches)
    process (state, din)
    begin
        next_state <= S_IDLE;  -- Valores por omisión obligatorios
        valid      <= '0';

        case state is
            when S_IDLE =>
                if din = '1' then
                    next_state <= S_SEEN;
                end if;
            when S_SEEN =>
                if din = '1' then
                    next_state <= S_HIT;
                else
                    next_state <= S_IDLE;
                end if;
            when S_HIT =>
                valid <= '1';
                if din = '1' then
                    next_state <= S_HIT;
                else
                    next_state <= S_IDLE;
                end if;
            when others =>
                next_state <= S_IDLE;
                valid      <= '0';
        end case;
    end process;
end architecture rtl;
```

> [!TIP]
> Para una **FSM de Mealy**, la única diferencia estructural consiste en hacer que las salidas dependan tanto de `state` como de `din` dentro del bloque combinacional (manteniendo siempre las asignaciones por omisión al inicio para evitar *latches* y recordando que la salida puede responder en el mismo ciclo ante cambios de `din`).

### 2.2 Inferencia de BSRAM, pROM y Bloques DSP

Aunque es posible inferir memorias y bloques DSP directamente en RTL, `SUG949` recomienda priorizar el **IP Core Generator** cuando se requieran configuraciones complejas de BSRAM/SSRAM `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 14 | Origen: Local]`. Si se opta por inferencia directa:

- **BSRAM / pROM:** registra la salida de lectura con el flanco activo de reloj; para `pROM` se puede usar una sentencia `case` con `default:` y el atributo `/* synthesis syn_romstyle="block_rom" */` `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 50 | Origen: Local]`, `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 51 | Origen: Local]`.
- **DSP / Pre-adder (`PADD9`/`PADD18`):** para que GowinSynthesis infiera los registros de entrada/salida internos del bloque DSP (evitando lógica en LUTs), registra operandos (`ina`, `inb`), el producto parcial (`pp_reg`) y la salida (`out_reg`) con `ce` y `reset` consistentes `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 62 | Origen: Local]`.

```verilog
// Inferencia limpia de multiplicador segmentado (mapeable a DSP) - Verilog-2001
module dsp_mult_pipe (
    input  wire        clk,
    input  wire        rst,   // Reset síncrono activo en alto
    input  wire        ce,
    input  wire [17:0] a,
    input  wire [17:0] b,
    output reg  [35:0] p_out
);
    reg [17:0] a_reg, b_reg;
    reg [35:0] prod_reg;

    always @(posedge clk) begin
        if (rst) begin
            a_reg    <= 18'd0;
            b_reg    <= 18'd0;
            prod_reg <= 36'd0;
            p_out    <= 36'd0;
        end else if (ce) begin
            a_reg    <= a;
            b_reg    <= b;
            prod_reg <= a_reg * b_reg;
            p_out    <= prod_reg;
        end
    end
endmodule
```

```vhdl
-- Inferencia limpia de RAM síncrona (mapeable a BSRAM) - VHDL-93
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;
use IEEE.NUMERIC_STD.ALL;

entity sync_sp_ram is
    generic (
        ADDR_W : integer := 8;
        DATA_W : integer := 16
    );
    port (
        clk   : in  std_logic;
        we    : in  std_logic;
        addr  : in  std_logic_vector(ADDR_W - 1 downto 0);
        din   : in  std_logic_vector(DATA_W - 1 downto 0);
        dout  : out std_logic_vector(DATA_W - 1 downto 0)
    );
end entity sync_sp_ram;

architecture rtl of sync_sp_ram is
    type ram_t is array (0 to (2 ** ADDR_W) - 1) of std_logic_vector(DATA_W - 1 downto 0);
    signal mem : ram_t;
    attribute syn_ramstyle : string;
    attribute syn_ramstyle of mem : signal is "block_ram";
begin
    process (clk)
    begin
        if rising_edge(clk) then
            if we = '1' then
                mem(to_integer(unsigned(addr))) <= din;
            end if;
            dout <= mem(to_integer(unsigned(addr)));
        end if;
    end process;
end architecture rtl;
```

### 2.3 Cruce de Dominios de Reloj (CDC) y Reset Seguro

Cuando una señal cruza entre dos dominios de reloj asíncronos existe riesgo de **metaestabilidad** `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 14 | Origen: Local]`:

- **Señales de 1 bit:** `SUG949` sugiere emplear una **cadena de tres flip-flops** en el dominio destino para mitigar metaestabilidad `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 14 | Origen: Local]`. En prácticas de laboratorio estándar se suele aceptar también un **sincronizador clásico de 2 flip-flops** como mínimo obligatorio (nota complementaria: una 3.ª etapa reduce aún más el *MTBF* a frecuencias altas).
- **Buses multibit:** emplea siempre una **FIFO asíncrona** (o un protocolo *handshake* + codificación Gray) `[SUG949-1.1E_Gowin HDL Coding User Guide.pdf | Página 14 | Origen: Local]`.

```verilog
// Sincronizador CDC parametrizable (STAGES=2 mínimo; STAGES=3 recomendado por SUG949)
module cdc_sync #(
    parameter integer STAGES = 3
) (
    input  wire dst_clk,
    input  wire dst_rst_n,
    input  wire async_in,
    output wire sync_out
);
    reg [STAGES-1:0] sync_ff /* synthesis syn_preserve = 1 */;

    always @(posedge dst_clk) begin
        if (!dst_rst_n) begin
            sync_ff <= {STAGES{1'b0}};
        end else begin
            sync_ff <= {sync_ff[STAGES-2:0], async_in};
        end
    end

    assign sync_out = sync_ff[STAGES-1];
endmodule
```

```vhdl
-- Sincronizador CDC parametrizable en VHDL-93 (sin latches)
library IEEE;
use IEEE.STD_LOGIC_1164.ALL;

entity cdc_sync is
    generic (
        STAGES : integer := 3
    );
    port (
        dst_clk   : in  std_logic;
        dst_rst_n : in  std_logic;
        async_in  : in  std_logic;
        sync_out  : out std_logic
    );
end entity cdc_sync;

architecture rtl of cdc_sync is
    signal sync_ff : std_logic_vector(STAGES - 1 downto 0);
    attribute syn_preserve : integer;
    attribute syn_preserve of sync_ff : signal is 1;
begin
    process (dst_clk)
    begin
        if rising_edge(dst_clk) then
            if dst_rst_n = '0' then
                sync_ff <= (others => '0');
            else
                sync_ff <= sync_ff(STAGES - 2 downto 0) & async_in;
            end if;
        end if;
    end process;

    sync_out <= sync_ff(STAGES - 1);
end architecture rtl;
```

> [!IMPORTANT]
> **Reset asíncrono vs. síncrono:** Gowin admite ambos esquemas, pero todo reset asíncrono liberado fuera del reloj de sistema debe pasar por un **sincronizador de desasertado** (*reset bridge*: asertado asíncrono, liberación síncrona) para prevenir violaciones de *Recovery*/*Removal*. Recuerda también declarar `set_clock_groups -asynchronous` o `set_false_path` entre dominios CDC en el archivo `.sdc` (ver Capítulo 4).

---

## 3. Motor de Síntesis **GowinSynthesis®** (`SUG550`)

**GowinSynthesis®** es el motor propietario de síntesis de Gowin; acepta **Verilog, SystemVerilog, VHDL y diseños mixtos**, realiza extracción RTL, optimización aritmética, inferencia (LUTs, registros, *latches*, ALUs, memoria y DSP), compartición de recursos y síntesis paralela para producir un *netlist* basado en primitivas del dispositivo (`*.vg`) listo para *Place & Route* `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 10 | Origen: Local]`.

### 3.1 Reglas de Inferencia de FSM en GowinSynthesis

Cuando no se especifica atributo `syn_encoding`, GowinSynthesis decide automáticamente la codificación según el RTL `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 35 | Origen: Local]`, `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 36 | Origen: Local]`:

- Si el RTL usa **one-hot** → conserva **one-hot**.
- Si el RTL usa **Gray** → conserva **Gray**.
- Si el RTL usa **binario u otra codificación** → selecciona Gray o one-hot en función del número de estados frente al ancho efectivo en bits (por ejemplo, 4 estados con ancho efectivo de 3 bits se implementan en Gray; 4 estados con ancho efectivo de 4 bits se implementan en one-hot).

### 3.2 Atributos y Directivas de Síntesis Verificados (`SUG550`)

Las restricciones de síntesis pueden escribirse **en línea en el archivo RTL** (Verilog: `/* synthesis atributo = valor */;`, VHDL: `attribute ... of ... is ...;`) o en archivos **GSC** (*GowinSynthesis Constraint*) según el atributo `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 37 | Origen: Local]`.

| Atributo | Ámbito | Valores / Uso verificado | Página |
| :--- | :--- | :--- | :--- |
| **`syn_keep`** | Solo RTL (`wire`, puerto, lógica combinacional) | `0` o `1`. Conserva una red sin optimizarla ni fusionarla | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 47 | Origen: Local]` |
| **`syn_preserve`** | GSC y RTL (registro, módulo, instancia) | `0` o `1`. Impide que se optimicen registros redundantes (esencial en CDC y replicación) | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 53 | Origen: Local]` |
| **`syn_noprune`** | Solo RTL (instancia, primitiva, *black box*) | `0` o `1`. Evita podar instancias cuyas salidas quedan sin conectar (*hung*) | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 51 | Origen: Local]` |
| **`syn_ramstyle`** | GSC y RTL | `"block_ram"`, `"distributed_ram"`, `"registers"`, `"rw_check"` (por defecto), `"no_rw_check"` | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 55 | Origen: Local]` |
| **`syn_dspstyle`** | GSC y RTL | `"DSP"` (por defecto) o `"logic"` (implementa multiplicadores en LUTs) | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 44 | Origen: Local]` |
| **`syn_encoding`** | Solo RTL (FSM) | `"gray"`, `"onehot"`, etc.; fuerza la codificación de estados de la FSM | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 45 | Origen: Local]`, `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 46 | Origen: Local]` |
| **`syn_black_box`** | Solo RTL (submódulo/entidad) | Declara un módulo como caja negra (solo interfaz, contenido no optimizado) | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 42 | Origen: Local]` |
| **`syn_maxfan`** | GSC y RTL | Entero positivo. Limita el *fanout* máximo replicando lógica | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 48 | Origen: Local]`, `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 49 | Origen: Local]` |
| **`syn_insert_pad`** | Solo GSC (`PORT`) | `0` (quita buffer I/O) o `1` (inserta buffer I/O) | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 46 | Origen: Local]` |
| **`syn_netlist_hierarchy`** | GSC y RTL | `1` (netlist jerárquico, por defecto) o `0` (aplanado) | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 50 | Origen: Local]` |
| **`syn_looplimit`** | Solo GSC (`GLOBAL`) | Entero. Límite de iteraciones en bucles (por defecto `2000`) | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 48 | Origen: Local]` |
| **`syn_probe`** | Solo RTL | Inserta puntos de prueba exponiendo señales internas como puertos *top-level* | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 53 | Origen: Local]` |
| **`full_case` / `parallel_case`** | Directivas RTL | Añadidas en `SUG550-1.5E` para guiar cobertura y exclusión mutua en sentencias `case` | `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 3 | Origen: Local]`, `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 5 | Origen: Local]` |

> [!CAUTION]
> Respecto a **`syn_ramstyle = "no_rw_check"`**: cuando lectura y escritura coinciden en la misma dirección, por defecto GowinSynthesis inserta lógica de *bypass* (`rw_check`) para evitar diferencias entre simulación y hardware `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 55 | Origen: Local]`. Solo usa `"no_rw_check"` si tu arquitectura garantiza ausencia de colisiones simultáneas de lectura/escritura.

### 3.3 Lectura del Reporte de Síntesis (`*_syn.rpt.html`)

Tras sintetizar, GowinSynthesis genera el archivo **`*_syn.rpt.html`**, organizado en cuatro secciones principales `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 62 | Origen: Local]`:

1. **Synthesis Message:** archivos fuente, versión de GowinSynthesis®, configuración y fecha/hora `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 62 | Origen: Local]`.
2. **Synthesis Details:** módulo *top-level*, etapas ejecutadas, tiempo total y uso pico de memoria `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 62 | Origen: Local]`.
3. **Resource:** conteo de `I/O PORT`, `I/O BUF`, `REG`, `LUT` y tabla porcentual de utilización estimada (`CFU Logics`, `Register`, `BSRAM`, `DSP`) `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 63 | Origen: Local]`.
4. **Timing:** *Clock Summary* (si no se restringió, GowinSynthesis asume un reloj por defecto de **100 MHz / 10 ns**), *Max. Frequency Summary* (frecuencia solicitada vs. estimada) y las **5 rutas críticas** por defecto (*Data Arrival Path*, *Data Require Path* y *fanout*) `[SUG550-1.5E_GowinSynthesis User Guide.pdf | Página 64 | Origen: Local]`.

---

## 4. Arquitectura de Relojes de `GW2A-18` (`UG286`)

La familia **Arora (`GW2A-18` / `GW2A-18C`)** proporciona redes de baja capacitancia y bajo *skew* organizadas en cuatro cuadrantes (**`BL`, `BR`, `TL`, `TR`**), con **8 redes de reloj global (`GCLK0`–`GCLK7`) por cuadrante**, que incluyen `PCLK` (primarias) y `SCLK` (secundarias) `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 12 | Origen: Local]`. Además dispone de relojes de alta velocidad **`HCLK`**, lazos de enganche de fase **`rPLL`** y recursos **`DQS`** para memoria DDR `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 12 | Origen: Local]`.

### 4.1 Primitivas de Reloj Disponibles en `GW2A-18C`

| Primitiva | Función principal | Notas para `GW2A-18C` |
| :--- | :--- | :--- |
| **`rPLL`** | Multiplicación/división de frecuencia, ajuste de fase y ciclo de trabajo | Soportado en `GW2A-18` y `GW2A-18C` `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 37 | Origen: Local]` |
| **`DQCE`** | Control dinámico de habilitación (*gating* libre de *glitches*) de `GCLK0`–`GCLK5` | `CE` activo en alto; requiere al menos un flanco de bajada en `CLKIN` `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 19 | Origen: Local]` |
| **`DCS`** | Multiplexor dinámico de reloj entre 4 fuentes (`CLK0`–`CLK3`) | Selecciona con `CLKSEL[3:0]` y `SELFORCE`; parámetro `DCS_MODE` (ej. `"RISING"`) `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 24 | Origen: Local]` |
| **`CLKDIV` / `CLKDIV2`** | Divisores de alta velocidad sobre red **`HCLK`** | `CLKDIV2` divide entre 2; `CLKDIV` incluye señal `CALIB` y `RESETN` `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 35 | Origen: Local]`, `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 89 | Origen: Local]` |
| **`DLLDLY`** | Ajuste dinámico de retardo de fase (*Delay-Locked Loop*) | Controlado por `DLLSTEP[7:0]`, `DIR`, `LOADN`, `MOVE` y bandera `FLAG` `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 85 | Origen: Local]` |
| **`OSC`** | Oscilador RC/cristal interno en chip | `f_CLKOUT = f_osc / FREQ_DIV` con `FREQ_DIV` par en `2~128` (por defecto `100`); `DEVICE = "GW2A-18"` `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 102 | Origen: Local]`, `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 103 | Origen: Local]` |

> [!NOTE]
> `PLLVR` y `PLLO` documentados en `UG286` **no** aplican al silicio `GW2A-18C`: `PLLVR` es exclusivo de la serie `GW1NS` y `PLLO` de `GW1N-2`/`GW2AN-18X`/`9X` `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 52 | Origen: Local]`, `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 61 | Origen: Local]`.

### 4.2 Fórmulas y Parámetros del `rPLL` (`UG286`)

Las relaciones matemáticas exactas de un **`rPLL`** son `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 37 | Origen: Local]`, `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 38 | Origen: Local]`:

$$f_{\text{CLKOUT}} = \frac{f_{\text{CLKIN}} \cdot \text{FBDIV}}{\text{IDIV}}$$

$$f_{\text{VCO}} = f_{\text{CLKOUT}} \cdot \text{ODIV}$$

$$f_{\text{CLKOUTD}} = \frac{f_{\text{CLKOUT}}}{\text{SDIV}}$$

$$f_{\text{PFD}} = \frac{f_{\text{CLKIN}}}{\text{IDIV}} = \frac{f_{\text{CLKOUT}}}{\text{FBDIV}}$$

Donde los coeficientes **reales** se obtienen a partir de los parámetros estáticos `IDIV_SEL` y `FBDIV_SEL` (rango `0~63`, por defecto `0`) sumando `1`: **`IDIV = IDIV_SEL + 1`** y **`FBDIV = FBDIV_SEL + 1`** (ver Tablas 5-4/5-5 de `UG286`), mientras que `ODIV_SEL` acepta `{2, 4, 8, 16, 32, 48, 64, 80, 96, 112, 128}` y `DYN_SDIV_SEL` acepta pares `2~128` `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 40 | Origen: Local]`, `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 42 | Origen: Local]`.

> [!WARNING]
> **Límites eléctricos de frecuencia (`F_VCO`, `F_PFD`, `F_CLKOUT`):** `UG286` indica explícitamente remitirse al **FPGA Product Datasheet** de `GW2A` para los rangos exactos de operación permitidos por grado de velocidad (`C8/I7`) `[UG286-1.9.1E_Gowin Clock User Guide.pdf | Página 38 | Origen: Local]`. Como referencia verificada en los diseños de Gowin del repositorio, el *IP Core Generator* genera `rPLL` con `f_VCO` alrededor de **742–800 MHz** y `f_PFD` ≥ **6.75 MHz** para `GW2A-18C`.

### 4.3 Ejemplos Verificados desde **27 MHz** en la Tang Primer 20K Dock

| Frecuencia objetivo | `IDIV_SEL` (`IDIV`) | `FBDIV_SEL` (`FBDIV`) | `ODIV_SEL` | `f_PFD` | `f_VCO` | Origen |
| :--- | :---: | :---: | :---: | :---: | :---: | :--- |
| **54.00 MHz** | `0` (1) | `1` (2) | `16` | `27.00 MHz` | `864.00 MHz` | Cálculo con fórmula `UG286` |
| **99.00 MHz** (~100 MHz) | `2` (3) | `10` (11) | `8` | `9.00 MHz` | `792.00 MHz` | Cálculo con fórmula `UG286` |
| **371.25 MHz** (5× 74.25 MHz HDMI 720p) | `3` (4) | `54` (55) | `2` | `6.75 MHz` | `742.50 MHz` | `HDMI/src/gowin_rpll/TMDS_rPLL.v` |
| **398.25 MHz** (~400 MHz DDR3) | `3` (4) | `58` (59) | `2` | `6.75 MHz` | `796.50 MHz` | `DDR-test/LicheeTang20K_DDR_Test/src/gowin_rpll/gowin_rpll.v` |

#### Instanciación práctica en Verilog-2001 (`27 MHz → 99 MHz` en `GW2A-18C`)

```verilog
module pll_27m_to_99m (
    input  wire clkin,   // 27 MHz desde pin H11
    input  wire reset,   // Reset activo en alto
    output wire clkout,  // 99.00 MHz
    output wire lock     // 1 = enganchado, 0 = sin enganche
);
    wire clkoutp_o, clkoutd_o, clkoutd3_o;
    wire gw_gnd = 1'b0;

    rPLL #(
        .FCLKIN("27"),
        .DYN_IDIV_SEL("false"),
        .IDIV_SEL(2),            // IDIV  = 2 + 1 = 3
        .DYN_FBDIV_SEL("false"),
        .FBDIV_SEL(10),          // FBDIV = 10 + 1 = 11 -> 27 * 11 / 3 = 99 MHz
        .DYN_ODIV_SEL("false"),
        .ODIV_SEL(8),            // f_VCO = 99 * 8 = 792 MHz
        .PSDA_SEL("0000"),
        .DYN_DA_EN("false"),
        .DUTYDA_SEL("1000"),
        .CLKOUT_FT_DIR(1'b1),
        .CLKOUTP_FT_DIR(1'b1),
        .CLKOUT_DLY_STEP(0),
        .CLKOUTP_DLY_STEP(0),
        .CLKFB_SEL("internal"),
        .CLKOUT_BYPASS("false"),
        .CLKOUTP_BYPASS("false"),
        .CLKOUTD_BYPASS("false"),
        .DYN_SDIV_SEL(2),
        .CLKOUTD_SRC("CLKOUT"),
        .CLKOUTD3_SRC("CLKOUT"),
        .DEVICE("GW2A-18C")
    ) rpll_inst (
        .CLKOUT(clkout),
        .LOCK(lock),
        .CLKOUTP(clkoutp_o),
        .CLKOUTD(clkoutd_o),
        .CLKOUTD3(clkoutd3_o),
        .RESET(reset),
        .RESET_P(gw_gnd),
        .CLKIN(clkin),
        .CLKFB(gw_gnd),
        .FBDSEL(6'b000000),
        .IDSEL(6'b000000),
        .ODSEL(6'b000000),
        .PSDA(4'b0000),
        .DUTYDA(4'b0000),
        .FDLY(4'b0000)
    );
endmodule
```

> [!TIP]
> Utiliza la señal **`LOCK`** como entrada de habilitación/reset de la lógica dependiente del reloj generado: mientras `LOCK == 1'b0`, la salida `CLKOUT` no es estable. Para divisores de relación exacta en `GW2A-18C` (por ejemplo `371.25 MHz → 74.25 MHz` en HDMI), encadena el `rPLL` con un **`CLKDIV`** configurado en división por 5 sobre red `HCLK`.
