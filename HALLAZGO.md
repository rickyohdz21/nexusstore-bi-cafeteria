# Hallazgo — El Combo desayuno es lo que más vende y lo que menos gana

Números de `python hallazgo_combo.py` (salida en `evidencias/06_hallazgo_combo.txt`; gráfica en `resultados/hallazgo_combo.png`).

## En una frase
El Combo desayuno es el **producto #1 en ingreso (24.8% de lo que entra a caja)**, pero deja solo el **3.6% de la utilidad**. Gana **$7 por combo** (margen de 8.9%), y con cualquier descuento **se vende a pérdida**.

## Evidencia
| Dato | Combo desayuno | Resto del menú |
|---|---|---|
| Unidades vendidas en el año | 501 (17.1% del total, #1) | — |
| % del ingreso | **24.8%** | 75.2% |
| % de la utilidad | **3.6%** | 96.4% |
| Margen sobre ingreso | **7.4%** | 65.7% |
| Utilidad por unidad | **$5.75** | de $18.53 (pan) a $85.24 (café en grano) |
| Ventas a pérdida | **36** (todas con descuento de 10% o 15%), −$183 en total | 0 |

**Por qué no es obvio:** si el dueño ve solo las ventas, el combo parece su producto estrella. El problema aparece únicamente al cruzar las ventas con el costo: con precio $79 y costo $72, un descuento de 10% lo deja en $71.10, por debajo del costo.

## Impacto en dinero (mismo volumen del año: 501 combos)
| Escenario | Utilidad del combo | Cambio en el año | Cambio en la utilidad total | Volumen que se puede perder sin ganar menos que hoy |
|---|---|---|---|---|
| Actual ($79, con descuentos) | $2,883 | — | — | — |
| Quitarle los descuentos | $3,507 | +$624 | +0.8% | 17.8% |
| Subir a $85 | $5,842 | +$2,959 | +3.7% | 50.6% |
| **Subir a $89 y sin descuentos** | **$8,517** | **+$5,634** | **+7.0%** | **66.2%** |
| Subir a $95 | $10,773 | +$7,890 | +9.8% | 73.2% |
| Bajar el costo a $65 (receta/proveedor) | $6,390 | +$3,507 | +4.4% | 54.9% |

**Recomendación:** subir el combo a **$89** (+$10, 13%) y **excluirlo de los descuentos**. Con el mismo volumen, la utilidad anual crecería unos **$5,600 (+7%)**. Aunque se dejara de vender **2 de cada 3 combos**, el negocio seguiría ganando lo mismo que hoy con ese producto. En paralelo conviene revisar la receta o el proveedor, porque cada $1 menos de costo son unos $500 más al año.

## Limitaciones honestas
1. **No conocemos la elasticidad del precio.** Los escenarios suponen el mismo volumen, y es probable que algunas personas dejen de comprar el combo. Por eso calculé el "colchón": a $89 se puede perder hasta el 66% del volumen antes de ganar menos que hoy.
2. **El combo puede atraer clientes que también compran otras cosas.** Los datos no traen el número de ticket, así que no se puede ver qué más compró quien llevó combo. Si el combo funciona como "gancho", parte de su valor está en esas otras compras.
3. **El costo de $72 viene del catálogo** y se supone fijo todo el año. Si el costo real cambió, el margen también.
4. **Es un solo año de datos** (nov 2025 – oct 2026) de una cafetería.
