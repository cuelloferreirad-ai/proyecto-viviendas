from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px

def create_charts(df, out_dir):
    out=Path(out_dir); out.mkdir(parents=True,exist_ok=True); sns.set_theme(style='whitegrid')
    plt.figure(figsize=(8,5)); sns.histplot(df['precio_dop']/1e6,kde=True,color='#2563eb'); plt.xlabel('Precio (millones DOP)'); plt.title('Distribución de precios'); plt.tight_layout(); plt.savefig(out/'01_distribucion_precios.png',dpi=150); plt.close()
    order=df.groupby('zona')['precio_dop'].median().sort_values().index
    plt.figure(figsize=(10,5)); sns.boxplot(data=df,x='zona',y=df['precio_dop']/1e6,order=order,color='#93c5fd'); plt.xlabel('Zona'); plt.ylabel('Precio (millones DOP)'); plt.xticks(rotation=25,ha='right'); plt.title('Precios por zona'); plt.tight_layout(); plt.savefig(out/'02_boxplot_zona.png',dpi=150); plt.close()
    plt.figure(figsize=(8,6)); sns.heatmap(df.select_dtypes('number').corr(),annot=True,fmt='.2f',cmap='coolwarm',center=0); plt.title('Correlación entre variables numéricas'); plt.tight_layout(); plt.savefig(out/'03_heatmap_correlacion.png',dpi=150); plt.close()
    plt.figure(figsize=(8,5)); sns.regplot(data=df,x='metros_cuadrados',y=df['precio_dop']/1e6,scatter_kws={'alpha':.55},line_kws={'color':'#dc2626'}); plt.xlabel('Metros cuadrados'); plt.ylabel('Precio (millones DOP)'); plt.title('Área y precio'); plt.tight_layout(); plt.savefig(out/'04_area_precio.png',dpi=150); plt.close()
    rooms=df.groupby('habitaciones',as_index=False)['precio_dop'].median(); plt.figure(figsize=(8,5)); sns.barplot(data=rooms,x='habitaciones',y=rooms['precio_dop']/1e6,color='#60a5fa'); plt.xlabel('Habitaciones'); plt.ylabel('Precio mediano (millones DOP)'); plt.title('Precio mediano por habitaciones'); plt.tight_layout(); plt.savefig(out/'05_precio_habitaciones.png',dpi=150); plt.close()
    fig=px.scatter(df,x='metros_cuadrados',y='precio_dop',color='zona',hover_data=['tipo_propiedad','habitaciones','estado_propiedad'],title='Explorador interactivo: área y precio'); fig.write_html(out/'06_explorador_interactivo.html',include_plotlyjs=True)
    return ['01_distribucion_precios.png','02_boxplot_zona.png','03_heatmap_correlacion.png','04_area_precio.png','05_precio_habitaciones.png','06_explorador_interactivo.html']
