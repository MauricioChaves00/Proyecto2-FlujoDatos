import unittest, tempfile
from pathlib import Path
import pandas as pd
from pipeline import ejecutar
from src.proceso import transformar
class Pruebas(unittest.TestCase):
    def test_integracion_y_reejecucion(self):
        with tempfile.TemporaryDirectory() as d:
            a=ejecutar(True,raiz=d); b=ejecutar(True,raiz=d)
            pd.testing.assert_frame_equal(a,b)
            self.assertEqual(len(a),33)
            self.assertTrue(a.venta_id.is_unique)
            self.assertAlmostEqual(a.iloc[0].ingreso_crc,a.iloc[0].cantidad*a.iloc[0].precio_gbp*a.iloc[0].crc_usd/a.iloc[0].gbp_usd)
            self.assertTrue((Path(d)/'demo/resultados/Informe_Final.md').exists())
    def test_tasa_faltante(self):
        v=pd.DataFrame([dict(venta_id=1,fecha='2010-01-01',cantidad=1,precio_gbp=2,pais='UK',factura='1')]); t=pd.DataFrame([dict(anio=2011,crc_usd=500,gbp_usd=.65)])
        with self.assertRaises(ValueError): transformar(v,t)
if __name__=='__main__': unittest.main()
