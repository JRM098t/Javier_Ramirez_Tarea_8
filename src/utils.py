import numpy as np
import pandas as pd
from scipy import stats
from joblib import Memory
import os
import logging

# Configuración de logging
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

# Configuración de caché para evitar reprocesar datos
memory = Memory(location="./.cache", verbose=0)

@memory.cache
def cargar_y_validar_datos(ruta: str) -> pd.DataFrame:
    """Carga el Excel, valida fechas, elimina duplicados y retorna DataFrame limpio."""
    if not os.path.exists(ruta):
        raise FileNotFoundError(f"Archivo no encontrado: {ruta}")
    
    df = pd.read_excel(ruta)
    df['fecha_registro'] = pd.to_datetime(df['fecha_registro'], errors='coerce')
    duplicados_antes = df.duplicated().sum()
    df = df.drop_duplicates()
    
    logging.info(f"Datos cargados: {len(df)} registros. Duplicados eliminados: {duplicados_antes}")
    return df

def calcular_eficiencia_dbo(entrada: pd.Series, salida: pd.Series) -> np.ndarray:
    """Calcula % de remoción de DBO usando operaciones vectorizadas de NumPy."""
    arr_ent = np.asarray(entrada, dtype=float)
    arr_sal = np.asarray(salida, dtype=float)
    # Evita división por cero y limita resultados entre 0 y 100
    eficiencia = np.where(arr_ent > 0, ((arr_ent - arr_sal) / arr_ent) * 100, np.nan)
    return np.clip(eficiencia, 0, 100)

def prueba_t_independiente(df: pd.DataFrame, variable: str) -> dict:
    """Compara dos plantas usando test t de Welch (SciPy) para varianzas desiguales."""
    plantas = df['planta'].unique()
    if len(plantas) < 2:
        return {"mensaje": "Se requieren al menos 2 plantas para la comparación."}
    
    g1 = df[df['planta'] == plantas[0]][variable].dropna()
    g2 = df[df['planta'] == plantas[1]][variable].dropna()
    t_stat, p_val = stats.ttest_ind(g1, g2, equal_var=False)
    
    return {
        "planta_A": plantas[0], 
        "planta_B": plantas[1], 
        "t_stat": round(float(t_stat), 4), 
        "p_valor": round(float(p_val), 4)
    }

def evaluar_calidad_datos(df: pd.DataFrame) -> dict:
    """Genera un reporte rápido de calidad de datos."""
    reporte = {
        "registros_totales": len(df),
        "nulos_por_columna": df.isnull().sum().to_dict(),
        "duplicados": int(df.duplicated().sum()),
        "rango_pH_valido": bool(df['pH_entrada'].between(6.0, 9.0).all()) if 'pH_entrada' in df.columns else False
    }
    logging.info(f"Reporte calidad: {reporte}")
    return reporte