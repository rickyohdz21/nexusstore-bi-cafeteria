"""
Fase 6 - Hallazgo elegido: "El Combo desayuno es el producto que mas vende
y el que menos gana".

1) Evidencia: % del ingreso vs % de la utilidad por producto.
2) Impacto en dinero de varios escenarios (subir precio, quitar descuentos,
   bajar costo), suponiendo el MISMO volumen del ano.
3) Colchon: cuantas unidades se pueden perder con el precio nuevo antes de
   ganar menos que hoy (responde a "¿y si la gente deja de comprarlo?").

Uso:  python hallazgo_combo.py
Salida: resultados/hallazgo_combo_escenarios.csv, resultados/hallazgo_combo.png
"""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from estadistica import cargar_ventas

pd.set_option("display.width", 200)
COMBO = "Combo desayuno"

ventas = cargar_ventas()
combo = ventas[ventas["producto"] == COMBO]

# ------------------------------------------------------------ 1. evidencia
por_producto = ventas.groupby("producto")[["ingreso", "utilidad"]].sum()
por_producto["%_ingreso"] = por_producto["ingreso"] / por_producto["ingreso"].sum() * 100
por_producto["%_utilidad"] = por_producto["utilidad"] / por_producto["utilidad"].sum() * 100
por_producto = por_producto.sort_values("%_ingreso", ascending=False)

unidades = combo["cantidad"].sum()
costo = combo["costo"].iloc[0]
precio = combo["precio_unitario"].iloc[0]
utilidad_actual = combo["utilidad"].sum()
utilidad_total = ventas["utilidad"].sum()

print("EVIDENCIA")
print(f"  Unidades vendidas del combo en el ano: {unidades}")
print(f"  Precio ${precio:.2f} | costo ${costo:.2f} | ganancia por unidad sin descuento ${precio - costo:.2f}")
print(f"  % del ingreso total:  {por_producto.loc[COMBO, '%_ingreso']:.1f}%  (lugar 1 de {len(por_producto)})")
print(f"  % de la utilidad:     {por_producto.loc[COMBO, '%_utilidad']:.1f}%")
print(f"  Margen del combo: {utilidad_actual / combo['ingreso'].sum() * 100:.1f}%  vs  "
      f"resto del menu: {(utilidad_total - utilidad_actual) / (ventas['ingreso'].sum() - combo['ingreso'].sum()) * 100:.1f}%")
perdida = combo[combo["utilidad"] < 0]
print(f"  Ventas del combo a PERDIDA (todas con descuento): {len(perdida)}, "
      f"suman ${perdida['utilidad'].sum():,.2f}")


# ----------------------------------------------------------- 2. escenarios
def utilidad_escenario(nuevo_precio, nuevo_costo, con_descuentos):
    """Recalcula la utilidad del combo con las MISMAS ventas del ano,
    cambiando precio, costo y/o quitando descuentos."""
    descuento = combo["descuento"] if con_descuentos else 0
    ingreso = combo["cantidad"] * nuevo_precio * (1 - descuento)
    return (ingreso - combo["cantidad"] * nuevo_costo).sum()


escenarios = [
    ("Actual", precio, costo, True),
    ("Sin descuentos al combo", precio, costo, False),
    ("Precio $85", 85, costo, True),
    ("Precio $89", 89, costo, True),
    ("Precio $89 y sin descuentos", 89, costo, False),
    ("Precio $95", 95, costo, True),
    ("Bajar costo a $65 (proveedor/receta)", precio, 65, True),
]
filas = []
for nombre, p, c, con_desc in escenarios:
    u = utilidad_escenario(p, c, con_desc)
    # Colchon: con lo que deja cada unidad en este escenario (u / unidades),
    # ¿cuantas unidades bastan para igualar la utilidad actual?
    utilidad_por_unidad = u / unidades
    unidades_min = utilidad_actual / utilidad_por_unidad
    filas.append({
        "escenario": nombre,
        "precio": p,
        "costo": c,
        "margen_%": round((p - c) / p * 100, 1),
        "utilidad_combo": round(u, 2),
        "cambio_vs_actual": round(u - utilidad_actual, 2),
        "cambio_utilidad_total_%": round((u - utilidad_actual) / utilidad_total * 100, 1),
        "puede_perder_%_unidades": abs(round((1 - unidades_min / unidades) * 100, 1)),
    })
tabla = pd.DataFrame(filas)
print("\nESCENARIOS (mismo volumen de ventas del ano)")
print(tabla.to_string(index=False))
tabla.to_csv("resultados/hallazgo_combo_escenarios.csv", index=False)

# Precio que haria falta para un margen de referencia del 30%
margen_objetivo = 0.30
print(f"\nPrecio necesario para un margen de {margen_objetivo:.0%}: ${costo / (1 - margen_objetivo):.2f}")

# ---------------------------------------------------------- 3. grafica
fig, ax = plt.subplots(figsize=(10, 5.5))
y = range(len(por_producto))
colores_ing = ["#d1495b" if p == COMBO else "#bdbdbd" for p in por_producto.index]
colores_uti = ["#7a1f2b" if p == COMBO else "#6e6e6e" for p in por_producto.index]
ax.barh([i - 0.2 for i in y], por_producto["%_ingreso"], height=0.4,
        color=colores_ing, label="% del ingreso")
ax.barh([i + 0.2 for i in y], por_producto["%_utilidad"], height=0.4,
        color=colores_uti, label="% de la utilidad")
ax.set_yticks(list(y))
ax.set_yticklabels(por_producto.index)
ax.invert_yaxis()                                   # el que mas vende arriba
ax.set_xlabel("% del total del ano")
i_combo = list(por_producto.index).index(COMBO)
ax.annotate(f"{por_producto.loc[COMBO, '%_ingreso']:.1f}% del ingreso\n"
            f"pero solo {por_producto.loc[COMBO, '%_utilidad']:.1f}% de la utilidad",
            xy=(por_producto.loc[COMBO, "%_ingreso"], i_combo),
            xytext=(14, i_combo + 2.2), color="#d1495b", fontweight="bold",
            arrowprops=dict(arrowstyle="->", color="#d1495b"))
ax.set_title("El Combo desayuno vende mas que nada y casi no deja ganancia", loc="left")
for lado in ["top", "right"]:
    ax.spines[lado].set_visible(False)
ax.legend(frameon=False, loc="lower right")
fig.tight_layout()
fig.savefig("resultados/hallazgo_combo.png", dpi=150)
print("\nGuardado: resultados/hallazgo_combo_escenarios.csv y resultados/hallazgo_combo.png")
