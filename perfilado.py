"""
Fase 2 - Perfilado detallado de MIS datos sucios (Cafeteria).

Este script NO limpia nada: solo CUENTA cada problema y muestra ejemplos.
Los numeros que imprime son los que aparecen en DECISIONES.md.
Lee desde las tablas *_raw de nexusstore.db (no las modifica).

Uso:  python perfilado.py
"""
import re
import sqlite3
import pandas as pd

# ------------------------------------------------------------------ cargar
con = sqlite3.connect("nexusstore.db")
productos = pd.read_sql("SELECT * FROM productos_raw", con)
clientes = pd.read_sql("SELECT * FROM clientes_raw", con)
ventas = pd.read_sql("SELECT * FROM ventas_raw", con)
con.close()


def titulo(texto):
    """Imprime un encabezado para separar cada revision."""
    print("\n" + "=" * 70)
    print(texto)
    print("=" * 70)


def patron(valor):
    """Convierte un texto en su 'forma': digitos -> 9, letras -> a.
    Ejemplo: '15/03/2026' -> '99/99/9999',  '8 nov 2025' -> '9 a 9999'.
    Sirve para descubrir cuantos FORMATOS distintos hay en una columna."""
    valor = re.sub(r"[a-zA-Z]+", "a", valor)
    return re.sub(r"[0-9]", "9", valor)


# ================================================================ PRODUCTOS
titulo(f"PRODUCTOS ({len(productos)} filas)")
print(productos.to_string(index=False))

print("\nCategorias tal cual vienen (repr muestra los espacios):")
print(productos["categoria"].map(repr).value_counts().to_string())

print("\nCosto/precio que NO tienen formato 99.99:")
for col in ["costo", "precio"]:
    raros = productos[~productos[col].str.match(r"^\d+\.\d{2}$")]
    print(f"  {col}: {raros[['id_producto', col]].values.tolist()}")

# Producto duplicado: mismo nombre si quitamos espacios y mayusculas
nombre_normal = productos["nombre"].str.strip().str.lower()
dup_prod = productos[nombre_normal.duplicated(keep=False)]
print("\nProductos con el mismo nombre (otro id):")
print(dup_prod.to_string(index=False))

# Margen del catalogo (solo para tener el dato desde ahora)
costo = productos["costo"].str.replace("$", "").str.replace(",", ".").astype(float)
precio = productos["precio"].str.replace("$", "").str.replace(",", ".").astype(float)
margen = ((precio - costo) / precio * 100).round(1)
print("\nMargen % de catalogo por producto:")
print(pd.DataFrame({"id": productos["id_producto"], "nombre": productos["nombre"],
                    "margen_%": margen}).to_string(index=False))

# ================================================================= CLIENTES
titulo(f"CLIENTES ({len(clientes)} filas)")

print("Ciudades tal cual vienen:")
print(clientes["ciudad"].value_counts().to_string())

# Nombres con espacios de mas o todo en MAYUSCULAS / minusculas
nom = clientes["nombre"]
nombre_raro = (nom != nom.str.strip()) | nom.str.contains("  ") | \
              (nom == nom.str.upper()) | (nom == nom.str.lower())
print(f"\nNombres con espacios extra o mayusculas mal: {nombre_raro.sum()}")
print(clientes.loc[nombre_raro, ["id_cliente", "nombre"]].to_string(index=False))

# Email: vacio, invalido (regla simple: algo@algo.com / .com.mx / .mx) y duplicado
email = clientes["email"]
email_vacio = email == ""
email_valido = email.str.match(r"^[^@\s]+@[^@\s]+\.(com|com\.mx|mx)$")
email_invalido = ~email_vacio & ~email_valido
email_dup = email.duplicated(keep=False) & ~email_vacio
print(f"\nEmails vacios: {email_vacio.sum()} -> {clientes.loc[email_vacio, 'id_cliente'].tolist()}")
print(f"Emails invalidos: {email_invalido.sum()}")
print(clientes.loc[email_invalido, ["id_cliente", "email"]].to_string(index=False))
print(f"\nEmails repetidos (misma persona con dos ids): {email_dup.sum()} filas")
print(clientes.loc[email_dup, ["id_cliente", "nombre", "email", "fecha_alta"]]
      .sort_values("email").to_string(index=False))

print("\nFormatos de fecha_alta:")
print(clientes["fecha_alta"].map(patron).value_counts().to_string())
print(clientes.loc[~clientes["fecha_alta"].str.match(r"^\d{4}-"),
                   ["id_cliente", "fecha_alta"]].to_string(index=False))

# =================================================================== VENTAS
titulo(f"VENTAS ({len(ventas)} filas)")

# --- duplicados
dup_exactas = ventas.duplicated().sum()
ids_repetidos = ventas["id_venta"].duplicated().sum()
print(f"Filas duplicadas exactas (copia sobrante): {dup_exactas}")
print(f"id_venta repetidos: {ids_repetidos}")
# ¿algun id repetido tiene datos DISTINTOS? (seria un conflicto, no una copia)
con_id_rep = ventas[ventas["id_venta"].duplicated(keep=False)]
conflictos = con_id_rep[~con_id_rep.duplicated(keep=False)]
print(f"id repetidos con contenido distinto: {len(conflictos)}")

# A partir de aqui contamos SOBRE LAS FILAS SIN DUPLICADOS,
# porque es lo que quedara despues del primer paso de limpieza.
v = ventas.drop_duplicates().copy()
print(f"\n>>> Filas despues de quitar duplicados: {len(v)} (los conteos siguientes son sobre estas)")

# --- fechas
print("\nFormatos de fecha:")
print(v["fecha"].map(patron).value_counts().to_string())
dmy = v[v["fecha"].str.match(r"^\d{2}/\d{2}/\d{4}$")]["fecha"]
print(f"En dd/mm/aaaa: primer numero > 12 en {(dmy.str[:2].astype(int) > 12).sum()} filas, "
      f"segundo numero > 12 en {(dmy.str[3:5].astype(int) > 12).sum()} -> confirma DIA/MES")
iso = v["fecha"].str.match(r"^\d{4}-\d{2}-\d{2}$")
fuera = v[iso & ((v["fecha"] < "2025-11-01") | (v["fecha"] > "2026-10-31"))]
print("\nFechas fuera del periodo nov-2025 a oct-2026:")
print(fuera.to_string(index=False))
print("Vecinas por id (las ventas estan en orden cronologico):")
for idv in fuera["id_venta"]:
    n = int(idv[1:])
    vecinos = [f"V{n - 1:04d}", f"V{n + 1:04d}"]
    print(f"  {idv}: vecinas {v[v['id_venta'].isin(vecinos)][['id_venta', 'fecha']].values.tolist()}")

# --- precio_unitario
pu = v["precio_unitario"]
print(f"\nprecio_unitario con '$': {pu.str.contains('$', regex=False).sum()}")
print(f"precio_unitario con coma decimal: {pu.str.contains(',', regex=False).sum()}")

# --- precio de la venta vs precio del catalogo
precio_cat = dict(zip(productos["id_producto"], precio))
pu_num = pu.str.replace("$", "").str.replace(",", ".").astype(float)
cat = v["id_producto"].str.upper().map(precio_cat)
razon = (pu_num / cat).round(2)
print("\nprecio_unitario / precio_catalogo:")
print(razon.value_counts(dropna=False).to_string())
print(v[razon == 10][["id_venta", "id_producto", "precio_unitario"]].to_string(index=False))

# --- descuento
print("\nFormatos de descuento:")
print(v["descuento"].map(repr).value_counts().to_string())
print("\nDescuento por canal (canal ya normalizado solo para esta tabla):")
canal_tmp = v["canal"].str.strip().str.lower().str.replace(" ", "")
print(pd.crosstab(v["descuento"], canal_tmp).to_string())

# --- canal
print("\nVariantes de canal (repr muestra espacios):")
print(v["canal"].map(repr).value_counts().to_string())

# --- cantidad
print("\nCantidades:")
print(v["cantidad"].astype(int).value_counts().sort_index().to_string())
rara = ~v["cantidad"].isin(["1", "2", "3", "4", "5"])
print(v[rara].to_string(index=False))

# --- id_cliente
vacio = v["id_cliente"] == ""
inexistente = ~vacio & ~v["id_cliente"].isin(clientes["id_cliente"])
print(f"\nid_cliente vacio: {vacio.sum()}  | por canal: "
      f"{canal_tmp[vacio].value_counts().to_dict()}")
print(f"id_cliente que no existe en clientes: {inexistente.sum()}")
print(f"Ventas a los ids duplicados C071/C072/C073: "
      f"{v['id_cliente'].isin(['C071', 'C072', 'C073']).sum()}")

# --- id_producto
no_existe = ~v["id_producto"].isin(productos["id_producto"])
print(f"\nid_producto que no existe tal cual: {no_existe.sum()}")
print(v[no_existe].to_string(index=False))
print(f"Ventas al producto duplicado P13: {(v['id_producto'] == 'P13').sum()}")
