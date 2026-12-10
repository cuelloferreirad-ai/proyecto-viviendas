import sqlite3
from pathlib import Path
import pandas as pd

def load(df, db_path):
    path=Path(db_path); path.parent.mkdir(parents=True,exist_ok=True)
    with sqlite3.connect(path) as con:
        df.to_sql('viviendas_limpias',con,if_exists='replace',index=False)
        n=pd.read_sql_query('SELECT COUNT(*) AS total FROM viviendas_limpias',con).iloc[0,0]
    return int(n)
