# Proyecto 2 — De los datos crudos al reporte final
**BIS08 · Estructuras de Datos**

Integrantes (2–3): completar con nombres reales antes de entregar.

## Objetivo
Analizar ventas internacionales de un comercio británico y estimar su valor en colones costarricenses. Se estudian mercados, evolución mensual y tipos de cambio.

## Fuentes públicas
- Daqing Chen, Online Retail (2015), UCI Machine Learning Repository, https://doi.org/10.24432/C5BW33 — https://archive.ics.uci.edu/dataset/352/online+retail (CC BY 4.0). Ventas de diciembre 2010 a diciembre 2011, precios en GBP. Se importa el archivo original a SQLite con tablas relacionadas `ventas` y `paises`.
- Banco Mundial, World Development Indicators, indicador PA.NUS.FCRF (moneda local por dólar estadounidense, promedio anual), https://data.worldbank.org/indicator/PA.NUS.FCRF. Consultas HTTP GET a https://api.worldbank.org/v2/country/CRI/indicator/PA.NUS.FCRF y equivalente GBR, con `date=2010:2011&format=json`.

## Instalación y ejecución (Windows / VS Code)
Requiere Python 3.10+ y conexión a internet para la ejecución real. Abre la carpeta descomprimida en VS Code y ejecuta en la terminal:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe pipeline.py
```

En macOS/Linux sustituye `.venv\Scripts\python.exe` por `.venv/bin/python`. Si ya tienes las dependencias puedes usar directamente `python pipeline.py`. La primera ejecución descarga el archivo UCI (aprox. 23 MB) y consulta las tasas. Si falla la descarga UCI, puedes descargar y extraer el archivo manualmente desde su página y ejecutar `python pipeline.py --archivo "ruta/Online Retail.xlsx"`. No se requiere clave API.

## Salidas reales
- `data/ventas.db`: fuente SQL relacional.
- `resultados/ventas_combinadas.csv` y `reporte.db`: datos combinados.
- `resultados/auditoria_sql.csv`, `tasas_api.csv`, `por_pais.csv`, `por_mes.csv`, `por_anio.csv`: evidencia.
- `resultados/Informe_Final.md`: informe con resultados calculados automáticamente y enlaces a los tres PNG de `graficos/`.

## Cinco piezas
1. `src/fuentes.py / extraer_sql`: JOIN de ventas y países y GROUP BY para auditoría de filas.
2. `src/fuentes.py / extraer_api`: requests GET, JSON y DataFrame; timeout, reintentos, validación de estructura.
3. `src/proceso.py / transformar`: fechas y números válidos, descarta cancelaciones, cantidades y precios no positivos y países faltantes; controla duplicación de ID y relación muchos-a-uno por año. CRC/GBP = CRC/USD dividido por GBP/USD; ingreso CRC = cantidad × precio GBP × CRC/GBP.
4. `src/proceso.py / cargar`: CSV y to_sql con replace; no acumula registros al repetir.
5. `src/proceso.py / analizar`: tres preguntas, gráficos y conclusiones dinámicas.

## Investigación previa
REST permite consultar recursos mediante HTTP; GET recupera información sin modificarla. JSON es un formato de intercambio de datos estructurados; `r.json()` interpreta la respuesta y `pd.DataFrame` convierte registros en tabla. Una API puede fallar por red, HTTP, formato o valores nulos: se usan timeouts, reintentos y validaciones; si faltan tasas se detiene el flujo. Reprocesar con append duplicaría ingresos: se reemplazan tablas y archivos, y se valida la cardinalidad del merge. Las ventas UCI y las tasas del Banco Mundial son fuentes independientes relacionadas por año.

## Pruebas y bonus
`python pipeline.py --demo` usa exclusivamente datos ficticios y guarda en `demo/`. No entregar ese informe como evidencia real. `python -m unittest discover -s tests` verifica el cálculo, ausencia de duplicados al repetir, creación de informe y rechazo de tasas faltantes. Dashboard: `python -m streamlit run dashboard.py`; filtros de país y año y descarga CSV. Por defecto muestra únicamente resultados reales.

## Declaración de uso de IA
ChatGPT generó la estructura, código Python, consultas SQL, manejo de errores, documentación, pruebas y guion a partir del enunciado. Se ejecutaron las pruebas locales con datos ficticios; ambas pasaron. La red del entorno de generación no permitió descargar UCI ni consultar el Banco Mundial, por lo que la ejecución real y el dashboard en navegador deben comprobarse por los integrantes. Antes de entregar, ejecutar el flujo real, contrastar las tasas contra la fuente, verificar una conversión manualmente y revisar cada gráfico. Los integrantes deben añadir qué comprobaciones realizaron efectivamente, sin atribuirse pruebas no hechas.

## GitHub
Crear un repositorio vacío en GitHub. Desde esta carpeta:
```bash
git init
git add .
git commit -m "Proyecto 2: pipeline ETL y análisis"
git branch -M main
git remote add origin URL_DE_TU_REPOSITORIO
git push -u origin main
```
Los archivos de datos masivos se excluyen; el pipeline los reconstruye. Se incluyen informe real generado y gráficos cuando existan. Revisar que el enlace sea accesible al profesor.
