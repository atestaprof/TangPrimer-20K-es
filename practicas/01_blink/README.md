# Práctica 01: Blink (Tang Primer 20K Dock)

Ejemplo básico en Verilog-2001 que divide el reloj de **27 MHz** del módulo Core para hacer parpadear un LED cada **~0.5 s** (lógica activa en bajo).

## Estructura

```text
practicas/01_blink/
├── Makefile           # Flujo automatizado con OSS CAD Suite
├── blink_dock.cst     # Asignación física de pines (Dock)
├── README.md          # Este manual
├── src/
│   └── blink.v        # Módulo principal
├── sim/               # Testbenches (opcional)
└── build/             # Salida de compilación (ignorado por Git)
```

## Asignación de Pines (`blink_dock.cst`)

| Señal | Pin FPGA | Elemento en Dock | Banco / `VCCIO` | Atributos `.cst` | Polaridad / Notas |
| :--- | :---: | :--- | :---: | :--- | :--- |
| `clk` | `H11` | Oscilador interno (Core) | Core (`3.3 V`) | `IO_TYPE=LVCMOS33 PULL_MODE=UP` | Reloj maestro de **27 MHz** |
| `rst_n` | `T10` | Botón `S0` | `BANK3` (`3.3 V`) | `IO_TYPE=LVCMOS33 PULL_MODE=UP` | Activo en bajo (corrección `D-02`: migrado desde `T3` en `BANK4`, `1.5 V`) |
| `led` | `C13` | `LED4` (serigrafía `0`) | `BANK3` (`3.3 V`) | `IO_TYPE=LVCMOS33 DRIVE=8` | Activo en bajo (`0` = encendido, `1` = apagado) |

> **Nota para Gowin EDA (`PR2017`):** El pin `C13` es un pin de propósito dual (**`DONE`**). Si compilas esta práctica en Gowin EDA, habilítalo como GPIO regular en `Project > Configuration > Dual Purpose Pin` para evitar el error `PR2017`.

> **Registro de corrección (`D-02`):** Anteriormente `rst_n` estaba asignado al pin `T3` (`BANK4`, `VCCIO = +1V5` fijo por la memoria DDR3) con `IO_TYPE=LVCMOS33`. Se reasignó a **`T10`** (`S0`, `BANK3`, `3.3 V`) para garantizar compatibilidad eléctrica y consistencia con la documentación de la tarjeta Dock.
