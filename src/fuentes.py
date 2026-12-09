from contextlib import closing
from pathlib import Path
import io, zipfile, sqlite3
import pandas as pd
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

UCI = 'https://archive.ics.uci.edu/static/public/352/online+retail.zip'
WB = 'https://api.worldbank.org/v2/country/{}/indicator/PA.NUS.FCRF'

def sesion():
    s = requests.Session()
    s.mount('https://', HTTPAdapter(max_retries=Retry(total=2, backoff_factor=1, status_forcelist=[429,500,502,503,504], allowed_methods=['GET'])))
    return s

def crear_bd(carpeta, archivo=None, demo=False):
    carpeta.mkdir(parents=True, exist_ok=True)
    if demo:
        # Datos ficticios únicamente para pruebas reproducibles.
        filas = [(f'{i:03}', f'P{i%3}', ['Taza','Cuaderno','Bolsa'][i%3], i%7+1, f'201{ i%2}-12-{i%9+1:02}', 2.5+i%5, ['United Kingdom','France','Germany'][i%3]) for i in range(36)]
        df = pd.DataFrame(filas, columns=['InvoiceNo','StockCode','Description','Quantity','InvoiceDate','UnitPrice','Country'])
        df.loc[0,'Quantity'] = -1
        df.loc[1,'Country'] = None
        df.loc[2,'UnitPrice'] = 0
    else:
        local = Path(archivo) if archivo else carpeta/'Online Retail.xlsx'
        if not local.exists():
            if archivo: raise FileNotFoundError(local)
            with sesion() as s:
                r = s.get(UCI, timeout=(10,120)); r.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(r.content)) as z:
                nombre = next(n for n in z.namelist() if n.lower().endswith('.xlsx'))
                local.write_bytes(z.read(nombre))
        df = pd.read_excel(local, dtype={'InvoiceNo':str,'StockCode':str})
    df['InvoiceDate'] = pd.to_datetime(df['InvoiceDate'], errors='coerce').dt.strftime('%Y-%m-%d')
    df['Country'] = df['Country'].fillna('').astype(str).str.strip()
    df['Quantity'] = pd.to_numeric(df['Quantity'], errors='coerce')
    df['UnitPrice'] = pd.to_numeric(df['UnitPrice'], errors='coerce')
    paises = pd.DataFrame({'pais':sorted(df['Country'].unique())}); paises['pais_id'] = range(1,len(paises)+1)
    ventas = df.merge(paises,left_on='Country',right_on='pais',validate='many_to_one')
    ventas = ventas[['InvoiceNo','StockCode','Quantity','InvoiceDate','UnitPrice','pais_id']].rename(columns={'InvoiceNo':'factura','StockCode':'producto','Quantity':'cantidad','InvoiceDate':'fecha','UnitPrice':'precio_gbp'})
    ventas.insert(0,'venta_id',range(1,len(ventas)+1))
    ruta = carpeta/'ventas.db'
    with closing(sqlite3.connect(ruta)) as con, con:
        con.executescript('DROP TABLE IF EXISTS ventas; DROP TABLE IF EXISTS paises; CREATE TABLE paises(pais_id INTEGER PRIMARY KEY,pais TEXT NOT NULL UNIQUE); CREATE TABLE ventas(venta_id INTEGER PRIMARY KEY,factura TEXT,producto TEXT,cantidad REAL,fecha TEXT,precio_gbp REAL,pais_id INTEGER REFERENCES paises(pais_id));')
        con.execute('PRAGMA foreign_keys=ON')
        paises[['pais_id','pais']].to_sql('paises',con,if_exists='append',index=False)
        ventas.to_sql('ventas',con,if_exists='append',index=False)
    return ruta

def extraer_sql(ruta):
    with closing(sqlite3.connect(ruta)) as con, con:
        detalle = pd.read_sql_query('SELECT v.*, p.pais FROM ventas v JOIN paises p ON v.pais_id=p.pais_id',con)
        resumen = pd.read_sql_query('SELECT p.pais, COUNT(*) AS filas FROM ventas v JOIN paises p ON v.pais_id=p.pais_id GROUP BY p.pais ORDER BY filas DESC',con)
    return detalle,resumen

def extraer_api(demo=False):
    if demo:
        return pd.DataFrame({'anio':[2010,2011],'crc_usd':[500.,510.],'gbp_usd':[0.65,0.64]})
    tablas=[]
    with sesion() as s:
        for pais,col in [('CRI','crc_usd'),('GBR','gbp_usd')]:
            r=s.get(WB.format(pais),params={'date':'2010:2011','format':'json','per_page':100},timeout=(10,120)); r.raise_for_status()
            payload=r.json()
            if not isinstance(payload,list) or len(payload)<2 or not isinstance(payload[1],list): raise ValueError('Formato inesperado del Banco Mundial')
            tabla=pd.DataFrame(payload[1])[['date','value']].rename(columns={'date':'anio','value':col})
            tabla['anio']=pd.to_numeric(tabla['anio'],errors='raise').astype(int)
            tabla[col]=pd.to_numeric(tabla[col],errors='coerce')
            tablas.append(tabla)
    return tablas[0].merge(tablas[1],on='anio',how='outer',validate='one_to_one')
