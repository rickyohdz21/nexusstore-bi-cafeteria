# Guion de exposición — NexusStore BI: Cafetería (8–10 min)

**Antes de empezar, deja abiertas estas dos terminales:**
- **Terminal 1, dashboard:** `venv\Scripts\python -m http.server 8000` y el navegador en `http://localhost:8000/dashboard/`.
- **Terminal 2, API:** lista para correr `venv\Scripts\python api.py` en la demo.

Ten también abiertos `DECISIONES.md` y `limpieza.py` en el editor.

---

## 1. El negocio — 1 min
**Mostrar:** el dashboard, solo el título y los KPIs.

> "Mi negocio es una cafetería con 12 productos y 3 canales de venta: tienda, WhatsApp y web. Analicé un año completo, de noviembre 2025 a octubre 2026.
> Después de limpiar quedaron 1,515 ventas: **$157 mil de ingreso y $80 mil de utilidad**, un margen de 51%.
> Y el título ya les adelanta lo que encontré: el producto que más vendemos casi no nos deja ganancia."

## 2. Suciedad y decisiones — 2 min
**Mostrar:** la tabla de `DECISIONES.md` y luego la salida de `limpieza.py`.

> "Los datos venían sucios a propósito. Encontré 30 tipos de problemas y para cada uno decidí si **corregir, eliminar o marcar**, siempre con una razón.
> Tres ejemplos:
> - **Fechas:** venían en 5 formatos. Comprobé que eran día/mes porque 136 fechas tienen el primer número mayor que 12 y **ninguna** el segundo.
> - **Precios ×10:** tres ventas de pan a $280 cuando el catálogo dice $28. Lo corregí porque las otras 1,519 ventas cobran exactamente el precio del catálogo.
> - **Duplicados:** el Frappé estaba dado de alta dos veces y tres clientes tenían dos ids. Los fusioné y reasigné sus ventas, para no partir sus números.
>
> Nada se borró en silencio: pasé de 1,570 a 1,515 ventas, y las 55 que salieron están en un CSV, cada una con su motivo. Al final validé con SQL: cero ventas huérfanas, cero precios inválidos, cero violaciones de llave foránea."

## 3. Estadística y serie de tiempo — 2 min
**Mostrar:** la tabla de estadística de `Informe.md` y la gráfica mensual del dashboard.

> "El ticket típico, la **mediana, es de $79**, pero la **media es de $104**: unas pocas ventas grandes la jalan hacia arriba. Solo el 35% de las ventas supera la media, así que para hablar del cliente normal uso la mediana.
> Por categoría ya se asoma algo raro: **Alimentos trae el 35% del ingreso, pero solo el 15% de la utilidad.**
> En la serie mensual, el **pico es diciembre con $16,770**, 28% arriba del promedio. La media móvil de 3 meses (la línea azul) quita el ruido: baja después de las fiestas y se estabiliza alrededor de $12 mil. El margen se mantiene entre 47% y 57% todo el año: la temporada mueve el volumen, no la rentabilidad."

## 4. El hallazgo — 2–3 min
**Mostrar:** la gráfica de barras del dashboard (el combo en rojo) y luego la recomendación.

> "Esta es la gráfica más importante. Para cada producto, la barra clara es su parte del ingreso y la oscura su parte de la utilidad. En casi todos están parejas, o la utilidad es mayor. En el **Combo desayuno, no**: es **el 24.8% de lo que entra a caja, pero solo el 3.6% de lo que se gana.**
> ¿Por qué? Cuesta $72 y se vende en $79: gana $7 por combo, un margen de 9%, cuando el resto del menú gana entre 47% y 77%. Y peor: con 10% de descuento queda en $71.10, por debajo del costo. **Las 36 veces que se vendió con descuento, se vendió a pérdida.**
> No es obvio, porque mirando solo las ventas el combo parece el producto estrella.
>
> **Recomendación:** subirlo a $89 y sacarlo de las promociones. Con el mismo volumen, la utilidad crece **$5,634 al año, un 7% más**.
> Y la limitación honesta: no sé cuánta gente dejaría de comprarlo. Por eso calculé el colchón: **aunque se dejara de vender el 66% de los combos, se ganaría lo mismo que hoy.**"

## 5. Extras — 1–2 min
**Demo en vivo:**
1. En la terminal 2 corre `venv\Scripts\python api.py` y abre `http://localhost:5000/resumen`.
   > "La API devuelve los datos limpios. Los números son los mismos del dashboard, pero calculados en SQL."
2. Abre `http://localhost:5000/ventas?producto=P07&limite=3` para mostrar los filtros.
3. Corre `venv\Scripts\python cotizacion.py --cliente "Cliente invitado" --pedido P07:30,P01:30 --descuento 10`.
   > "Miren el aviso: el propio sistema detecta que con ese descuento el combo se vende a pérdida."

   Abre el PDF que se generó en `cotizaciones/`.

**Cierre (10 seg):** "En resumen: limpié 30 tipos de problemas sin borrar nada en silencio, y encontré que el producto que más vende es el que menos gana. Si se ajusta el precio, son $5,600 más al año."

---

# 10 preguntas difíciles (con respuesta corta)

1. **¿Por qué eliminaste las ventas de 180 y 250 unidades en lugar de corregirlas a 18 y 25?**
   Porque corregirlas sería adivinar: no sé si el error fue un cero de más o si el pedido fue real. Las otras 1,519 ventas son de 1 a 5 unidades, y solo esas dos sumarían $26 mil, lo que movería el mes pico y la media. Están guardadas en `ventas_excluidas.csv`; si el dueño confirma que fueron reales, se reincorporan.

2. **¿Cómo sabes que las fechas son día/mes y no mes/día?**
   Por los datos, no solo por la regla del kit: en `dd/mm/aaaa`, 136 fechas tienen el primer número mayor que 12 (no puede ser mes) y ninguna tiene el segundo mayor que 12.

3. **¿Por qué corregiste el año 2027 pero eliminaste el 1900?**
   Los `id_venta` van en orden cronológico, y las ventas vecinas de las de 2027 son de 2026 con el mismo día y mes: es un error de un dígito. El `1900-01-01` es un valor de relleno de "sin fecha"; no queda ninguna información real que corregir.

4. **¿Por qué los descuentos vacíos los pusiste en 0?**
   Porque el 82% de las ventas no tiene descuento y el schema define `DEFAULT 0`. La limitación: si alguna sí tenía descuento, su ingreso queda sobreestimado, como máximo un 15% en esas 67 filas.

5. **¿Por qué conservaste las 56 ventas sin cliente?**
   Porque son ventas reales con ingreso, probablemente de mostrador. Borrarlas subestimaría las ventas. La llave foránea permite `NULL`; solo se excluyen de los análisis por cliente.

6. **¿Y si al subir el combo a $89 la gente deja de comprarlo?**
   Lo calculé: a $89 cada combo deja $17 en vez de $7. Para ganar lo mismo que hoy bastan unos 170 combos de los 501, así que se puede perder hasta el 66% del volumen antes de ganar menos. Lo que no sé es la elasticidad real; por eso lo presento como escenario, no como promesa.

7. **¿Media o mediana? ¿Cuál usas?**
   Para describir al cliente típico, la mediana ($79), porque la distribución está sesgada a la derecha (media $104). Para proyectar totales, la media, porque media × número de ventas = total.

8. **¿Qué es la media móvil y por qué no aparece en noviembre y diciembre?**
   Es el promedio del mes actual y los dos anteriores; suaviza los altibajos para ver la tendencia. Noviembre y diciembre no tienen dos meses previos dentro del periodo, por eso quedan vacíos.

9. **¿Cómo demuestras que no modificaste las tablas raw y que no borraste nada en silencio?**
   `limpieza.py` solo hace `SELECT` sobre las `*_raw`; se pueden contar y siguen en 13 / 73 / 1570. Cada exclusión pasa por la función `excluir()`, que imprime cuántas filas son y las guarda con su motivo en `ventas_excluidas.csv` (55 filas = 1570 − 1515).

10. **El perfilado decía 35 ventas de clientes duplicados y la limpieza reasignó 34. ¿Por qué no cuadra?**
    Sí cuadra: una de esas 35 (`V0647`) tenía cantidad 0 y se excluyó antes del paso de reasignar. El orden de los pasos importa y está documentado en `DECISIONES.md`.

---

# Las 5 partes del código que más probablemente te pidan explicar

### 1. `convertir_fecha()` — `limpieza.py`
```python
partes = texto.split()
if len(partes) == 3 and partes[1] in MESES:
    texto = f"{partes[0]} {MESES[partes[1]]} {partes[2]}"
for formato in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%y", "%d %m %Y"]:
    try:
        return datetime.strptime(texto, formato)
    except ValueError:
        pass
return None
```
**En simple:**
- Si la fecha trae el mes en texto ("8 nov 2025"), primero cambia "nov" por "11" usando el diccionario `MESES`.
- Luego prueba los 4 formatos, uno por uno. `strptime` lanza un error si el texto no coincide con el formato; el `try/except` atrapa ese error y pasa al siguiente formato.
- En todos los formatos el día va antes que el mes (`%d` antes de `%m`).
- Si ninguno funciona, regresa `None`, y esa venta se excluye con su motivo.

### 2. La función `excluir()` dentro de `limpiar_ventas()` — `limpieza.py`
```python
def excluir(mascara, motivo):
    nonlocal v
    aviso(f"ELIMINAR - {motivo}", mascara.sum())
    fuera = v[mascara].copy()
    fuera["motivo"] = motivo
    excluidas.append(fuera)
    v = v[~mascara]
```
**En simple:**
- `mascara` es una columna de True/False que dice qué filas salen.
- La función imprime cuántas son (`mascara.sum()` cuenta los True), guarda esas filas con su motivo y deja en `v` solo las demás (`~` significa "lo contrario").
- `nonlocal v` permite cambiar la variable `v` de la función de afuera.
- Así ninguna fila se borra sin contarla ni sin dejar registro.

### 3. Fusión de duplicados con `mapa_ids` — `limpieza.py`
```python
duplicado = nombre_clave.duplicated(keep="first")
for i in prod[duplicado].index:
    id_original = prod.loc[nombre_clave == nombre_clave[i], "id_producto"].iloc[0]
    mapa_ids[prod.loc[i, "id_producto"]] = id_original
...
v["id_producto"] = v["id_producto"].replace(mapa_productos)   # P13 -> P04
```
**En simple:**
- `duplicated(keep="first")` marca como duplicado cada nombre repetido, excepto la primera vez que aparece; por eso se conserva el id más bajo.
- El diccionario `{'P13': 'P04'}` dice a dónde se mandan las ventas del producto eliminado.
- `replace` aplica ese cambio en la tabla de ventas.
- Con los clientes es igual, pero se detectan por email.

### 4. Guardar con llaves foráneas y validar huérfanas — `limpieza.py`
```python
cur.execute("PRAGMA foreign_keys = ON")
...
SELECT COUNT(*) FROM ventas v LEFT JOIN productos p ON v.id_producto = p.id_producto
WHERE p.id_producto IS NULL
```
**En simple:**
- SQLite no revisa las llaves foráneas a menos que se active con `PRAGMA`. Por eso se insertan primero productos y clientes, y al final ventas.
- El `LEFT JOIN` conserva todas las ventas aunque no encuentren producto. Las que no lo encuentran quedan con `NULL` del lado de productos; esas serían las "huérfanas", y el resultado debe ser 0.

### 5. Serie mensual y media móvil — `serie_tiempo.py`
```python
serie = ventas.set_index("fecha").resample("MS")[["ingreso", "utilidad"]].sum()
serie["ingreso_mm3"] = serie["ingreso"].rolling(3).mean()
pico = serie["ingreso"].idxmax()
```
**En simple:**
- `resample("MS")` junta las ventas por mes ("Month Start": cada mes queda fechado en su día 1) y suma el ingreso y la utilidad.
- `rolling(3).mean()` es una ventana de 3 meses que se va recorriendo: promedia el mes actual con los 2 anteriores.
- `idxmax()` regresa la fecha del mes con el ingreso más alto, que es el mes pico.
- Las fórmulas de ingreso y utilidad vienen de `estadistica.py`:
  - `ingreso = cantidad * precio_unitario * (1 - descuento)`
  - `utilidad = ingreso - cantidad * costo`
