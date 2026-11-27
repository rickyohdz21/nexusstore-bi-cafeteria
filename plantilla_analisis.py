"""
NexusStore BI - Plantilla de analisis
======================================
Este archivo ya corre tal cual (hace el perfilado de tus datos sucios).
Tu trabajo es completar los bloques marcados con TODO, en orden.

Flujo:  1) cargar  ->  2) perfilar  ->  3) limpiar  ->  4) estadistica
        ->  5) serie de tiempo  ->  6) HALLAZGO  ->  7) guardar resultado
"""
import sqlite3
import pandas as pd

# ---------------------------------------------------------------- configuracion
MODO = "csv"                  # "csv" | "sqlite" | "mysql"
CARPETA_CSV = "datos_demo"    # cambia a "datos" cuando tengas TUS datos
ARCHIVO_SQLITE = "nexusstore.db"
MYSQL = dict(host="127.0.0.1", user="root", password="", database="nexusstore")


# ------------------------------------------------------------------ 1. cargar
def cargar_datos():
    """Devuelve (productos, clientes, ventas) tal como llegaron, todo como texto."""
    if MODO == "csv":
        leer = lambda n: pd.read_csv(f"{CARPETA_CSV}/{n}.csv", dtype=str, keep_default_na=False)
        return leer("productos"), leer("clientes"), leer("ventas")
    if MODO == "sqlite":
        con = sqlite3.connect(ARCHIVO_SQLITE)
    else:
        import pymysql
        con = pymysql.connect(**MYSQL)
    leer = lambda n: pd.read_sql(f"SELECT * FROM {n}_raw", con).fillna("").astype(str)
    return leer("productos"), leer("clientes"), leer("ventas")


# ---------------------------------------------------------------- 2. perfilado
def perfilar(df, nombre):
    """Resumen rapido para detectar problemas ANTES de limpiar."""
    print(f"\n===== {nombre}: {df.shape[0]} filas x {df.shape[1]} columnas =====")
    print("Filas duplicadas exactas:", df.duplicated().sum())
    print("Valores vacios por columna:")
    print((df == "").sum().to_string())
    for col in df.columns:
        n = df[col].nunique()
        if n <= 15 and n < len(df):
            print(f"\nValores unicos de '{col}' ({n}):")
            print(df[col].value_counts(dropna=False).to_string())


# ----------------------------------------------------------------- 3. limpieza
def limpiar_productos(prod):
    prod = prod.copy()
    # TODO 3.1: quitar espacios y unificar mayusculas/minusculas en 'categoria'
    # TODO 3.2: convertir 'costo' y 'precio' a numero (cuidado con "$" y con comas decimales)
    # TODO 3.3: detectar el producto duplicado (mismo nombre, otro id) y decidir con cual quedarte
    return prod


def limpiar_clientes(cli):
    cli = cli.copy()
    # TODO 3.4: normalizar 'nombre' (espacios, .title()) y 'ciudad' (Celaya, Celaya Gto., celaya...)
    # TODO 3.5: validar 'email' (que tenga @ y dominio) y dejar vacio/NaN los invalidos
    # TODO 3.6: convertir 'fecha_alta' a fecha (hay varios formatos; el formato local es dia/mes/ano)
    # TODO 3.7: encontrar clientes duplicados (misma persona con dos ids) y decidir como unificarlos
    return cli


def limpiar_ventas(v, productos_limpios, clientes_limpios):
    v = v.copy()
    # TODO 3.8 : eliminar filas duplicadas exactas
    # TODO 3.9 : unificar 'canal' (espacios, mayusculas, "whats app" vs "whatsapp")
    # TODO 3.10: convertir 'precio_unitario' a numero (hay "$", comas decimales y valores absurdos)
    # TODO 3.11: llevar 'descuento' a fraccion 0-1 (hay "10%", "10", "0.10" y vacios)
    # TODO 3.12: convertir 'fecha' a fecha y decidir que hacer con fechas imposibles (futuro / 1900)
    # TODO 3.13: revisar 'cantidad' (ceros, negativos, valores extremos): ¿error o dato real? Justificalo
    # TODO 3.14: id_producto que no existe en productos / id_cliente vacio: ¿eliminar, corregir o marcar?
    return v


# ------------------------------------------------------------- 4. estadistica
def estadistica_descriptiva(serie):
    """TODO 4.1: regresa un dict con media, mediana, rango (max-min), desviacion estandar y n."""
    return {}


# -------------------------------------------------------------- 5. serie tiempo
def ingresos_mensuales(ventas_limpias):
    """TODO 5.1: calcula ingreso = cantidad * precio_unitario * (1 - descuento) y agrupalo por mes.
    Pista: df.set_index('fecha').resample('MS')['ingreso'].sum()
    TODO 5.2: agrega una media movil de 3 meses y señala el mes pico."""
    return None


# ------------------------------------------------------------------ 6. hallazgo
# TODO 6.1: encuentra UN hallazgo no obvio y respaldalo con numeros.
#   Preguntas para explorar (elige y profundiza, no respondas todas):
#   - ¿El producto que mas se vende en unidades es tambien el que mas utilidad deja?
#   - ¿Todos los canales de venta son igual de rentables?
#   - ¿Que pasa con el margen si consideras el costo (productos.costo)?
# TODO 6.2: escribe tu hallazgo en una frase y la evidencia en una tabla o grafica.


# ----------------------------------------------------------------- 7. guardar
def guardar_resultado(prod, cli, ventas):
    """TODO 7.1: guarda tus tablas limpias en CSV (y/o en las tablas limpias de la base de datos)."""
    pass


# ------------------------------------------------------------------------ main
if __name__ == "__main__":
    productos, clientes, ventas = cargar_datos()
    for df, nombre in [(productos, "productos"), (clientes, "clientes"), (ventas, "ventas")]:
        perfilar(df, nombre)

    productos_l = limpiar_productos(productos)
    clientes_l = limpiar_clientes(clientes)
    ventas_l = limpiar_ventas(ventas, productos_l, clientes_l)

    print("\nResumen de ventas (cuando completes TODO 4.1):", estadistica_descriptiva(pd.Series(dtype=float)))
    print("Serie mensual (cuando completes TODO 5.1):", ingresos_mensuales(ventas_l))
    guardar_resultado(productos_l, clientes_l, ventas_l)
    print("\nPlantilla ejecutada. Ve completando los TODO.")
