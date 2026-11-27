"""
Fase 8 (extra) - Cotizacion en PDF generada por codigo (reportlab).

Toma los productos y precios del catalogo LIMPIO (tabla productos) y arma
una cotizacion para un pedido (por ejemplo, un desayuno de oficina).

Uso:
  python cotizacion.py --cliente "Despacho Ruiz" --pedido P07:30,P01:30,P11:30 --descuento 10
  python cotizacion.py --cliente "Despacho Ruiz" --pedido P07:30 --precio-combo 89

  --pedido        lista id:cantidad separada por comas
  --descuento     porcentaje entero (10 = 10%), opcional
  --precio-combo  precio a usar para P07 (para cotizar con el precio propuesto)

Salida: cotizaciones/cotizacion_<folio>.pdf
"""
import argparse
import os
import sqlite3
from datetime import date, datetime, timedelta

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

VIGENCIA_DIAS = 15


def leer_catalogo():
    """Regresa {id_producto: (nombre, costo, precio)} desde la tabla limpia."""
    con = sqlite3.connect("nexusstore.db")
    filas = con.execute("SELECT id_producto, nombre, costo, precio FROM productos").fetchall()
    con.close()
    return {f[0]: (f[1], f[2], f[3]) for f in filas}


def leer_pedido(texto):
    """'P07:30,P01:30' -> [('P07', 30), ('P01', 30)]"""
    pedido = []
    for parte in texto.split(","):
        id_producto, cantidad = parte.split(":")
        pedido.append((id_producto.strip().upper(), int(cantidad)))
    return pedido


def armar_renglones(pedido, catalogo, descuento, precio_combo):
    """Calcula cada renglon de la cotizacion y avisa si alguno queda bajo costo."""
    renglones = []
    for id_producto, cantidad in pedido:
        if id_producto not in catalogo:
            raise SystemExit(f"El producto {id_producto} no existe en el catalogo limpio")
        nombre, costo, precio = catalogo[id_producto]
        if id_producto == "P07" and precio_combo:
            precio = precio_combo
        importe = cantidad * precio
        # Conexion con el hallazgo: avisar si el descuento deja el precio bajo el costo
        precio_final = precio * (1 - descuento)
        if precio_final < costo:
            print(f"AVISO: {nombre} quedaria en ${precio_final:.2f} con el descuento, "
                  f"por debajo de su costo (${costo:.2f}). Se vende a perdida.")
        renglones.append((cantidad, nombre, precio, importe))
    return renglones


def generar_pdf(archivo, folio, cliente, renglones, descuento):
    estilos = getSampleStyleSheet()
    doc = SimpleDocTemplate(archivo, pagesize=letter,
                            leftMargin=2 * cm, rightMargin=2 * cm, topMargin=2 * cm)
    hoy = date.today()
    contenido = [
        Paragraph("Cafetería — Cotización", estilos["Title"]),
        Paragraph(f"<b>Folio:</b> {folio} &nbsp;&nbsp; <b>Fecha:</b> {hoy:%d/%m/%Y} &nbsp;&nbsp; "
                  f"<b>Vigencia:</b> hasta {hoy + timedelta(days=VIGENCIA_DIAS):%d/%m/%Y}",
                  estilos["Normal"]),
        Paragraph(f"<b>Cliente:</b> {cliente}", estilos["Normal"]),
        Spacer(1, 0.6 * cm),
    ]

    # Tabla de renglones: encabezado + productos + totales
    tabla = [["Cant.", "Producto", "Precio unit.", "Importe"]]
    for cantidad, nombre, precio, importe in renglones:
        tabla.append([cantidad, nombre, f"${precio:,.2f}", f"${importe:,.2f}"])

    subtotal = sum(r[3] for r in renglones)
    monto_descuento = subtotal * descuento
    total = subtotal - monto_descuento
    tabla.append(["", "", "Subtotal", f"${subtotal:,.2f}"])
    if descuento > 0:
        tabla.append(["", "", f"Descuento {descuento * 100:.0f}%", f"-${monto_descuento:,.2f}"])
    tabla.append(["", "", "TOTAL", f"${total:,.2f}"])

    t = Table(tabla, colWidths=[2 * cm, 8 * cm, 3.5 * cm, 3.5 * cm])
    n_productos = len(renglones)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1f4e79")),   # encabezado
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN", (0, 0), (0, -1), "CENTER"),                           # columna cantidad
        ("ALIGN", (2, 0), (-1, -1), "RIGHT"),                           # columnas de dinero
        ("LINEBELOW", (0, 0), (-1, n_productos), 0.5, colors.HexColor("#cccccc")),
        ("FONTNAME", (2, -1), (-1, -1), "Helvetica-Bold"),              # renglon TOTAL
        ("LINEABOVE", (2, -1), (-1, -1), 1, colors.black),
    ]))
    contenido.append(t)
    contenido.append(Spacer(1, 0.8 * cm))
    contenido.append(Paragraph(
        "Precios en pesos mexicanos con IVA incluido. Pedido sujeto a disponibilidad; "
        "se confirma con 48 horas de anticipación.", estilos["Italic"]))

    doc.build(contenido)
    return total


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description="Genera una cotizacion en PDF")
    ap.add_argument("--cliente", required=True)
    ap.add_argument("--pedido", required=True, help="id:cantidad separados por coma, ej. P07:30,P01:30")
    ap.add_argument("--descuento", type=float, default=0, help="porcentaje, ej. 10")
    ap.add_argument("--precio-combo", type=float, default=None, help="precio a usar para P07")
    args = ap.parse_args()

    catalogo = leer_catalogo()
    descuento = args.descuento / 100                  # 10 -> 0.10 (misma regla que la limpieza)
    renglones = armar_renglones(leer_pedido(args.pedido), catalogo, descuento, args.precio_combo)

    # Folio = fecha y hora: no se repite y dice cuando se genero
    folio = f"COT-{datetime.now():%Y%m%d-%H%M%S}"
    os.makedirs("cotizaciones", exist_ok=True)
    archivo = f"cotizaciones/cotizacion_{folio}.pdf"
    total = generar_pdf(archivo, folio, args.cliente, renglones, descuento)
    print(f"Cotizacion {folio} para {args.cliente}: total ${total:,.2f}")
    print(f"Guardada en {archivo}")
