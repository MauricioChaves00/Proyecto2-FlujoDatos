from pathlib import Path
import pandas as pd
import streamlit as st
import altair as alt

st.set_page_config(page_title='Retail Analytics | Ventas internacionales', page_icon='📊', layout='wide')
st.markdown('''<style>
.block-container {max-width: 1450px; padding-top: 2rem;}
[data-testid="stMetric"] {border: 1px solid #64748b55; border-radius: 14px; padding: 16px;}
</style>''', unsafe_allow_html=True)
base = Path(__file__).resolve().parent
st.sidebar.header('Filtros del reporte')
demo = st.sidebar.checkbox('Usar datos ficticios de prueba', value=False)
ruta = (base / 'demo' if demo else base) / 'resultados' / 'ventas_combinadas.csv'
st.title('📊 Retail Analytics')
st.caption('Ventas internacionales · UCI Online Retail II + Banco Mundial · BIS08')
if demo:
    st.warning('MODO DEMOSTRACIÓN: datos ficticios, no representan resultados reales.')
if not ruta.exists():
    st.error('No se encontró el CSV. Ejecuta el pipeline primero o activa la demostración.')
    st.stop()

@st.cache_data
def cargar_datos(path, modificado):
    return pd.read_csv(path, dtype={'factura': str})

df = cargar_datos(str(ruta), ruta.stat().st_mtime_ns)
paises = sorted(df.pais.unique())
anios = sorted(df.anio.unique().tolist())
seleccion = st.sidebar.multiselect('Países (vacío = todos)', paises)
periodos = st.sidebar.multiselect('Años', anios, default=anios)
f = df[df.pais.isin(seleccion or paises) & df.anio.isin(periodos)].copy()
st.sidebar.caption('Los filtros actualizan todas las tarjetas, gráficos y la descarga.')
if f.empty:
    st.info('No hay registros para los filtros seleccionados.')
    st.stop()

a,b,c,d = st.columns(4)
a.metric('Ingresos estimados', f'₡{f.ingreso_crc.sum():,.0f}')
b.metric('Líneas de venta', f'{len(f):,}')
c.metric('Unidades vendidas', f'{f.cantidad.sum():,.0f}')
d.metric('Países', f'{f.pais.nunique():,}')
st.caption('Ingresos brutos estimados usando tipos de cambio promedio anuales. No equivalen a ganancias.')
pais = f.groupby('pais', as_index=False).ingreso_crc.sum().sort_values('ingreso_crc', ascending=False)
mes = f.groupby('mes', as_index=False).ingreso_crc.sum().sort_values('mes')
tasas = f.groupby('anio', as_index=False).crc_gbp.first()
tasas['anio'] = tasas.anio.astype(str)
left,right = st.columns(2)
with left:
    st.subheader('Principales mercados')
    chart = alt.Chart(pais.head(10)).mark_bar(color='#168aad', cornerRadiusEnd=5).encode(y=alt.Y('pais:N', sort='-x', title='País'), x=alt.X('ingreso_crc:Q', title='Ingresos (CRC)'), tooltip=['pais:N', alt.Tooltip('ingreso_crc:Q', title='Ingresos CRC', format=',.2f')]).properties(height=340).interactive()
    st.altair_chart(chart, use_container_width=True)
with right:
    st.subheader('Evolución mensual')
    chart = alt.Chart(mes).mark_line(point=True, color='#168aad').encode(x=alt.X('mes:O', title='Mes'), y=alt.Y('ingreso_crc:Q', title='Ingresos (CRC)'), tooltip=['mes:O', alt.Tooltip('ingreso_crc:Q', format=',.2f')]).properties(height=340).interactive()
    st.altair_chart(chart, use_container_width=True)
    st.caption('Los meses extremos pueden tener cobertura parcial.')
st.subheader('Tipo de cambio anual')
chart = alt.Chart(tasas).mark_bar(color='#647acb', size=65).encode(x=alt.X('anio:N', title='Año'), y=alt.Y('crc_gbp:Q', title='Colones por libra esterlina'), tooltip=['anio:N', alt.Tooltip('crc_gbp:Q', format=',.2f')]).properties(height=240)
st.altair_chart(chart, use_container_width=True)
st.subheader('Conclusiones de la selección')
st.write(f"El mercado con mayores ingresos es **{pais.iloc[0].pais}**, con ₡{pais.iloc[0].ingreso_crc:,.2f}. El mes con mayor ingreso es **{mes.loc[mes.ingreso_crc.idxmax(), 'mes']}**.")
st.subheader('Detalle de ventas')
st.dataframe(f[['factura','producto','fecha','pais','cantidad','ingreso_gbp','ingreso_crc']].head(1000), use_container_width=True, hide_index=True)
st.caption('Vista de hasta 1.000 filas. La descarga incluye todos los registros filtrados.')
st.download_button('Descargar datos filtrados (CSV)', f.to_csv(index=False).encode('utf-8-sig'), 'ventas_filtradas.csv', 'text/csv')
