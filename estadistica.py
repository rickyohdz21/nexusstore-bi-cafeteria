"""
Fase 4 - Estadistica descriptiva (Cafeteria).

Lee las tablas LIMPIAS de nexusstore.db, crea las columnas
  ingreso  = cantidad * precio_unitario * (1 - descuento)
  utilidad = ingreso - cantidad * costo
y calcula media, mediana, rango (min / max), desviacion estandar y n,
por venta, por categoria y por canal.

Uso:  python estadistica.py
Salida: pantalla + resultados/estadistica_*.csv
"""
import os
import sqlite3

import pandas as pd

pd.set_option("display.width", 200)


def cargar_ventas():
    """Une ventas con productos (para tener costo, nombre y categoria) y
    agrega las columnas ingreso y utilidad. La usan tambien las fases 5 y 6."""
    con = sqlite3.connect("nexusstore.db")
    sql = """
        SELECT v.id_venta, v.fecha, v.id_cliente, v.id_producto, v.cantidad,
               v.precio_unitario, v.descuento, v.canal,
               p.nombre AS producto, p.categoria, p.costo
        FROM ventas v
        JOIN productos p ON v.id_producto = p.id_producto
    """
    df = pd.read_sql(sql, con, parse_dates=["fecha"])
    con.close()

    df["ingreso"] = df["cantidad"] * df["precio_unitario"] * (1 - df["descuento"])
    df["utilidad"] = df["ingreso"] - df["cantidad"] * df["costo"]
    return df


def estadistica_descriptiva(serie):
    """Regresa un dict con las medidas que pide el proyecto.
    std() de pandas es la desviacion estandar MUESTRAL (divide entre n-1)."""
    return {
        "n": int(serie.count()),
        "media": round(serie.mean(), 2),
        "mediana": round(serie.median(), 2),
        "minimo": round(serie.min(), 2),
        "maximo": round(serie.max(), 2),
        "rango": round(serie.max() - serie.min(), 2),
        "desv_std": round(serie.std(), 2),
    }


def tabla_por_grupo(df, grupo, columna):
    """Aplica estadistica_descriptiva a 'columna' para cada valor de 'grupo'.
    Agrega el total y el % que aporta cada grupo."""
    filas = []
    for valor, sub in df.groupby(grupo):
        fila = {grupo: valor}
        fila.update(estadistica_descriptiva(sub[columna]))
        fila["total"] = round(sub[columna].sum(), 2)
        filas.append(fila)
    tabla = pd.DataFrame(filas)
    tabla["%_del_total"] = (tabla["total"] / tabla["total"].sum() * 100).round(1)
    return tabla.sort_values("total", ascending=False)


if __name__ == "__main__":
    ventas = cargar_ventas()
    os.makedirs("resultados", exist_ok=True)

    print(f"Ventas limpias analizadas: {len(ventas)}")
    print(f"Ingreso total del ano:  ${ventas['ingreso'].sum():,.2f}")
    print(f"Utilidad total del ano: ${ventas['utilidad'].sum():,.2f}")
    print(f"Margen global: {ventas['utilidad'].sum() / ventas['ingreso'].sum() * 100:.1f}%")

    # ---------------------------------------------------- por venta (general)
    print("\n=== POR VENTA (cada fila es un ticket de un producto) ===")
    general = pd.DataFrame({
        "ingreso": estadistica_descriptiva(ventas["ingreso"]),
        "utilidad": estadistica_descriptiva(ventas["utilidad"]),
    }).T
    print(general.to_string())
    general.to_csv("resultados/estadistica_general.csv")

    # ---------------------------------------------- por categoria y por canal
    for grupo in ["categoria", "canal"]:
        for columna in ["ingreso", "utilidad"]:
            print(f"\n=== {columna.upper()} POR {grupo.upper()} ===")
            tabla = tabla_por_grupo(ventas, grupo, columna)
            print(tabla.to_string(index=False))
            tabla.to_csv(f"resultados/estadistica_{columna}_por_{grupo}.csv", index=False)

    # --------------------------------------------- media vs mediana (sesgo)
    media = ventas["ingreso"].mean()
    mediana = ventas["ingreso"].median()
    mayor_media = (ventas["ingreso"] > media).mean() * 100
    print("\n=== MEDIA vs MEDIANA del ingreso por venta ===")
    print(f"Media ${media:.2f}  >  mediana ${mediana:.2f}")
    print(f"Solo el {mayor_media:.1f}% de las ventas supera la media.")
    print("Interpretacion: el ticket tipico (mediana) es de ~$79; la media sube a ~$104 porque")
    print("pocas ventas grandes (varias unidades o cafe en grano) la jalan hacia arriba.")
    print("Para hablar del cliente 'normal' conviene la mediana; para proyectar totales, la media.")

    # Ventas con utilidad negativa (se vende por debajo del costo)
    perdida = ventas[ventas["utilidad"] < 0]
    print(f"\nVentas con utilidad NEGATIVA: {len(perdida)}")
    print(perdida.groupby(["producto", "descuento"]).size().to_string())
