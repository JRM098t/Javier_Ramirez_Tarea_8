# Proyecto de Ciencia de Datos: AquaLimpia
Javier_Ramirez_Tarea_8
# Proyecto AquaLimpia 

## Descripción
Este proyecto analiza el desempeño de plantas de tratamiento de aguas residuales, identificando patrones de incumplimiento en DBO y eficiencia operativa.

### Objetivo General
Desarrollar un marco analítico reproducible que transforme los datos operativos brutos en información estadística procesable para optimizar la eficiencia de remoción de contaminantes y predecir riesgos regulatorios.

### Objetivos Específicos
* Automatizar la ingesta y limpieza de datos de caudales y variables operativas mediante Python.
* Centralizar el cálculo de la eficiencia de remoción de la Demanda Biológica de Oxígeno (DBO).
* Diseñar un dashboard exploratorio para comparar el rendimiento histórico entre las distintas plantas de tratamiento.


### Arquitectura 
* `data/`: Almacenamiento de conjuntos de datos en sus fases cruda, limpia y procesada.
* `src/`: Scripts modulares de Python (`.py`) para funciones de cálculo y procesamiento.
 `outputs/`: Gráficos, reportes PDF 


## Instalación
1. Crear entorno virtual: `python -m venv venv`
2. Activar entorno: `source venv/bin/activate` (o `venv\Scripts\activate` en Windows)
3. Instalar dependencias: `pip install -r requirements.txt`

## Uso
- Ejecutar pipeline principal: `python main.py`
- Lanzar dashboard interactivo: `streamlit run src/dashboard_analitico.py`
