import argparse
from pathlib import Path
import requests
from src.fuentes import crear_bd, extraer_sql, extraer_api
from src.proceso import transformar, cargar, analizar

def ejecutar(demo=False, archivo=None, raiz=None):
    raiz=Path(raiz) if raiz else Path(__file__).resolve().parent
    if demo: raiz=raiz/'demo'
    print('1/5 EXTRACT SQL')
    db=crear_bd(raiz/'data',archivo,demo)
    ventas,resumen=extraer_sql(db)
    print('2/5 EXTRACT API')
    tasas=extraer_api(demo)
    print('3/5 TRANSFORM')
    final,descartadas=transformar(ventas,tasas)
    print('4/5 LOAD')
    cargar(final,raiz/'resultados'); resumen.to_csv(raiz/'resultados'/'auditoria_sql.csv',index=False); tasas.to_csv(raiz/'resultados'/'tasas_api.csv',index=False)
    print('5/5 ANALYZE')
    analizar(final,raiz/'resultados',raiz/'graficos',descartadas,demo)
    print(f'Finalizado: {len(final)} filas. Resultados: {raiz / "resultados"}')
    return final

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--demo',action='store_true',help='Prueba ficticia aislada'); p.add_argument('--archivo',help='Ruta a Online Retail.xlsx descargado manualmente'); a=p.parse_args()
    try: ejecutar(a.demo,a.archivo)
    except (requests.RequestException,ValueError,KeyError,OSError) as e: p.exit(1,f'Error: {e}\nComprueba conexión, archivo y formato. No se sustituyen datos reales por ficticios.\n')
