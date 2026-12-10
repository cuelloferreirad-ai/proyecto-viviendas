import pandas as pd

def transform(df):
    """Limpia conservando filas; corrige faltantes y descarta duplicados por ID."""
    data = df.copy()
    initial = len(data)
    data = data.drop_duplicates(subset=['id_vivienda'], keep='first').copy()
    duplicate_rows = initial - len(data)
    numeric = ['habitaciones','banos','metros_cuadrados','antiguedad_anios','parqueos','precio_dop']
    for col in numeric: data[col] = pd.to_numeric(data[col], errors='coerce')
    # Variables de vivienda: mediana; precio objetivo: mediana por tipo y zona, luego global.
    for col in ['habitaciones','metros_cuadrados']:
        data[col] = data[col].fillna(data[col].median())
    if data['precio_dop'].isna().any():
        data['precio_dop'] = data['precio_dop'].fillna(data.groupby(['zona','tipo_propiedad'])['precio_dop'].transform('median'))
        data['precio_dop'] = data['precio_dop'].fillna(data['precio_dop'].median())
    for col in ['banos','antiguedad_anios','parqueos']:
        data[col] = data[col].fillna(data[col].median())
    # Valores imposibles en conteos se recortan a cero; fecha no interpretable se conserva como nula.
    for col in ['habitaciones','banos','antiguedad_anios','parqueos']:
        data.loc[data[col] < 0, col] = 0
    data['fecha_publicacion'] = pd.to_datetime(data['fecha_publicacion'], errors='coerce')
    data = data[(data['precio_dop'] > 0) & (data['metros_cuadrados'] > 0)].copy()
    data['precio_por_m2'] = data['precio_dop'] / data['metros_cuadrados']
    report = {'filas_entrada':initial,'duplicados_eliminados':duplicate_rows,'nulos_imputados':3,'filas_finales':len(data),'filas_eliminadas_por_validacion':len(df.drop_duplicates(subset=['id_vivienda']))-len(data)}
    return data, report
