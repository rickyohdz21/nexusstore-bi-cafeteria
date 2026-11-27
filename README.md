# NexusStore BI — Kit de arranque (alumno)

Tu proyecto es **individual**. Vas a tomar los datos de un negocio (sucios, como en la vida real), limpiarlos, analizarlos y presentar un **hallazgo** que puedas defender.

## Qué trae este kit

| Archivo | Para qué sirve |
|---|---|
| `datos/` | **Tus** CSV (te los entrega el maestro): `productos.csv`, `clientes.csv`, `ventas.csv` |
| `datos_demo/` | Datos de práctica para probar que todo funciona |
| `cargar_bd.py` | Sube tus CSV a MySQL (o SQLite) |
| `schema_limpio.sql` | Tablas destino, ya con tipos y llaves |
| `plantilla_analisis.py` | Tu guía de trabajo: perfilar → limpiar → estadística → serie de tiempo → hallazgo |

## Paso a paso (sesión 1)

**1. Instala lo necesario**
```
pip install -r requirements.txt
```

**2. Prueba con los datos demo** (ya debe correr sin errores)
```
python plantilla_analisis.py
```

**3. Carga tus datos a la base**

Lo más fácil, sin servidor (SQLite):
```
python cargar_bd.py --carpeta datos --modo sqlite
```
Con MySQL:
```
python cargar_bd.py --carpeta datos --modo mysql --usuario root --password TU_CLAVE --base nexusstore_TUNOMBRE
```
Debe imprimir cuántas filas cargó por tabla. Tu entregable de hoy es una **captura de esa salida** más el **nombre de tu negocio**.

**4. Mira tus datos**

En `plantilla_analisis.py` cambia `CARPETA_CSV = "datos_demo"` por `"datos"` y ejecútalo. Te muestra los problemas que tienen tus datos. Anótalos: tu trabajo es detectarlos todos.

## Reglas del juego

- Los datos están sucios **a propósito**. No hay una lista de qué está mal; encontrarlo es parte de la calificación.
- Los formatos de fecha locales son **día/mes/año**.
- Toda decisión de limpieza se justifica: *¿por qué eliminé esta fila y no la corregí?*
- Puedes usar IA, pero en la exposición **defiendes tu propio código** y respondes preguntas sobre él.
- Puedes preguntarte dudas con tus compañeros, pero cada quien entrega su propio trabajo.
- Python es obligatorio para la parte estadística. Lo demás (backend, web, herramienta de dashboard) es libre.
- Tablas `*_raw` = datos originales, **no las modifiques**. Limpia en Python y guarda en las tablas sin `_raw`.
