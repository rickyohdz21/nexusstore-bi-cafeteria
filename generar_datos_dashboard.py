"""
Fase 7 - Genera dashboard/datos.json, el UNICO archivo que lee el dashboard.

Asi el HTML no calcula nada: Python hace toda la estadistica y el
dashboard solo dibuja. Si cambian los datos, se vuelve a correr este script.

Uso:  python generar_datos_dashboard.py
"""
import json
import os

import pandas as pd

from estadistica import cargar_ventas
from serie_tiempo import serie_mensual, MESES_ES

COMBO = "Combo desayuno"
PRECIO_PROPUESTO = 89

ventas = cargar_ventas()
serie = serie_mensual(ventas)
combo = ventas[ventas["producto"] == COMBO]

ingreso_total = ventas["ingreso"].sum()
utilidad_total = ventas["utilidad"].sum()

# ---- por producto: % del ingreso y % de la utilidad (grafica del hallazgo)
por_producto = ventas.groupby("producto")[["ingreso", "utilidad"]].sum()
por_producto = por_producto.sort_values("ingreso", ascending=False)
productos = []
for nombre, fila in por_producto.iterrows():
    productos.append({
        "producto": nombre,
        "pct_ingreso": round(fila["ingreso"] / ingreso_total * 100, 1),
        "pct_utilidad": round(fila["utilidad"] / utilidad_total * 100, 1),
        "margen": round(fila["utilidad"] / fila["ingreso"] * 100, 1),
    })

# ---- escenario recomendado: precio $89 y sin descuentos, mismo volumen
unidades_combo = int(combo["cantidad"].sum())
costo_combo = float(combo["costo"].iloc[0])
utilidad_combo = combo["utilidad"].sum()
utilidad_propuesta = unidades_combo * (PRECIO_PROPUESTO - costo_combo)
ganancia_extra = utilidad_propuesta - utilidad_combo
unidades_minimas = utilidad_combo / (PRECIO_PROPUESTO - costo_combo)

# ---- serie mensual
pico = serie["ingreso"].idxmax()
meses = []
for fecha, fila in serie.iterrows():
    meses.append({
        "mes": f"{MESES_ES[fecha.month - 1]} {str(fecha.year)[2:]}",
        "ingreso": round(fila["ingreso"], 2),
        "utilidad": round(fila["utilidad"], 2),
        # media movil: None en los 2 primeros meses (JSON lo guarda como null)
        "ingreso_mm3": None if pd.isna(fila["ingreso_mm3"]) else round(fila["ingreso_mm3"], 2),
        "es_pico": bool(fecha == pico),
    })

datos = {
    "periodo": "nov 2025 – oct 2026",
    "kpis": {
        "ingreso_total": round(ingreso_total, 2),
        "utilidad_total": round(utilidad_total, 2),
        "margen_global": round(utilidad_total / ingreso_total * 100, 1),
        "num_ventas": int(len(ventas)),
    },
    "combo": {
        "precio": float(combo["precio_unitario"].iloc[0]),
        "costo": costo_combo,
        "unidades": unidades_combo,
        "pct_ingreso": next(p["pct_ingreso"] for p in productos if p["producto"] == COMBO),
        "pct_utilidad": next(p["pct_utilidad"] for p in productos if p["producto"] == COMBO),
        "ventas_a_perdida": int((combo["utilidad"] < 0).sum()),
        "precio_propuesto": PRECIO_PROPUESTO,
        "ganancia_extra_anual": round(ganancia_extra, 2),
        "ganancia_extra_pct": round(ganancia_extra / utilidad_total * 100, 1),
        "puede_perder_pct": round((1 - unidades_minimas / unidades_combo) * 100, 1),
    },
    "pico": {"mes": f"{MESES_ES[pico.month - 1]} {pico.year}",
             "ingreso": round(serie.loc[pico, "ingreso"], 2)},
    "serie": meses,
    "productos": productos,
}

os.makedirs("dashboard", exist_ok=True)
with open("dashboard/datos.json", "w", encoding="utf-8") as f:
    json.dump(datos, f, ensure_ascii=False, indent=2)

print("Guardado dashboard/datos.json")
print("KPIs:", datos["kpis"])
print("Combo:", datos["combo"])
print("Pico:", datos["pico"])
