"""
Fase 5 - Serie de tiempo mensual (nov 2025 - oct 2026).

Ingreso y utilidad por mes, media movil de 3 meses y mes pico.
Uso:  python serie_tiempo.py
Salida: resultados/serie_mensual.csv  y  resultados/serie_mensual.png
"""
import os

import matplotlib
matplotlib.use("Agg")            # dibuja a archivo, sin abrir ventana
import matplotlib.pyplot as plt

from estadistica import cargar_ventas   # misma union ventas+productos de la fase 4

MESES_ES = ["ene", "feb", "mar", "abr", "may", "jun",
            "jul", "ago", "sep", "oct", "nov", "dic"]


def serie_mensual(ventas):
    """Suma ingreso y utilidad por mes y agrega la media movil de 3 meses.
    resample('MS') agrupa por mes y pone como fecha el primer dia (Month Start)."""
    serie = ventas.set_index("fecha").resample("MS")[["ingreso", "utilidad"]].sum()
    serie["num_ventas"] = ventas.set_index("fecha").resample("MS")["id_venta"].count()
    # rolling(3).mean(): promedio del mes actual y los 2 anteriores.
    # Los 2 primeros meses quedan vacios porque no tienen 2 meses antes.
    serie["ingreso_mm3"] = serie["ingreso"].rolling(3).mean()
    serie["utilidad_mm3"] = serie["utilidad"].rolling(3).mean()
    serie["margen_%"] = serie["utilidad"] / serie["ingreso"] * 100
    return serie.round(2)


def graficar(serie, archivo):
    """Linea de ingreso y utilidad (gris) + media movil + mes pico resaltado."""
    etiquetas = [f"{MESES_ES[f.month - 1]}\n{str(f.year)[2:]}" for f in serie.index]
    x = range(len(serie))
    pico = serie["ingreso"].idxmax()            # fecha del mes con mas ingreso
    i_pico = list(serie.index).index(pico)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(x, serie["ingreso"], color="#9a9a9a", marker="o", label="Ingreso mensual")
    ax.plot(x, serie["ingreso_mm3"], color="#1f4e79", linewidth=2.5,
            label="Ingreso, media movil 3 meses")
    ax.plot(x, serie["utilidad"], color="#c8c8c8", marker="o", linestyle="--",
            label="Utilidad mensual")
    # Resaltar el mes pico (el unico punto en color fuerte)
    ax.plot(i_pico, serie.loc[pico, "ingreso"], "o", color="#d1495b", markersize=11)
    ax.annotate(f"Mes pico: {MESES_ES[pico.month - 1]} {pico.year}\n${serie.loc[pico, 'ingreso']:,.0f}",
                xy=(i_pico, serie.loc[pico, "ingreso"]),
                xytext=(i_pico + 0.6, serie.loc[pico, "ingreso"] * 1.08),
                color="#d1495b", fontweight="bold",
                arrowprops=dict(arrowstyle="->", color="#d1495b"))

    ax.set_xticks(list(x))
    ax.set_xticklabels(etiquetas)
    ax.set_ylabel("Pesos (MXN)")
    ax.set_ylim(0, serie["ingreso"].max() * 1.2)
    ax.yaxis.set_major_formatter(matplotlib.ticker.StrMethodFormatter("${x:,.0f}"))
    ax.set_title("Ingreso y utilidad mensual de la cafeteria (nov 2025 - oct 2026)", loc="left")
    for lado in ["top", "right"]:                # quitar bordes que no aportan (Tufte)
        ax.spines[lado].set_visible(False)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    fig.savefig(archivo, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    ventas = cargar_ventas()
    serie = serie_mensual(ventas)
    os.makedirs("resultados", exist_ok=True)

    print("Serie mensual:")
    print(serie.to_string())

    pico = serie["ingreso"].idxmax()
    valle = serie["ingreso"].idxmin()
    promedio = serie["ingreso"].mean()
    print(f"\nMes pico de ingreso:  {pico:%Y-%m}  ${serie.loc[pico, 'ingreso']:,.2f} "
          f"({(serie.loc[pico, 'ingreso'] / promedio - 1) * 100:+.1f}% vs promedio mensual)")
    print(f"Mes pico de utilidad: {serie['utilidad'].idxmax():%Y-%m}  "
          f"${serie['utilidad'].max():,.2f}")
    print(f"Mes mas bajo:         {valle:%Y-%m}  ${serie.loc[valle, 'ingreso']:,.2f}")
    print(f"Promedio mensual de ingreso: ${promedio:,.2f}")

    serie.to_csv("resultados/serie_mensual.csv", date_format="%Y-%m")
    graficar(serie, "resultados/serie_mensual.png")
    print("\nGuardado: resultados/serie_mensual.csv y resultados/serie_mensual.png")
