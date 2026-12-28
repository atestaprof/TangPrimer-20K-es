# Documentación — Tang Primer 20K Dock (`GW2A-LV18PG256C8/I7`)

Manual Técnico Maestro en español generado a partir de la documentación oficial de Gowin Semiconductor, los esquemáticos de la placa Dock (Rev. 3709 / 3713) y la auditoría de los ejemplos del repositorio.

## Entregables compilados

* **Libro Interactivo (HTML offline):** [`Manual_Maestro_TangPrimer20K_Dock.html`](./Manual_Maestro_TangPrimer20K_Dock.html) *(descargar y abrir en navegador)*
* **Edición Imprimible (PDF, 70 págs.):** [`Manual_Maestro_TangPrimer20K_Dock.pdf`](./Manual_Maestro_TangPrimer20K_Dock.pdf)

## Lectura directa en GitHub (Capítulos fuente)

1. [Arquitectura y Pinout (Dock Rev. 3709 / 3713)](./manual_src/01_arquitectura_y_pinout.md)
2. [Entorno Dual: Gowin EDA y OSS CAD Suite](./manual_src/02_entorno_ide_y_oss.md)
3. [Diseño HDL y Síntesis](./manual_src/03_diseno_hdl_y_sintesis.md)
4. [Restricciones Físicas (`.cst`) y de Tiempo (`.sdc`)](./manual_src/04_restricciones_fisicas_y_timing.md)
5. [Programación, Depuración y Periféricos](./manual_src/05_programacion_depuracion_y_perifericos.md)
6. [Ejemplos Base (`01_blink` y catálogo oficial)](./manual_src/06_ejemplos_base.md)
7. [Glosario Técnico](./manual_src/07_glosario.md)

## Cómo recompilar el Manual Maestro

Tras editar cualquier archivo en `docs/manual_src/`, ejecuta desde la raíz del repositorio:

```bash
python3 docs/build_manual.py
