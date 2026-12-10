from pathlib import Path
import sys, sqlite3
from flask import Flask, request, jsonify
import joblib
ROOT=Path(__file__).resolve().parents[1]; sys.path.insert(0,str(ROOT))
from src.train_model import FEATURES
app=Flask(__name__)
BUNDLE=joblib.load(ROOT/'models'/'modelo_viviendas.pkl')
MODEL=BUNDLE['model']
@app.get('/health')
def health(): return jsonify({'status':'ok','modelo':BUNDLE['name']})
@app.get('/summary')
def summary():
    with sqlite3.connect(ROOT/'data'/'viviendas.db') as con:
        row=con.execute('SELECT COUNT(*), AVG(precio_dop), AVG(metros_cuadrados), AVG(precio_por_m2) FROM viviendas_limpias').fetchone()
    return jsonify({'registros':row[0],'precio_promedio_dop':row[1],'metros_cuadrados_promedio':row[2],'precio_promedio_por_m2':row[3]})
@app.post('/predict')
def predict():
    payload=request.get_json(silent=True)
    if not isinstance(payload,dict): return jsonify({'error':'Envie un objeto JSON'}),400
    missing=[f for f in FEATURES if f not in payload]
    if missing: return jsonify({'error':'Faltan campos requeridos','campos':missing}),400
    try:
        import pandas as pd
        pred=float(MODEL.predict(pd.DataFrame([{k:payload[k] for k in FEATURES}]))[0])
        return jsonify({'precio_estimado':round(pred,2),'moneda':'DOP'})
    except Exception as e: return jsonify({'error':'No se pudo procesar la vivienda','detalle':str(e)}),400
if __name__=='__main__': app.run(host='0.0.0.0',port=5000)
