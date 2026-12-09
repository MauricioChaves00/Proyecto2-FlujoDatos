# Informe final — Ventas internacionales en colones

**PRUEBA CON DATOS FICTICIOS — no son resultados reales**

## Objetivo y método
Estimar ingresos brutos de ventas válidas de un comercio británico. Se combinan las líneas de venta UCI con los promedios anuales del Banco Mundial por año. CRC/GBP = (CRC/USD)/(GBP/USD). No representa ingresos netos ni el tipo de cambio exacto de cada transacción.

Filas válidas: 33. Filas descartadas: 3. Total estimado: CRC 477,291.47.

## 1. ¿Qué país registra más ingresos?
United Kingdom registra CRC 177,780.65, equivalente al 37.25% del total. El gráfico compara los principales mercados.

![Países](../graficos/01_paises.png)

## 2. ¿En qué mes se registran más ingresos?
2011-12 alcanza CRC 243,445.31. Diciembre de 2010 y 2011 puede tener cobertura parcial; no se infiere estacionalidad causal.

![Meses](../graficos/02_meses.png)

## 3. ¿Cómo cambia el valor estimado de una libra en colones?
- 2010: CRC 769.23 por GBP.
- 2011: CRC 796.88 por GBP.

![Tasas](../graficos/03_tasas.png)

## Conclusiones
Los resultados permiten identificar el mercado y el mes con mayores ingresos brutos estimados. La conversión anual permite expresar los ingresos en una unidad común, pero no mide ganancias ni liquidaciones bancarias reales. Se excluyen devoluciones, cancelaciones y precios no positivos. Las tasas faltantes detienen el proceso para evitar imputaciones falsas.
