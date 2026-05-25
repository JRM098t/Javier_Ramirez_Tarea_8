# main.py (Fragmento de integración)
import pandas as pd
import os
import logging
from utils import (cargar_y_validar_datos, 
                   calcular_eficiencia_dbo, 
                   prueba_t_independiente, 
                   evaluar_calidad_datos)

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def ejecutar_pipeline_analitico():
    ruta_origen = "dataset_set_A_aguas_residuales.xlsx"
    
    # 1. Carga validada con caché automático (Joblib)
    df = cargar_y_validar_datos(ruta_origen)
    
    # 2. Diagnóstico de calidad reutilizable
    calidad = evaluar_calidad_datos(df)
    
    # 3. Cálculo vectorizado de KPI operativo (NumPy)
    df['eficiencia_dbo_pct'] = calcular_eficiencia_dbo(
        df['DBO_entrada_mg_L'], 
        df['DBO_salida_mg_L']
    )
    
    # 4. Validación estadística entre plantas (SciPy)
    resultado_estadistico = prueba_t_independiente(df, 'DBO_salida_mg_L')
    if "p_valor" in resultado_estadistico:
        interpretacion = "Diferencia significativa" if resultado_estadistico["p_valor"] < 0.05 else "Sin diferencia significativa"
        logging.info(f"Comparacion {resultado_estadistico['planta_A']} vs {resultado_estadistico['planta_B']}: {interpretacion} (p={resultado_estadistico['p_valor']})")
    
    # 5. Exportación segmentada por área funcional
    os.makedirs("outputs", exist_ok=True)
    df[['fecha_registro', 'planta', 'caudal_entrada_m3_d', 'DBO_entrada_mg_L', 
        'DBO_salida_mg_L', 'energia_aeracion_kWh', 'lodos_generados_kg_d']].to_csv("outputs/area_operaciones.csv", index=False)
        
    df[['fecha_registro', 'planta', 'DBO_salida_mg_L', 'eficiencia_dbo_pct']].to_csv("outputs/area_gestion_ambiental.csv", index=False)
    
    logging.info("Pipeline ejecutado correctamente. Archivos exportados en outputs/")

if __name__ == "__main__":
    ejecutar_pipeline_analitico()