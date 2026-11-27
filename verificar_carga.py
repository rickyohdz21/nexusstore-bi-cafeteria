"""
Fase 1 - Verificacion de la carga raw.
Cuenta con SQL las filas de cada tabla en nexusstore.db y las compara
con lo que esperamos (lo que dice LEEME_INDIVIDUAL.txt).
Solo LEE la base: no modifica ninguna tabla.
"""
import sqlite3

# Filas que deben tener las tablas raw segun el kit del profesor
ESPERADO = {"productos_raw": 13, "clientes_raw": 73, "ventas_raw": 1570}

con = sqlite3.connect("nexusstore.db")
cur = con.cursor()

print("Verificacion de conteos (SELECT COUNT(*)):")
todo_bien = True
for tabla, esperado in ESPERADO.items():
    cur.execute(f"SELECT COUNT(*) FROM {tabla}")
    real = cur.fetchone()[0]          # fetchone() regresa una tupla: (conteo,)
    estado = "OK" if real == esperado else "DIFERENTE"
    if real != esperado:
        todo_bien = False
    print(f"  {tabla:15s} real={real:5d}  esperado={esperado:5d}  {estado}")

# Las tablas limpias deben existir pero estar vacias en este punto
print("\nTablas limpias (deben estar vacias por ahora):")
for tabla in ["productos", "clientes", "ventas"]:
    cur.execute(f"SELECT COUNT(*) FROM {tabla}")
    print(f"  {tabla:15s} {cur.fetchone()[0]} filas")

con.close()
print("\nResultado:", "todo coincide" if todo_bien else "HAY DIFERENCIAS, revisar")
