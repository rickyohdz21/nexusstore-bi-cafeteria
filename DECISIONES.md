# DECISIONES DE LIMPIEZA — NexusStore BI (Cafetería)

Todos los números salen de `python perfilado.py` (salida completa en `evidencias/02_perfilado.txt`).
Las tablas `*_raw` no se modifican: la limpieza se hace en Python y el resultado va a las tablas limpias.

**Cómo leer la tabla**
- **Cuántas filas**: filas donde aparece el problema.
- **Filas afectadas**: filas que cambian o salen por la decisión, incluidas las de otras tablas (por ejemplo, las ventas que se reasignan al fusionar un producto).
- En **ventas** los conteos se hicieron *después* de quitar los 46 duplicados exactos (1570 → 1524), porque ese es el primer paso de la limpieza. Comprobé que ningún duplicado tenía además otro problema.
- **Corregir** = el valor correcto se puede deducir sin adivinar. **Eliminar** = la fila no tiene información confiable y se queda fuera de la tabla limpia, aunque se guarda en un archivo de excluidas para auditoría (nunca se borra en silencio). **Marcar** = el dato falta y se guarda como `NULL`; la fila se conserva.

## Productos (13 filas)

| # | Problema | Ejemplo real | Cuántas filas | Decisión | Justificación | Filas afectadas |
|---|---|---|---|---|---|---|
| P1 | Categoría con espacios al inicio o al final | `' Bebidas frías'` (P06), `'Alimentos '` (P08) | 2 | Corregir: `strip()` | Es la misma categoría; el espacio solo parte el `GROUP BY` en dos grupos. | 2 |
| P2 | Categoría con mayúsculas distintas | `'postres'` (P10), `'POSTRES'` (P11) | 2 | Corregir a `Postres` | Sin esto "Postres" sale como dos categorías en las gráficas. | 2 |
| P3 | Costo con coma decimal | P07 Combo desayuno: `"72,00"` | 1 | Corregir a `72.00` | Formato local de decimales; el valor es claro. | 1 |
| P4 | Precio con signo `$` | P12 Café en grano: `$185.00` | 1 | Corregir a `185.00` | El `$` impide convertir a número; el valor no cambia. | 1 |
| P5 | Producto duplicado con otro id | P13 `FRAPPÉ ` = P04 `Frappé` (misma categoría, costo 28 y precio 68) | 1 | Eliminar P13 y **reasignar sus ventas a P04** | Es el mismo artículo capturado dos veces. Me quedo con P04 porque es el id original (más bajo) y el nombre está bien escrito. Si no reasigno, el Frappé aparece partido en dos productos y sus ventas quedan subestimadas. | 1 producto + **28 ventas** reasignadas |

## Clientes (73 filas)

| # | Problema | Ejemplo real | Cuántas filas | Decisión | Justificación | Filas afectadas |
|---|---|---|---|---|---|---|
| C1 | Nombre con espacios de más o mal capitalizado | `'PAOLA VÁZQUEZ JIMÉNEZ'` (C005), `'carlos gonzález reyes'` (C011), `'  Fernanda Morales Castillo'` (C050), `'María López Vázquez  '` (C070) | 8 | Corregir: quitar espacios extra y `.title()` | Es presentación, no cambia a la persona. 3 de estas 8 filas además salen en C6. | 8 |
| C2 | Ciudad mal escrita | `irapuato` (3), `querétaro` (2), `salamanca` (1), `apaseo el grande` (1), `CELAYA`, `Celaya Gto`, `Celaya, Gto.` (1 c/u) | 10 | Corregir con un diccionario a 6 ciudades: Celaya, Salamanca, Querétaro, Irapuato, León, Apaseo el Grande | "Celaya, Gto." y "Celaya" son la misma ciudad. Uso diccionario y no `.title()` porque `.title()` escribiría "Apaseo **E**l Grande". | 10 |
| C3 | Email vacío | C036, C049, C057 | 3 | Marcar (`NULL`) | El email es opcional en el schema y no se usa en el análisis; borrar al cliente haría perder sus ventas. | 3 |
| C4 | Email inválido | `raul.castillo15@@yahoo.com.mx` (C039), `carlos.ramirez3@outlook.con` (C043), `gabriela.flores19hotmail.com` (C061) | 3 | Marcar (`NULL`) y conservar al cliente | Aunque el error "parezca" obvio, corregirlo es adivinar: un correo mal adivinado le llega a otra persona. Para el análisis no hace falta. | 3 |
| C5 | `fecha_alta` en otros formatos | `20/06/2024` (C016), `15-03-24` (C046), `6 sep 2024` (C056), `1 ago 2024` (C070) | 10 | Corregir: leer como **día/mes/año**, meses en español y `aa` → `20aa` | El formato local es día/mes/año (lo dice el kit). Ninguna fecha resulta imposible después de convertir. | 10 |
| C6 | Mismo cliente con dos ids (mismo email y misma fecha de alta; el nombre solo cambia en acentos y espacios) | C071 `Jose  Lopez Diaz` = C064 `José López Díaz`; C072 = C004 (Paola Rodríguez Castillo); C073 = C068 (Pablo Flores Ortiz) | 3 duplicados (6 filas involucradas) | Eliminar C071, C072 y C073 y **reasignar sus ventas** a C064, C004 y C068 | Coinciden el email y la fecha de alta, así que es la misma persona. Me quedo con el id más bajo (el original), que además tiene los acentos bien. Sin fusionar, en "clientes únicos" saldrían 3 de más y el gasto de esas personas quedaría partido. | 3 clientes + **35 ventas** reasignadas |

## Ventas (1570 filas → 1524 sin duplicados)

| # | Problema | Ejemplo real | Cuántas filas | Decisión | Justificación | Filas afectadas |
|---|---|---|---|---|---|---|
| V1 | Filas duplicadas exactas (mismo `id_venta` y mismo contenido) | `V0866` aparece 2 veces, idéntica | 46 sobrantes (46 ids repetidos, 0 con contenido distinto) | Eliminar la copia y conservar una | Es la misma venta cargada dos veces. Si se queda, ese ingreso se cuenta doble. No hay ningún id repetido con datos distintos, así que no hay conflicto que resolver. | 46 |
| V2 | Fecha en formato no ISO | `01/11/2025`, `10-11-25`, `12 nov 2025`, `8 nov 2025` | 461 (229 `dd/mm/aaaa` + 113 `dd-mm-aa` + 119 con mes en texto) | Corregir: leer como **día/mes/año** | En `dd/mm/aaaa` hay 136 filas con el primer número > 12 y **ninguna** con el segundo > 12: el primero es el día. Si se leyera mes/día, esas 136 fechas serían imposibles. | 461 |
| V3 | Año 2027 (fuera del periodo) | `V0865 2027-05-16`, con vecinas `V0864 2026-05-16` y `V0866 18-05-26` | 2 | Corregir el año a 2026 | Los `id_venta` siguen el orden cronológico y las vecinas de ambas filas son de 2026 con el mismo día y mes. Es un error de un dígito en el año. | 2 |
| V4 | Fecha `1900-01-01` (valor de relleno) | `V1399`, `V1439` | 2 | Eliminar | 1900 no es un error de dedo: es un valor por defecto cuando falta la fecha. No queda información; podría estimarla con las vecinas, pero sería inventar la fecha de una serie de tiempo. Son 2 de 1524 filas (0.13%). | 2 |
| V5 | Canal escrito de 11 formas distintas | `'Tienda '`, `' tienda'`, `TIENDA`, `WHATSAPP `, `whats app`, `WhatsApp`, `web `, `WEB` | 547 | Corregir a 3 valores: `tienda`, `whatsapp`, `web` | `strip()` + `lower()` + quitar el espacio de "whats app". Sin esto la rentabilidad por canal sale partida en 14 grupos. | 547 |
| V6 | `precio_unitario` con `$` o coma decimal | `$35.00`, `79,00` | 196 (118 con `$` + 78 con coma) | Corregir a número | Mismo valor, distinto formato. | 196 |
| V7 | `precio_unitario` 10 veces el de catálogo | `V0001` P09 Pan de la casa a **280.00** (catálogo 28); `V0984` P02 a 480 (48); `V1164` P01 a 350 (35) | 3 | Corregir al precio de catálogo | De las 1522 ventas con producto válido, las otras 1519 cobran **exactamente** el precio de catálogo. Un ×10 exacto es un cero de más al capturar. Dejarlo inflaría el ingreso de esas 3 filas 10 veces. | 3 |
| V8 | Descuento vacío | 51 en tienda, 10 en whatsapp, 6 en web | 67 | Corregir a `0` | El 82% de las ventas no tiene descuento y el schema define `DEFAULT 0`. Limitación: si alguna sí lo tenía, el ingreso de esas filas queda sobreestimado, como máximo un 15%. | 67 |
| V9 | Descuento como porcentaje | `15%`, `10%` | 41 | Corregir: quitar `%` y dividir entre 100 → `0.15`, `0.10` | El schema pide fracción (0.10 = 10%). | 41 |
| V10 | Descuento como entero | `15`, `10` | 26 | Corregir: si es > 1, dividir entre 100 | Un descuento de 15 (1500%) es imposible; 15 = 15%. | 26 |
| V11 | Cantidad 0 | `V0374` (P01), `V0647` (P01) | 2 | Eliminar | Una venta de 0 unidades no tiene ingreso ni es una venta. | 2 |
| V12 | Cantidad negativa | `V0185`: −2 Combo desayuno | 1 | Eliminar | Parece una devolución, pero no hay forma de ligarla a la venta original y el negocio no registra devoluciones en otra parte. Restarla mezclaría dos conceptos. | 1 |
| V13 | Cantidad atípica | `V0736`: **180** cafés americanos (whatsapp); `V1162`: **250** combos desayuno (tienda) | 2 | Eliminar (se guardan en excluidas) | Las otras 1519 ventas tienen entre 1 y 5 unidades. Solas sumarían $6,300 y $19,750, lo que movería el mes pico y la media. No hay registro de pedidos de evento que las respalde. Si el dueño confirma que fueron reales, se reincorporan. | 2 |
| V14 | `id_producto` en minúscula | `V0790`: `p07` | 1 | Corregir a `P07` | Su precio (79) coincide con el de P07. | 1 |
| V15 | `id_producto` que no existe | `V0424` y `V1495`: `P99` | 2 | Eliminar | No hay P99 en el catálogo. Su precio (28 y 52) se parece al de P09 y al de P03, pero reasignarlas sería adivinar; sin producto no hay costo ni utilidad. | 2 |
| V16 | Venta del producto duplicado P13 | 28 ventas de `P13` | 28 | Reasignar a `P04` | Ver P5. | 28 |
| V17 | Venta de un cliente duplicado | 35 ventas de C071/C072/C073 | 35 | Reasignar a C064/C004/C068 | Ver C6. | 35 |
| V18 | `id_cliente` vacío | 56 ventas (39 tienda, 12 whatsapp, 5 web) | 56 | Marcar (`NULL`) y conservar | Es una venta real sin cliente registrado (mostrador). El ingreso existe; borrarla subestima las ventas. La llave foránea permite `NULL`. Solo se excluyen de los análisis por cliente. | 56 |
| V19 | `id_cliente` que no existe en clientes | — | 0 | Nada que hacer | Revisado: todos los ids no vacíos existen. Después de reasignar (V17) se vuelve a validar en SQL. | 0 |

### Observaciones que no son errores, pero sirven para el análisis
- **Descuento por canal**: el 15% solo aparece en **web** y el 10% solo en tienda y whatsapp. Es coherente, así que no hay que corregir nada; sirve para analizar la rentabilidad por canal.
- **Margen del Combo desayuno (P07)**: costo 72 y precio 79, margen de **8.9%**, frente a 49–77% del resto del catálogo. No es un error de datos (el costo viene con coma, pero el valor es el mismo): es candidato a hallazgo en la Fase 6.

## Resumen real de la limpieza: filas antes → después

Resultado de `python limpieza.py` (salida completa en `evidencias/03_limpieza.txt`).

| Tabla | Antes (raw) | Después (limpia) | Qué salió y por qué |
|---|---|---|---|
| productos | 13 | **12** | 1: P13 fusionado en P04 |
| clientes | 73 | **70** | 3: C071, C072 y C073 fusionados en C064, C004 y C068 |
| ventas | 1570 | **1515** | 55 en total, cada una con su motivo en `evidencias/ventas_excluidas.csv` |

**Detalle de las 55 ventas excluidas**

| Motivo | Filas |
|---|---|
| Fila duplicada exacta (V1) | 46 |
| Fecha `1900-01-01` (V4) | 2 |
| Cantidad 0 (V11) | 2 |
| Cantidad negativa (V12) | 1 |
| Cantidad atípica: 180 y 250 (V13) | 2 |
| `id_producto` P99 inexistente (V15) | 2 |
| **Total** | **55** |

Del total de ventas raw, el 96.5% llega a la tabla limpia. Fuera de los duplicados, que no son información nueva, solo se pierden 9 filas (0.6%).

**Dos conteos que cambian respecto al perfilado (y por qué es correcto)**
- **`fecha_alta` convertidas: 9, no 10.** C071 tenía una de las fechas raras y se fusionó *antes* de convertir fechas, así que su fila ya no existía en ese paso.
- **Ventas reasignadas de clientes duplicados: 34, no 35.** Una de las 35 (`V0647`, de C072) tenía cantidad 0 y se excluyó antes de reasignar.

**Validación con SQL sobre las tablas limpias**

Todas las consultas de control dan 0:
- Ventas huérfanas de producto o de cliente.
- Cantidad ≤ 0 o > 20.
- Precio ≤ 0 o distinto al del catálogo.
- Descuento fuera de 0–1.
- Fecha fuera de nov-2025 a oct-2026.
- Canal distinto de los 3 válidos.
- Violaciones de llave foránea, revisadas con `PRAGMA foreign_keys = ON` y `foreign_key_check`.

Quedan **56 ventas con `id_cliente` NULL**, permitidas a propósito por la decisión V18.
