# Informe — NexusStore BI: Cafetería
**Periodo:** noviembre 2025 – octubre 2026 · **Proyecto individual**

## 1. El negocio
Una cafetería con 12 productos en 6 categorías (bebidas calientes, bebidas frías, alimentos, postres, panadería y café en grano para llevar). Vende por 3 canales: **tienda** (60% del ingreso), **WhatsApp** (25%) y **web** (15%). En el año registró **1,515 ventas válidas** que suman **$157,182 de ingreso** y **$80,500 de utilidad** (margen global de 51.2%).

## 2. Suciedad de los datos y decisiones
Los datos llegaron con 30 tipos de problemas. Están documentados uno por uno en `DECISIONES.md`, con su ejemplo real, cuántas filas afecta y su justificación. Los más importantes:

- **Fechas en 5 formatos.** 461 ventas no venían en formato ISO. Confirmé el orden día/mes porque 136 fechas tienen el primer número mayor que 12 y ninguna el segundo. Dos ventas con año 2027 se corrigieron a 2026, porque las ventas vecinas por id son de 2026 con el mismo día y mes. Dos con `1900-01-01` se eliminaron: es un valor de relleno.
- **Duplicados.** 46 ventas duplicadas exactas se eliminaron. El Frappé estaba registrado dos veces (P04 y P13) y tres clientes tenían dos ids. Se fusionaron, y sus 28 y 34 ventas se reasignaron al id original.
- **Precios y descuentos.** El `$` y la coma decimal se convirtieron a número (196 ventas). Tres precios venían 10 veces más altos que el del catálogo y se corrigieron, porque el resto de las ventas cobra exactamente el precio del catálogo. Los descuentos venían en cuatro formatos (`0.15`, `15%`, `15` y vacío) y se llevaron a fracción.
- **Valores inválidos que se eliminaron.** Cantidades 0 o negativas (3), cantidades atípicas de 180 y 250 unidades cuando el resto va de 1 a 5 (2), y un producto inexistente, P99 (2).
- **Datos que se conservaron como `NULL`.** 56 ventas sin cliente (son ventas de mostrador con ingreso real) y 6 emails vacíos o inválidos. No los "adiviné".

**Resultado:** productos 13 → 12, clientes 73 → 70, ventas 1570 → 1515. Las 55 ventas excluidas están en `evidencias/ventas_excluidas.csv`, cada una con su motivo. Validé las tablas limpias con SQL: 0 ventas huérfanas, 0 precios distintos al del catálogo, 0 cantidades o descuentos inválidos y 0 violaciones de llave foránea.

## 3. Estadística
| Por venta | n | Media | Mediana | Mín | Máx | Desv. est. |
|---|---|---|---|---|---|---|
| Ingreso | 1515 | $103.75 | $79.00 | $23.80 | $740.00 | $78.92 |
| Utilidad | 1515 | $53.13 | $38.00 | −$14.55 | $360.00 | $43.89 |

El ticket típico (la mediana) es de $79. La media sube a $104 porque pocas ventas grandes la jalan hacia arriba; solo el 35% de las ventas supera la media. Por categoría, **Alimentos genera el 35% del ingreso pero solo el 15% de la utilidad**, mientras que Bebidas calientes genera el 30% del ingreso y el 42% de la utilidad.

**Serie mensual:** el mes pico es **diciembre 2025, con $16,770** (+28% sobre el promedio mensual de $13,098). El mes más bajo es agosto 2026, con $10,450. La media móvil de 3 meses baja de dic–feb a primavera y se estabiliza entre $11,700 y $12,800, con repunte en sep–oct. El margen mensual se mantiene entre 47% y 57%: la estacionalidad cambia el volumen, no la rentabilidad.

## 4. Hallazgo
**El Combo desayuno es lo que más vende y lo que menos gana.** Es el producto #1 en ingreso (**24.8%**), pero deja solo el **3.6% de la utilidad**. Cuesta $72 y se vende en $79, un margen de 8.9% contra 47–77% del resto del menú. Además, las **36 ventas que tuvo con descuento (10% o 15%) se hicieron por debajo del costo**.

No es obvio porque, si el dueño mira solo las ventas, el combo parece su producto estrella. El problema aparece únicamente al cruzar las ventas con el costo.

## 5. Recomendación
**Subir el combo a $89 (+$10) y sacarlo de las promociones.** Con el mismo volumen del año (501 combos), la utilidad crecería **$5,634 al año (+7%)**. Aunque se dejara de vender hasta el **66% de los combos**, la cafetería ganaría lo mismo que hoy con ese producto.

En paralelo conviene revisar la receta o el proveedor: cada $1 menos de costo representa unos $500 más al año.

## 6. Limitaciones
- **No conocemos la elasticidad del precio.** Los escenarios suponen el mismo volumen; por eso calculé el colchón del 66%.
- **No hay número de ticket.** No se puede saber si el combo atrae clientes que además compran otros productos.
- **El costo es el del catálogo**, que se supone fijo todo el año.
- **Hay un solo año de datos.** La estacionalidad (pico en diciembre) no se puede confirmar como patrón.
- **Decisiones con efecto en los totales.** Excluir las 2 cantidades atípicas ($26,050 en ventas) y tomar los descuentos vacíos como 0 cambia los totales. Si el dueño confirma que esas compras grandes fueron reales, se reincorporan.
