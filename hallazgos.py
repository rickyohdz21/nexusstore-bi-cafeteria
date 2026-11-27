"""
Fase 6 - Exploracion de hallazgos NO obvios.

Cada bloque responde una pregunta distinta con numeros:
  A. Margen % por producto
  B. Participacion en ventas vs participacion en utilidad (por producto)
  C. Rentabilidad por canal
  D. Descuentos que se comen el margen
  E. Productos "gema oculta" (poco volumen, mucho margen)
  F. Estacionalidad por producto / categoria

Uso:  python hallazgos.py
"""
import os

import pandas as pd

from estadistica import cargar_ventas

pd.set_option("display.width", 200)


def titulo(texto):
    print("\n" + "=" * 75)
    print(texto)
    print("=" * 75)


ventas = cargar_ventas()
# Lo que se habria cobrado sin descuento y lo que se "regalo" por descuento
ventas["ingreso_sin_desc"] = ventas["cantidad"] * ventas["precio_unitario"]
ventas["monto_descuento"] = ventas["ingreso_sin_desc"] - ventas["ingreso"]
ventas["costo_total"] = ventas["cantidad"] * ventas["costo"]
os.makedirs("resultados", exist_ok=True)

# ===================================================== A y B. por producto
titulo("A/B. POR PRODUCTO: unidades, ingreso, utilidad, margen y participaciones")
por_producto = ventas.groupby("producto").agg(
    ventas=("id_venta", "count"),
    unidades=("cantidad", "sum"),
    ingreso=("ingreso", "sum"),
    utilidad=("utilidad", "sum"),
)
por_producto["margen_%"] = por_producto["utilidad"] / por_producto["ingreso"] * 100
por_producto["%_unidades"] = por_producto["unidades"] / por_producto["unidades"].sum() * 100
por_producto["%_ingreso"] = por_producto["ingreso"] / por_producto["ingreso"].sum() * 100
por_producto["%_utilidad"] = por_producto["utilidad"] / por_producto["utilidad"].sum() * 100
# Brecha: cuanto mas pesa en utilidad que en ingreso (negativo = aporta menos de lo que vende)
por_producto["brecha_pp"] = por_producto["%_utilidad"] - por_producto["%_ingreso"]
por_producto = por_producto.sort_values("ingreso", ascending=False).round(1)
print(por_producto.to_string())
por_producto.to_csv("resultados/hallazgo_por_producto.csv")

# Utilidad por unidad: cuanto deja cada pieza vendida
ventas_unidad = por_producto["utilidad"] / por_producto["unidades"]
print("\nUtilidad promedio por UNIDAD vendida:")
print(ventas_unidad.sort_values().round(2).to_string())

# ======================================================== C. por canal
titulo("C. RENTABILIDAD POR CANAL")
por_canal = ventas.groupby("canal").agg(
    ventas=("id_venta", "count"),
    ingreso_sin_desc=("ingreso_sin_desc", "sum"),
    descuento=("monto_descuento", "sum"),
    ingreso=("ingreso", "sum"),
    utilidad=("utilidad", "sum"),
    con_descuento=("descuento", lambda d: (d > 0).mean() * 100),
)
por_canal["margen_%"] = por_canal["utilidad"] / por_canal["ingreso"] * 100
por_canal["desc_%_del_bruto"] = por_canal["descuento"] / por_canal["ingreso_sin_desc"] * 100
print(por_canal.round(1).to_string())
print("\n% de ventas de Combo desayuno por canal:")
print((ventas[ventas["producto"] == "Combo desayuno"].groupby("canal").size()
       / ventas.groupby("canal").size() * 100).round(1).to_string())

# ============================================================ D. descuentos
titulo("D. DESCUENTOS QUE SE COMEN EL MARGEN")
print(f"Total regalado en descuentos en el ano: ${ventas['monto_descuento'].sum():,.2f}")
print(f"Utilidad total del ano:                  ${ventas['utilidad'].sum():,.2f}")
d = ventas.groupby(["producto", "descuento"]).agg(
    ventas=("id_venta", "count"), utilidad=("utilidad", "sum"),
    descuento_dado=("monto_descuento", "sum")).round(2)
print("\nCombo desayuno por nivel de descuento:")
print(d.loc["Combo desayuno"].to_string())
print("\nDescuento como % del margen bruto de cada producto (precio - costo) / precio:")
cat = ventas.groupby("producto")[["precio_unitario", "costo"]].first()
cat["margen_lista_%"] = (cat["precio_unitario"] - cat["costo"]) / cat["precio_unitario"] * 100
cat["margen_con_10%"] = (cat["precio_unitario"] * 0.90 - cat["costo"]) / (cat["precio_unitario"] * 0.90) * 100
cat["margen_con_15%"] = (cat["precio_unitario"] * 0.85 - cat["costo"]) / (cat["precio_unitario"] * 0.85) * 100
print(cat.sort_values("margen_lista_%").round(1).to_string())

# ========================================================= E. gema oculta
titulo("E. GEMA OCULTA: poco volumen, mucho margen")
mediana_unidades = por_producto["unidades"].median()
mediana_margen = por_producto["margen_%"].median()
print(f"Mediana de unidades: {mediana_unidades}, mediana de margen: {mediana_margen:.1f}%")
gemas = por_producto[(por_producto["unidades"] < mediana_unidades) &
                     (por_producto["margen_%"] > mediana_margen)]
print(gemas[["unidades", "margen_%", "%_ingreso", "%_utilidad", "brecha_pp"]].to_string())

# ========================================================= F. estacionalidad
titulo("F. ESTACIONALIDAD por categoria (% del ingreso de cada mes)")
ventas["mes"] = ventas["fecha"].dt.to_period("M")
mezcla = ventas.pivot_table(index="mes", columns="categoria", values="ingreso", aggfunc="sum")
print((mezcla.div(mezcla.sum(axis=1), axis=0) * 100).round(1).to_string())
print("\nBebidas frias vs calientes, ingreso por mes:")
print(mezcla[["Bebidas calientes", "Bebidas frías"]].round(0).to_string())
