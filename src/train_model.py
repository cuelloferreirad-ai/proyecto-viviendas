from pathlib import Path
import json
import joblib
import numpy as np
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

FEATURES=['zona','tipo_propiedad','habitaciones','banos','metros_cuadrados','antiguedad_anios','parqueos','estado_propiedad']
CAT=['zona','tipo_propiedad','estado_propiedad']; NUM=[x for x in FEATURES if x not in CAT]
def train(df, model_dir):
    X=df[FEATURES]; y=df['precio_dop']; Xtr,Xte,ytr,yte=train_test_split(X,y,test_size=.2,random_state=42)
    prep=ColumnTransformer([('cat',OneHotEncoder(handle_unknown='ignore'),CAT),('num',Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUM)])
    models={'Regresion Lineal':LinearRegression(),'Random Forest':RandomForestRegressor(n_estimators=250,min_samples_leaf=2,random_state=42,n_jobs=-1)}
    results={} ; fitted={}
    for name,est in models.items():
        pipe=Pipeline([('prep',prep),('model',est)]); pipe.fit(Xtr,ytr); pred=pipe.predict(Xte)
        results[name]={'MAE':float(mean_absolute_error(yte,pred)),'RMSE':float(np.sqrt(mean_squared_error(yte,pred))),'R2':float(r2_score(yte,pred))}; fitted[name]=pipe
    chosen=min(results,key=lambda k:results[k]['MAE']); path=Path(model_dir); path.mkdir(parents=True,exist_ok=True)
    joblib.dump({'model':fitted[chosen],'features':FEATURES,'name':chosen},path/'modelo_viviendas.pkl')
    (path/'metricas.json').write_text(json.dumps({'modelos':results,'seleccionado':chosen},indent=2,ensure_ascii=False),encoding='utf-8')
    return results,chosen
