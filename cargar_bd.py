#!/usr/bin/env python3
"""
Carga tus CSV sucios a una base de datos y crea las tablas limpias vacias.

  - Tablas *_raw : datos TAL CUAL llegaron (todo texto). No las modifiques.
  - Tablas limpias (productos, clientes, ventas): vacias, definidas en schema_limpio.sql.
    Tu trabajo es limpiar en Python y cargar ahi el resultado.

Ejemplos:
  python cargar_bd.py --modo sqlite                       # lo mas facil, sin servidor
  python cargar_bd.py --modo mysql --usuario root --password TU_CLAVE
  python cargar_bd.py --modo mysql --host 127.0.0.1 --base nexusstore_ana --usuario root --password TU_CLAVE

Para MySQL necesitas:  pip install pymysql
"""
import argparse
import csv
import os
import sqlite3
import sys

TABLAS = {"productos": "productos_raw", "clientes": "clientes_raw", "ventas": "ventas_raw"}


def leer_csv(ruta):
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        r = csv.reader(f)
        cols = next(r)
        return cols, list(r)


def conectar(a):
    if a.modo == "sqlite":
        return sqlite3.connect(a.archivo), "?"
    try:
        import pymysql
    except ImportError:
        sys.exit("Falta pymysql. Instala con:  pip install pymysql   (o usa --modo sqlite)")
    base = pymysql.connect(host=a.host, port=a.puerto, user=a.usuario, password=a.password,
                           charset="utf8mb4", autocommit=True)
    with base.cursor() as c:
        c.execute(f"CREATE DATABASE IF NOT EXISTS `{a.base}` CHARACTER SET utf8mb4")
    base.close()
    conn = pymysql.connect(host=a.host, port=a.puerto, user=a.usuario, password=a.password,
                           database=a.base, charset="utf8mb4")
    return conn, "%s"


def ejecutar_script(conn, ruta):
    with open(ruta, encoding="utf-8") as f:
        lineas = [l for l in f if not l.strip().startswith("--")]
    texto = "".join(lineas)
    cur = conn.cursor()
    for sentencia in texto.split(";"):
        if sentencia.strip():
            cur.execute(sentencia)
    conn.commit()


def cargar_raw(conn, ph, modo, tabla, cols, filas):
    tipo = "TEXT" if modo == "sqlite" else "VARCHAR(255)"
    cur = conn.cursor()
    cur.execute(f"DROP TABLE IF EXISTS {tabla}")
    cur.execute(f"CREATE TABLE {tabla} ({', '.join(f'{c} {tipo}' for c in cols)})")
    cur.executemany(
        f"INSERT INTO {tabla} ({', '.join(cols)}) VALUES ({', '.join([ph] * len(cols))})", filas)
    conn.commit()


def main():
    ap = argparse.ArgumentParser(description="Carga CSV a MySQL o SQLite.")
    ap.add_argument("--carpeta", default="datos", help="Carpeta con productos.csv, clientes.csv y ventas.csv")
    ap.add_argument("--modo", choices=["mysql", "sqlite"], default="sqlite")
    ap.add_argument("--archivo", default="nexusstore.db", help="Archivo SQLite (solo --modo sqlite)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--puerto", type=int, default=3306)
    ap.add_argument("--usuario", default="root")
    ap.add_argument("--password", default="")
    ap.add_argument("--base", default="nexusstore", help="Nombre de la base (solo MySQL)")
    a = ap.parse_args()

    for nombre in TABLAS:
        if not os.path.exists(os.path.join(a.carpeta, f"{nombre}.csv")):
            sys.exit(f"No encuentro {a.carpeta}/{nombre}.csv")

    conn, ph = conectar(a)
    for nombre, tabla in TABLAS.items():
        cols, filas = leer_csv(os.path.join(a.carpeta, f"{nombre}.csv"))
        cargar_raw(conn, ph, a.modo, tabla, cols, filas)
        print(f"  {tabla:15s} {len(filas):6d} filas cargadas")

    ejecutar_script(conn, os.path.join(os.path.dirname(os.path.abspath(__file__)), "schema_limpio.sql"))
    print("  Tablas limpias (productos, clientes, ventas) creadas, vacias.")
    conn.close()
    destino = a.archivo if a.modo == "sqlite" else f"{a.host}/{a.base}"
    print(f"Listo -> {destino}")


if __name__ == "__main__":
    main()
