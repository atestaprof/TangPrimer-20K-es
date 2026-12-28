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
