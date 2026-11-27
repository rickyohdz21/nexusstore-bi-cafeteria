"""
Fase 8 (extra) - API en Flask que devuelve los datos LIMPIOS.

Endpoints:
  GET /                      lista de endpoints
  GET /ventas                ventas limpias (con ingreso y utilidad)
        filtros opcionales:  ?canal=web  ?mes=2025-12  ?producto=P07  ?limite=10
  GET /resumen               KPIs del ano + resumen por canal + hallazgo del combo
  GET /productos             catalogo limpio con margen %

Uso:   python api.py      y abrir  http://localhost:5000/resumen
"""
import sqlite3

from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False        # para que los acentos salgan bien (Café, no Café)
app.json.sort_keys = False           # respeta el orden en que armamos cada respuesta
ARCHIVO_BD = "nexusstore.db"

# Ingreso y utilidad se calculan en SQL con la misma formula de la fase 4
SQL_VENTAS = """
    SELECT v.id_venta, v.fecha, v.id_cliente, v.id_producto, p.nombre AS producto,
           p.categoria, v.canal, v.cantidad, v.precio_unitario, v.descuento,
           ROUND(v.cantidad * v.precio_unitario * (1 - v.descuento), 2) AS ingreso,
           ROUND(v.cantidad * v.precio_unitario * (1 - v.descuento)
                 - v.cantidad * p.costo, 2) AS utilidad
    FROM ventas v
    JOIN productos p ON v.id_producto = p.id_producto
"""


def consultar(sql, parametros=()):
    """Ejecuta un SELECT y regresa una lista de diccionarios (listo para JSON)."""
    con = sqlite3.connect(ARCHIVO_BD)
    con.row_factory = sqlite3.Row            # cada fila se puede leer como dict
    filas = con.execute(sql, parametros).fetchall()
    con.close()
    return [dict(fila) for fila in filas]


@app.route("/")
def inicio():
    return jsonify({
        "proyecto": "NexusStore BI - Cafeteria",
        "endpoints": {
            "/ventas": "ventas limpias; filtros: canal, mes (aaaa-mm), producto (P07), limite",
            "/resumen": "KPIs del ano, resumen por canal y hallazgo del combo",
            "/productos": "catalogo limpio con margen %",
        },
    })


@app.route("/ventas")
def ventas():
    # Armamos el WHERE solo con los filtros que vengan en la URL.
    # Los valores van como parametros (?) y no pegados al texto: evita inyeccion SQL.
    condiciones = []
    parametros = []
    if request.args.get("canal"):
        condiciones.append("v.canal = ?")
        parametros.append(request.args["canal"].lower())
    if request.args.get("mes"):
        condiciones.append("substr(v.fecha, 1, 7) = ?")      # '2025-12-16' -> '2025-12'
        parametros.append(request.args["mes"])
    if request.args.get("producto"):
        condiciones.append("v.id_producto = ?")
        parametros.append(request.args["producto"].upper())

    sql = SQL_VENTAS
    if condiciones:
        sql += " WHERE " + " AND ".join(condiciones)
    sql += " ORDER BY v.fecha, v.id_venta"
    if request.args.get("limite"):
        sql += " LIMIT ?"
        parametros.append(int(request.args["limite"]))

    filas = consultar(sql, parametros)
    return jsonify({"total": len(filas), "ventas": filas})


@app.route("/resumen")
def resumen():
    kpis = consultar(f"""
        SELECT COUNT(*) AS num_ventas,
               ROUND(SUM(ingreso), 2) AS ingreso_total,
               ROUND(SUM(utilidad), 2) AS utilidad_total,
               ROUND(SUM(utilidad) * 100.0 / SUM(ingreso), 1) AS margen_pct
        FROM ({SQL_VENTAS})
    """)[0]

    por_canal = consultar(f"""
        SELECT canal, COUNT(*) AS ventas,
               ROUND(SUM(ingreso), 2) AS ingreso,
               ROUND(SUM(utilidad), 2) AS utilidad,
               ROUND(SUM(utilidad) * 100.0 / SUM(ingreso), 1) AS margen_pct
        FROM ({SQL_VENTAS})
        GROUP BY canal ORDER BY ingreso DESC
    """)

    combo = consultar(f"""
        SELECT SUM(cantidad) AS unidades,
               ROUND(SUM(ingreso) * 100.0 / {kpis['ingreso_total']}, 1) AS pct_ingreso,
               ROUND(SUM(utilidad) * 100.0 / {kpis['utilidad_total']}, 1) AS pct_utilidad,
               SUM(CASE WHEN utilidad < 0 THEN 1 ELSE 0 END) AS ventas_a_perdida
        FROM ({SQL_VENTAS})
        WHERE id_producto = 'P07'
    """)[0]

    return jsonify({
        "periodo": "2025-11 a 2026-10",
        "kpis": kpis,
        "por_canal": por_canal,
        "hallazgo": {
            "frase": "El Combo desayuno es lo que mas vende y lo que menos gana",
            "combo_desayuno": combo,
            "recomendacion": "Subir a $89 y quitarle descuentos: +$5,634 de utilidad al ano (+7%)",
        },
    })


@app.route("/productos")
def productos():
    filas = consultar("""
        SELECT id_producto, nombre, categoria, costo, precio,
               ROUND((precio - costo) * 100.0 / precio, 1) AS margen_pct
        FROM productos ORDER BY margen_pct
    """)
    return jsonify({"total": len(filas), "productos": filas})


if __name__ == "__main__":
    app.run(port=5000, debug=False)
