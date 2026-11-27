"""
Fase 3 - Limpieza de MIS datos (Cafeteria).

Lee las tablas *_raw de nexusstore.db (NO las modifica), aplica las
decisiones documentadas en DECISIONES.md y guarda el resultado en:
  - las tablas limpias productos, clientes, ventas (schema_limpio.sql)
  - datos_limpios/*.csv  (copia en CSV para las fases siguientes)
  - evidencias/ventas_excluidas.csv  (cada venta que sale, con su motivo)

Regla: antes de cada decision se imprime cuantas filas afecta.
Nada se borra en silencio.

Uso:  python limpieza.py
"""
import os
import re
import sqlite3
from datetime import datetime

import pandas as pd

ARCHIVO_BD = "nexusstore.db"

# Periodo del negocio (lo dice LEEME_INDIVIDUAL.txt)
FECHA_INICIO = "2025-11-01"
FECHA_FIN = "2026-10-31"

# Cantidad maxima creible por venta. Las ventas normales son de 1 a 5
# unidades y el siguiente valor que aparece ya es 180: el hueco es enorme.
LIMITE_CANTIDAD = 20

# Diccionario de ciudades: como viene escrita (en minusculas) -> nombre correcto
CIUDADES = {
    "celaya": "Celaya",
    "celaya gto": "Celaya",
    "celaya, gto.": "Celaya",
    "salamanca": "Salamanca",
    "querétaro": "Querétaro",
    "irapuato": "Irapuato",
    "león": "León",
    "apaseo el grande": "Apaseo el Grande",
}

# Meses abreviados en espanol -> numero (para fechas como "8 nov 2025")
MESES = {"ene": "01", "feb": "02", "mar": "03", "abr": "04", "may": "05", "jun": "06",
         "jul": "07", "ago": "08", "sep": "09", "oct": "10", "nov": "11", "dic": "12"}


# ======================================================== funciones de apoyo
def aviso(texto, n):
    """Imprime cuantas filas afecta una decision (antes de aplicarla)."""
    print(f"  - {texto}: {n} filas")


def convertir_numero(texto):
    """'$185.00' -> 185.0   |   '72,00' -> 72.0   |   '35.00' -> 35.0"""
    texto = texto.strip().replace("$", "").replace(",", ".")
    return float(texto)


def convertir_fecha(texto):
    """Convierte los formatos que encontramos a un objeto fecha.
    El formato local es DIA/MES/ANO, por eso el dia va primero.
      '2025-11-01' | '01/11/2025' | '10-11-25' | '8 nov 2025'
    Si no reconoce el formato regresa None (y se cuenta como error)."""
    texto = texto.strip().lower()
    # Mes en texto: "8 nov 2025" -> "8 11 2025"
    partes = texto.split()
    if len(partes) == 3 and partes[1] in MESES:
        texto = f"{partes[0]} {MESES[partes[1]]} {partes[2]}"
    for formato in ["%Y-%m-%d", "%d/%m/%Y", "%d-%m-%y", "%d %m %Y"]:
        try:
            return datetime.strptime(texto, formato)
        except ValueError:
            pass          # no es este formato, probamos el siguiente
    return None


def convertir_descuento(texto):
    """Lleva el descuento a fraccion 0-1.
    ''  -> 0.0  |  '15%' -> 0.15  |  '15' -> 0.15  |  '0.15' -> 0.15"""
    texto = texto.strip().replace("%", "")
    if texto == "":
        return 0.0
    valor = float(texto)
    if valor > 1:         # 15 significa 15%, no 1500%
        valor = valor / 100
    return valor


def email_valido(texto):
    """Regla simple: algo@algo.com / .com.mx / .mx, sin espacios y un solo @."""
    return re.match(r"^[^@\s]+@[^@\s]+\.(com|com\.mx|mx)$", texto) is not None


# =============================================================== PRODUCTOS
def limpiar_productos(prod):
    """Regresa (productos_limpios, mapa_ids) donde mapa_ids dice a que id
    se reasignan los productos duplicados, p. ej. {'P13': 'P04'}."""
    print(f"\nPRODUCTOS: {len(prod)} filas al inicio")
    prod = prod.copy()

    # P1 y P2: categoria con espacios y mayusculas distintas
    nueva_cat = prod["categoria"].str.strip().str.capitalize()
    aviso("categoria corregida (espacios / mayusculas)", (nueva_cat != prod["categoria"]).sum())
    prod["categoria"] = nueva_cat

    # P3 y P4: costo y precio con "$" o coma decimal
    for col in ["costo", "precio"]:
        mal_formato = prod[col].str.contains(r"[$,]")
        aviso(f"{col} con '$' o coma decimal", mal_formato.sum())
        prod[col] = prod[col].map(convertir_numero)

    prod["nombre"] = prod["nombre"].str.strip()

    # P5: producto duplicado (mismo nombre sin importar mayusculas)
    # Nos quedamos con el PRIMERO (id mas bajo) y anotamos el remapeo.
    nombre_clave = prod["nombre"].str.lower()
    duplicado = nombre_clave.duplicated(keep="first")
    aviso("producto duplicado con otro id (se fusiona)", duplicado.sum())
    mapa_ids = {}
    for i in prod[duplicado].index:
        id_original = prod.loc[nombre_clave == nombre_clave[i], "id_producto"].iloc[0]
        mapa_ids[prod.loc[i, "id_producto"]] = id_original
    print(f"    remapeo de productos: {mapa_ids}")
    prod = prod[~duplicado]

    print(f"PRODUCTOS: {len(prod)} filas al final")
    return prod, mapa_ids


# ================================================================ CLIENTES
def limpiar_clientes(cli):
    """Regresa (clientes_limpios, mapa_ids) p. ej. {'C071': 'C064', ...}."""
    print(f"\nCLIENTES: {len(cli)} filas al inicio")
    cli = cli.copy()

    # C1: nombre -> sin espacios extra y con Mayuscula Inicial
    nuevo_nombre = cli["nombre"].map(lambda s: " ".join(s.split()).title())
    aviso("nombre corregido (espacios / mayusculas)", (nuevo_nombre != cli["nombre"]).sum())
    cli["nombre"] = nuevo_nombre

    # C2: ciudad con el diccionario CIUDADES
    clave = cli["ciudad"].str.strip().str.lower()
    nueva_ciudad = clave.map(CIUDADES)
    sin_mapa = nueva_ciudad.isna()
    if sin_mapa.any():
        print("    OJO: ciudades que no estan en el diccionario:", cli.loc[sin_mapa, "ciudad"].tolist())
    aviso("ciudad corregida", (nueva_ciudad != cli["ciudad"]).sum())
    cli["ciudad"] = nueva_ciudad

    # C6: clientes duplicados = mismo email (se revisa ANTES de borrar emails invalidos)
    cli["email"] = cli["email"].str.strip().str.lower()
    tiene_email = cli["email"] != ""
    duplicado = cli["email"].duplicated(keep="first") & tiene_email
    aviso("cliente duplicado (mismo email, se fusiona)", duplicado.sum())
    mapa_ids = {}
    for i in cli[duplicado].index:
        id_original = cli.loc[cli["email"] == cli.loc[i, "email"], "id_cliente"].iloc[0]
        mapa_ids[cli.loc[i, "id_cliente"]] = id_original
    print(f"    remapeo de clientes: {mapa_ids}")
    cli = cli[~duplicado].copy()

    # C3 y C4: email vacio o invalido -> None (NULL en la base)
    vacio = cli["email"] == ""
    invalido = ~vacio & ~cli["email"].map(email_valido)
    aviso("email vacio -> NULL", vacio.sum())
    aviso("email invalido -> NULL", invalido.sum())
    if invalido.any():
        print("    invalidos:", cli.loc[invalido, "email"].tolist())
    cli.loc[vacio | invalido, "email"] = None

    # C5: fecha_alta con varios formatos
    no_iso = ~cli["fecha_alta"].str.match(r"^\d{4}-\d{2}-\d{2}$")
    aviso("fecha_alta en formato distinto a aaaa-mm-dd (se convierte)", no_iso.sum())
    cli["fecha_alta"] = cli["fecha_alta"].map(convertir_fecha)
    aviso("fecha_alta que no se pudo convertir", cli["fecha_alta"].isna().sum())

    print(f"CLIENTES: {len(cli)} filas al final")
    return cli, mapa_ids


# ================================================================== VENTAS
def limpiar_ventas(v, productos_limpios, mapa_productos, mapa_clientes):
    """Regresa (ventas_limpias, ventas_excluidas). Las excluidas llevan la
    columna 'motivo' para que se pueda auditar por que salio cada fila."""
    print(f"\nVENTAS: {len(v)} filas al inicio")
    v = v.copy()
    excluidas = []        # aqui juntamos cada grupo de filas que sale

    def excluir(mascara, motivo):
        """Saca de v las filas marcadas y las guarda con su motivo."""
        nonlocal v
        aviso(f"ELIMINAR - {motivo}", mascara.sum())
        fuera = v[mascara].copy()
        fuera["motivo"] = motivo
        excluidas.append(fuera)
        v = v[~mascara]

    # V1: filas duplicadas exactas
    excluir(v.duplicated(keep="first"), "fila duplicada exacta")

    # V5: canal -> tienda / whatsapp / web
    nuevo_canal = v["canal"].str.strip().str.lower().str.replace(" ", "")
    aviso("canal corregido", (nuevo_canal != v["canal"]).sum())
    v["canal"] = nuevo_canal

    # V6: precio_unitario con "$" o coma decimal
    aviso("precio_unitario con '$' o coma decimal", v["precio_unitario"].str.contains(r"[$,]").sum())
    v["precio_unitario"] = v["precio_unitario"].map(convertir_numero)

    # V8, V9, V10: descuento a fraccion
    aviso("descuento vacio -> 0", (v["descuento"].str.strip() == "").sum())
    aviso("descuento con '%' (15% -> 0.15)", v["descuento"].str.contains("%").sum())
    aviso("descuento entero (15 -> 0.15)", v["descuento"].isin(["10", "15"]).sum())
    v["descuento"] = v["descuento"].map(convertir_descuento)

    # V2: fechas en varios formatos
    no_iso = ~v["fecha"].str.match(r"^\d{4}-\d{2}-\d{2}$")
    aviso("fecha en formato distinto a aaaa-mm-dd (se convierte dia/mes/ano)", no_iso.sum())
    v["fecha"] = v["fecha"].map(convertir_fecha)
    excluir(v["fecha"].isna(), "fecha que no se pudo leer")

    # V3: ano 2027 -> 2026 (las ventas vecinas por id son de 2026, mismo dia y mes)
    ano_2027 = v["fecha"].map(lambda f: f.year == 2027)
    aviso("fecha con ano 2027 -> 2026", ano_2027.sum())
    v.loc[ano_2027, "fecha"] = v.loc[ano_2027, "fecha"].map(lambda f: f.replace(year=2026))

    # V4: fecha de relleno 1900-01-01 (y cualquier otra fuera del periodo)
    fuera_periodo = (v["fecha"] < FECHA_INICIO) | (v["fecha"] > FECHA_FIN)
    excluir(fuera_periodo, "fecha fuera del periodo (1900-01-01)")

    # V11, V12, V13: cantidad
    v["cantidad"] = v["cantidad"].astype(int)
    excluir(v["cantidad"] == 0, "cantidad 0")
    excluir(v["cantidad"] < 0, "cantidad negativa")
    excluir(v["cantidad"] > LIMITE_CANTIDAD, f"cantidad atipica (> {LIMITE_CANTIDAD})")

    # V14: id_producto en minusculas
    nuevo_id = v["id_producto"].str.strip().str.upper()
    aviso("id_producto en minusculas -> mayusculas", (nuevo_id != v["id_producto"]).sum())
    v["id_producto"] = nuevo_id

    # V16: ventas del producto duplicado -> id que se conserva
    aviso(f"venta de producto duplicado reasignada {mapa_productos}",
          v["id_producto"].isin(mapa_productos.keys()).sum())
    v["id_producto"] = v["id_producto"].replace(mapa_productos)

    # V15: id_producto que no existe en el catalogo
    excluir(~v["id_producto"].isin(productos_limpios["id_producto"]), "id_producto no existe")

    # V7: precio_unitario 10 veces el precio de catalogo -> precio de catalogo
    precio_catalogo = v["id_producto"].map(dict(zip(productos_limpios["id_producto"],
                                                    productos_limpios["precio"])))
    por_diez = (v["precio_unitario"] / precio_catalogo).round(2) == 10
    aviso("precio_unitario x10 del catalogo -> precio de catalogo", por_diez.sum())
    v.loc[por_diez, "precio_unitario"] = precio_catalogo[por_diez]
    distinto = (v["precio_unitario"] != precio_catalogo).sum()
    print(f"    ventas con precio distinto al catalogo despues de corregir: {distinto}")

    # V17: ventas de clientes duplicados -> id que se conserva
    aviso(f"venta de cliente duplicado reasignada {mapa_clientes}",
          v["id_cliente"].isin(mapa_clientes.keys()).sum())
    v["id_cliente"] = v["id_cliente"].replace(mapa_clientes)

    # V18: id_cliente vacio -> None (NULL): venta de mostrador, se conserva
    vacio = v["id_cliente"].str.strip() == ""
    aviso("id_cliente vacio -> NULL (se conserva la venta)", vacio.sum())
    v.loc[vacio, "id_cliente"] = None

    print(f"VENTAS: {len(v)} filas al final")
    return v, pd.concat(excluidas)


# ============================================================ guardar en BD
def guardar_en_bd(con, prod, cli, ventas):
    """Vacia las tablas limpias y las llena. Primero los 'padres'
    (productos, clientes) y al final ventas, por las llaves foraneas."""
    cur = con.cursor()
    cur.execute("PRAGMA foreign_keys = ON")     # SQLite NO revisa FK si no se activa
    cur.execute("DELETE FROM ventas")           # primero el hijo
    cur.execute("DELETE FROM clientes")
    cur.execute("DELETE FROM productos")

    cur.executemany(
        "INSERT INTO productos (id_producto, nombre, categoria, costo, precio) VALUES (?, ?, ?, ?, ?)",
        prod[["id_producto", "nombre", "categoria", "costo", "precio"]].values.tolist())

    filas_cli = []
    for _, c in cli.iterrows():
        filas_cli.append((c["id_cliente"], c["nombre"], c["ciudad"], c["email"],
                          c["fecha_alta"].strftime("%Y-%m-%d")))
    cur.executemany(
        "INSERT INTO clientes (id_cliente, nombre, ciudad, email, fecha_alta) VALUES (?, ?, ?, ?, ?)",
        filas_cli)

    filas_v = []
    for _, r in ventas.iterrows():
        filas_v.append((r["id_venta"], r["fecha"].strftime("%Y-%m-%d"), r["id_cliente"],
                        r["id_producto"], int(r["cantidad"]), float(r["precio_unitario"]),
                        float(r["descuento"]), r["canal"]))
    cur.executemany(
        "INSERT INTO ventas (id_venta, fecha, id_cliente, id_producto, cantidad, "
        "precio_unitario, descuento, canal) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", filas_v)
    con.commit()


# ========================================================= validar con SQL
def validar_sql(con):
    """Consultas de control sobre las tablas limpias. Todas las de
    'debe ser 0' tienen que dar 0 para que la limpieza sea valida."""
    consultas = {
        "filas en productos": "SELECT COUNT(*) FROM productos",
        "filas en clientes": "SELECT COUNT(*) FROM clientes",
        "filas en ventas": "SELECT COUNT(*) FROM ventas",
        "ventas sin cliente (NULL, permitido)": "SELECT COUNT(*) FROM ventas WHERE id_cliente IS NULL",
        # --- todas las siguientes deben dar 0
        "huerfanas de producto (debe ser 0)":
            "SELECT COUNT(*) FROM ventas v LEFT JOIN productos p ON v.id_producto = p.id_producto "
            "WHERE p.id_producto IS NULL",
        "huerfanas de cliente (debe ser 0)":
            "SELECT COUNT(*) FROM ventas v LEFT JOIN clientes c ON v.id_cliente = c.id_cliente "
            "WHERE v.id_cliente IS NOT NULL AND c.id_cliente IS NULL",
        "cantidad <= 0 o > limite (debe ser 0)":
            f"SELECT COUNT(*) FROM ventas WHERE cantidad <= 0 OR cantidad > {LIMITE_CANTIDAD}",
        "precio_unitario <= 0 (debe ser 0)": "SELECT COUNT(*) FROM ventas WHERE precio_unitario <= 0",
        "precio distinto al catalogo (debe ser 0)":
            "SELECT COUNT(*) FROM ventas v JOIN productos p ON v.id_producto = p.id_producto "
            "WHERE v.precio_unitario <> p.precio",
        "descuento fuera de 0-1 (debe ser 0)":
            "SELECT COUNT(*) FROM ventas WHERE descuento < 0 OR descuento >= 1",
        "fecha fuera del periodo (debe ser 0)":
            f"SELECT COUNT(*) FROM ventas WHERE fecha < '{FECHA_INICIO}' OR fecha > '{FECHA_FIN}'",
        "canal distinto de tienda/whatsapp/web (debe ser 0)":
            "SELECT COUNT(*) FROM ventas WHERE canal NOT IN ('tienda', 'whatsapp', 'web')",
        "costo o precio de producto <= 0 (debe ser 0)":
            "SELECT COUNT(*) FROM productos WHERE costo <= 0 OR precio <= 0",
        "violaciones de llave foranea (debe ser 0)": "SELECT COUNT(*) FROM pragma_foreign_key_check",
    }
    print("\nVALIDACION SQL de las tablas limpias:")
    todo_bien = True
    for descripcion, sql in consultas.items():
        resultado = con.execute(sql).fetchone()[0]
        marca = ""
        if "debe ser 0" in descripcion:
            marca = "OK" if resultado == 0 else "<<< ERROR"
            if resultado != 0:
                todo_bien = False
        print(f"  {descripcion:55s} {resultado:6d}  {marca}")
    print("Validacion:", "TODO CORRECTO" if todo_bien else "HAY ERRORES")


# ==================================================================== main
if __name__ == "__main__":
    con = sqlite3.connect(ARCHIVO_BD)
    prod_raw = pd.read_sql("SELECT * FROM productos_raw", con)
    cli_raw = pd.read_sql("SELECT * FROM clientes_raw", con)
    ventas_raw = pd.read_sql("SELECT * FROM ventas_raw", con)

    productos, mapa_prod = limpiar_productos(prod_raw)
    clientes, mapa_cli = limpiar_clientes(cli_raw)
    ventas, excluidas = limpiar_ventas(ventas_raw, productos, mapa_prod, mapa_cli)

    guardar_en_bd(con, productos, clientes, ventas)
    validar_sql(con)
    con.close()

    # Copias en CSV para las fases siguientes y para auditoria
    os.makedirs("datos_limpios", exist_ok=True)
    os.makedirs("evidencias", exist_ok=True)
    productos.to_csv("datos_limpios/productos.csv", index=False)
    clientes.to_csv("datos_limpios/clientes.csv", index=False, date_format="%Y-%m-%d")
    ventas.to_csv("datos_limpios/ventas.csv", index=False, date_format="%Y-%m-%d")
    excluidas.to_csv("evidencias/ventas_excluidas.csv", index=False)

    print("\nRESUMEN filas antes -> despues")
    print(f"  productos  {len(prod_raw):5d} -> {len(productos):5d}")
    print(f"  clientes   {len(cli_raw):5d} -> {len(clientes):5d}")
    print(f"  ventas     {len(ventas_raw):5d} -> {len(ventas):5d}   "
          f"(excluidas: {len(excluidas)}, ver evidencias/ventas_excluidas.csv)")
    print("\nMotivos de exclusion:")
    print(excluidas["motivo"].value_counts().to_string())
