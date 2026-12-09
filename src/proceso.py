from contextlib import closing
import sqlite3
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def transformar(ventas, tasas):
    v=ventas.copy(); t=tasas.copy(); inicial=len(v)
    v['fecha']=pd.to_datetime(v['fecha'],errors='coerce')
    for c in ['cantidad','precio_gbp']: v[c]=pd.to_numeric(v[c],errors='coerce')
    v['pais']=v['pais'].fillna('').str.strip()
    v=v.drop_duplicates(subset=['venta_id'])
    v=v[v['fecha'].notna() & v['cantidad'].gt(0) & v['precio_gbp'].gt(0) & v['pais'].ne('') & ~v['factura'].fillna('').str.upper().str.startswith('C')].copy()
    descartadas=inicial-len(v)
    v['anio']=v['fecha'].dt.year
    for c in ['crc_usd','gbp_usd']: t[c]=pd.to_numeric(t[c],errors='coerce')
    t=t[t['crc_usd'].gt(0)&t['gbp_usd'].gt(0)].copy()
    t['crc_gbp']=t['crc_usd']/t['gbp_usd']
    final=v.merge(t,on='anio',how='left',validate='many_to_one',indicator=True)
    if final.empty or final['_merge'].ne('both').any(): raise ValueError('No hay ventas válidas o faltan tasas para algún año; no se publican resultados incompletos.')
    final=final.drop(columns='_merge'); final['ingreso_gbp']=final['cantidad']*final['precio_gbp']; final['ingreso_crc']=final['ingreso_gbp']*final['crc_gbp']; final['mes']=final['fecha'].dt.strftime('%Y-%m')
    assert final['venta_id'].is_unique
    return final,descartadas

def cargar(df, carpeta):
    carpeta.mkdir(parents=True,exist_ok=True)
    df.to_csv(carpeta/'ventas_combinadas.csv',index=False)
    with closing(sqlite3.connect(carpeta/'reporte.db')) as con, con: df.to_sql('ventas_combinadas',con,if_exists='replace',index=False)

def analizar(df, carpeta, graficos, descartadas, demo):
    graficos.mkdir(parents=True,exist_ok=True)
    pais=df.groupby('pais')['ingreso_crc'].sum().sort_values(ascending=False)
    mes=df.groupby('mes')['ingreso_crc'].sum().sort_index()
    tasa=df.groupby('anio')['crc_gbp'].first().sort_index()
    for serie,nombre,titulo,x,y,tipo in [(pais.head(10).sort_values(),'01_paises','Top 10 países por ingresos estimados','Ingresos (CRC)','País','barh'),(mes,'02_meses','Evolución mensual de ventas','Mes','Ingresos (CRC)','line'),(tasa,'03_tasas','Tipo de cambio cruzado anual','Año','CRC por GBP','bar')]:
        fig,ax=plt.subplots(figsize=(10,5)); serie.plot(kind=tipo,ax=ax,color='#176B87'); ax.set(title=titulo,xlabel=x,ylabel=y); ax.ticklabel_format(style='plain',axis='x' if tipo=='barh' else 'y'); ax.grid(alpha=.2); fig.tight_layout(); fig.savefig(graficos/f'{nombre}.png',dpi=150); plt.close(fig)
    pais.to_csv(carpeta/'por_pais.csv'); mes.to_csv(carpeta/'por_mes.csv'); tasa.to_csv(carpeta/'por_anio.csv')
    estado='PRUEBA CON DATOS FICTICIOS — no son resultados reales' if demo else 'Resultados de fuentes públicas reales'
    texto=f'''# Informe final — Ventas internacionales en colones\n\n**{estado}**\n\n## Objetivo y método\nEstimar ingresos brutos de ventas válidas de un comercio británico. Se combinan las líneas de venta UCI con los promedios anuales del Banco Mundial por año. CRC/GBP = (CRC/USD)/(GBP/USD). No representa ingresos netos ni el tipo de cambio exacto de cada transacción.\n\nFilas válidas: {len(df):,}. Filas descartadas: {descartadas:,}. Total estimado: CRC {df.ingreso_crc.sum():,.2f}.\n\n## 1. ¿Qué país registra más ingresos?\n{pais.idxmax()} registra CRC {pais.max():,.2f}, equivalente al {100*pais.max()/pais.sum():.2f}% del total. El gráfico compara los principales mercados.\n\n![Países](../graficos/01_paises.png)\n\n## 2. ¿En qué mes se registran más ingresos?\n{mes.idxmax()} alcanza CRC {mes.max():,.2f}. Diciembre de 2010 y 2011 puede tener cobertura parcial; no se infiere estacionalidad causal.\n\n![Meses](../graficos/02_meses.png)\n\n## 3. ¿Cómo cambia el valor estimado de una libra en colones?\n'''
    for a,v in tasa.items(): texto+=f'- {a}: CRC {v:,.2f} por GBP.\n'
    texto+='\n![Tasas](../graficos/03_tasas.png)\n\n## Conclusiones\nLos resultados permiten identificar el mercado y el mes con mayores ingresos brutos estimados. La conversión anual permite expresar los ingresos en una unidad común, pero no mide ganancias ni liquidaciones bancarias reales. Se excluyen devoluciones, cancelaciones y precios no positivos. Las tasas faltantes detienen el proceso para evitar imputaciones falsas.\n'
    (carpeta/'Informe_Final.md').write_text(texto,encoding='utf-8')
