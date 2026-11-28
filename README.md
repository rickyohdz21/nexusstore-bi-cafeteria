# NexusStore BI — Cafetería

Proyecto Final de Visualización de Datos (individual): limpieza, análisis y hallazgo sobre un año de ventas de una cafetería (nov 2025 – oct 2026).

> **Hallazgo:** el Combo desayuno es lo que más vende (24.8% del ingreso) y lo que menos gana (3.6% de la utilidad). Si se sube a $89 y se saca de las promociones, la utilidad anual crece unos $5,600 (+7%).

## Requisitos
- Windows con Python 3.11 (probado con 3.11.9)
- Internet solo para dos cosas: instalar las librerías y cargar Chart.js en el dashboard

## Reproducir todo desde cero (un comando por paso)
Corre los comandos en PowerShell, desde la carpeta del proyecto y en este orden.

**0. Crear el entorno virtual e instalar las librerías**
```powershell
python -m venv venv
```
```powershell
venv\Scripts\python -m pip install -r requirements.txt
```

**1. Cargar los CSV sucios a SQLite** (crea `nexusstore.db` con las tablas `*_raw` y las tablas limpias vacías)
```powershell
venv\Scripts\python cargar_bd.py --carpeta datos --modo sqlite
```
```powershell
venv\Scripts\python verificar_carga.py
```

**2. Perfilar los datos sucios** (cuenta cada problema; los números están en `DECISIONES.md`)
```powershell
venv\Scripts\python perfilado.py
```

**3. Limpiar y cargar las tablas limpias** (valida con SQL al final)
```powershell
venv\Scripts\python limpieza.py
```

**4. Estadística descriptiva**
```powershell
venv\Scripts\python estadistica.py
```

**5. Serie de tiempo** (crea `resultados/serie_mensual.png` y `.csv`)
```powershell
venv\Scripts\python serie_tiempo.py
```

**6. Hallazgo** (exploración y escenarios del combo)
```powershell
venv\Scripts\python hallazgos.py
```
```powershell
venv\Scripts\python hallazgo_combo.py
```

**7. Dashboard**: generar el JSON, levantar el servidor y abrir `http://localhost:8000/dashboard/`
```powershell
venv\Scripts\python generar_datos_dashboard.py
```
```powershell
venv\Scripts\python -m http.server 8000
```
*El dashboard lee `datos.json` con `fetch`, y el navegador no lo permite si se abre el HTML con doble clic. Por eso hace falta el servidor.*

**8. Extras**

API (abrir `http://localhost:5000/resumen`; se detiene con Ctrl+C):
```powershell
venv\Scripts\python api.py
```
Cotización en PDF (queda en `cotizaciones/`):
```powershell
venv\Scripts\python cotizacion.py --cliente "Despacho Ruiz" --pedido P07:30,P01:30,P11:30 --descuento 10
```

> Si la consola marca error con los acentos, antes de los comandos corre `$env:PYTHONIOENCODING = "utf-8"`.

## Qué hay en cada archivo
| Archivo | Para qué |
|---|---|
| `datos/` | CSV originales (sucios). No se modifican |
| `cargar_bd.py`, `schema_limpio.sql` | Kit del profesor: carga raw y tablas destino |
| `verificar_carga.py` | Fase 1: verifica los conteos con `SELECT COUNT(*)` |
| `perfilado.py` | Fase 2: cuenta cada problema de los datos |
| `DECISIONES.md` | Fase 2–3: tabla de problemas y decisiones, y resumen antes → después |
| `limpieza.py` | Fase 3: una función por tabla, carga a las tablas limpias y validación SQL |
| `estadistica.py` | Fase 4: ingreso, utilidad y medidas por venta, categoría y canal |
| `serie_tiempo.py` | Fase 5: serie mensual, media móvil de 3 meses y mes pico |
| `hallazgos.py`, `hallazgo_combo.py`, `HALLAZGO.md` | Fase 6: exploración, escenarios e impacto |
| `generar_datos_dashboard.py`, `dashboard/` | Fase 7: JSON y dashboard con Chart.js |
| `Informe.md` | Fase 7: informe ejecutivo |
| `api.py`, `cotizacion.py` | Fase 8: extras |
| `GUION_EXPOSICION.md` | Fase 9: guion, preguntas difíciles y partes del código clave |
| `evidencias/` | Salidas guardadas de cada fase y `ventas_excluidas.csv` |
| `resultados/` | CSV y gráficas PNG del análisis |
| `datos_limpios/` | Copia en CSV de las tablas limpias |
| `plantilla_analisis.py`, `README_KIT_PROFESOR.md`, `LEEME_INDIVIDUAL.txt` | Archivos originales del kit |

## Resultado de la limpieza
| Tabla | Antes | Después |
|---|---|---|
| productos | 13 | 12 |
| clientes | 73 | 70 |
| ventas | 1570 | 1515 |
