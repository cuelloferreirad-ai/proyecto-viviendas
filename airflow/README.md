# Airflow: ejecutar y ver el DAG

Airflow corre localmente dentro de Docker y su interfaz queda en `http://localhost:8080`. Docker Compose monta esta carpeta de DAGs y el proyecto; los datos y artefactos que genera el DAG aparecen en la carpeta `data/`, `models/` y `visualizations/` del proyecto.

## Iniciar interfaz y scheduler

Desde la raíz del proyecto:

```bash
docker compose up --build -d airflow
docker compose logs -f airflow
```

`airflow standalone` inicializa la base, el scheduler, el procesador de DAGs y el servidor web para desarrollo local. La primera ejecución genera credenciales de `admin` en los logs. Abra `http://localhost:8080`, active `etl_viviendas` si aparece pausado y seleccione **Trigger DAG**. En el diagrama verá `extraer_csv` → `limpiar_y_validar` → ramas `cargar_sqlite`, `graficar_datos` y `entrenar_modelos`.

Para revisar estado desde terminal:

```bash
docker compose exec airflow airflow dags list
docker compose exec airflow airflow dags list-runs etl_viviendas
```

Para apagar los servicios sin borrar el estado guardado:

```bash
docker compose stop airflow
```

Airflow Standalone es para desarrollo local; no se debe exponer públicamente como instalación de producción. El puerto se publica solo en `127.0.0.1`.
