# Guion de defensa (3–5 minutos)
- 0:00–0:35. Presentar el objetivo, las dos fuentes independientes y el período. Explicar que los precios están en GBP y se desean expresar en CRC.
- 0:35–1:15. Abrir `src/fuentes.py`: mostrar JOIN y GROUP BY y la consulta GET, JSON y DataFrame. Ejecutar `python pipeline.py` o mostrar una ejecución real previamente guardada si no hay internet.
- 1:15–2:00. Abrir `transformar`: explicar filtros, relación muchos-a-uno por año, tasa cruzada y cálculo del ingreso. Mostrar una fila y verificar la multiplicación con calculadora.
- 2:00–2:30. Mostrar CSV y SQLite, explicar que replace evita acumulación de filas.
- 2:30–3:30. Abrir informe real y los tres gráficos: señalar país líder, mes líder y diferencia anual de la tasa con los valores generados. No confundir ingresos brutos estimados con ganancias.
- 3:30–4:15. Mostrar dashboard y explicar qué generó IA y cuáles comprobaciones se realizaron realmente.

## Preguntas posibles
**¿Por qué dividir las tasas?** Ambas son moneda local/USD, al dividir CRC/USD entre GBP/USD se cancelan los dólares y queda CRC/GBP.
**¿Por qué no usar append?** Una segunda corrida duplicaría los mismos datos; replace genera una nueva versión del resultado.
**¿Qué pasa si la API falla?** Se reintenta y se informa el error; no se inventa una tasa.
**¿Por qué el promedio anual?** La fuente pública elegida lo ofrece y simplifica la unión; no representa el cambio diario de cada venta.
**¿Qué significa JOIN vs merge?** JOIN relaciona las tablas SQL; merge integra el DataFrame SQL con el DataFrame API.
