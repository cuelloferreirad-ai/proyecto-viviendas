# Sistema de análisis y predicción de precios de viviendas

Proyecto académico sencillo, reproducible y local. Lee el CSV entregado, elimina un duplicado, imputa los tres faltantes, valida precio/área positivos, crea `precio_por_m2`, guarda SQLite, exporta seis visualizaciones, compara dos regresores y publica predicción mediante Flask.

## Requisitos y ejecución
Python 3.10 o superior. Desde esta carpeta:

```bash
python -m venv .venv
Windows: `.venv\Scripts\activate`  
macOS/Linux: `source .venv/bin/activate`
pip install -r requirements.txt
python -m src.run_pipeline
# Para recorrer las etapas del DAG secuencialmente sin Airflow:
python -m src.airflow_tasks all
python src/app.py
```

API en `http://localhost:5000`. Endpoints: `GET /health`, `GET /summary`, `POST /predict`. Ejemplo:

```bash
curl -X POST http://localhost:5000/predict -H "Content-Type: application/json" -d '{"zona":"Naco","tipo_propiedad":"Apartamento","habitaciones":3,"banos":2,"metros_cuadrados":120,"antiguedad_anios":10,"parqueos":1,"estado_propiedad":"Bueno"}'
```

## Docker

```bash
docker compose up --build
```

La API queda en `http://localhost:5000`; Airflow en `http://localhost:8080` para visualizar y disparar el DAG; y la página Streamlit de presentación en `http://localhost:8501`. La página incluye resumen, exploración de datos, comparación de modelos y un formulario de predicción conectado a la API. Las instrucciones de usuario y ejecución de Airflow están en `airflow/README.md`. Para parar los servicios conservando los datos: `docker compose stop`.

## Contenido
- `data/`: CSV original entregado, CSV limpio y SQLite (`viviendas_limpias`).
- `src/`: extracción, transformación, carga, visualización, entrenamiento, API y orquestador.
- `dashboard.py`: página Streamlit para presentar los datos, resultados y predicciones.
- `notebooks/analisis_viviendas.ipynb`: exploración guiada.
- `visualizations/`: cinco PNG y un gráfico interactivo HTML; se generan con el pipeline.
- `models/`: modelo Joblib y métricas.
- `airflow/dags/viviendas_dag.py`: DAG opcional con cinco tareas y tres ramas finales. Su diagrama está en `visualizations/dag_airflow_viviendas.png`; para Airflow, siga `airflow/README.md`.
- `logs/`: registro y resumen de la corrida.
- `informe_tecnico.pdf`, `presentacion_proyecto.pptx`, `video_demostrativo.mp4`: entregables de comunicación.

## Limpieza documentada
Entrada: 281 registros. Se encontró y eliminó 1 duplicado por `id_vivienda`. Se imputaron 3 valores faltantes (mediana para habitaciones y metros cuadrados; mediana por zona y tipo para precio, con respaldo global). Validación: precio y área positivos; 0 filas eliminadas por esta regla. Resultado: 280 registros.

## Modelos y limitaciones
Se comparan Regresión Lineal y Random Forest con partición fija 80/20 y `random_state=42`. El modelo se selecciona por menor MAE de prueba. Ver `models/metricas.json`. Muestra pequeña y sintética/académica; resultados ilustrativos, no tasación profesional.
