# 💧 Proyecto San Matías - Agua Potable (Streamlit)

App interactiva del diseño de la red de agua potable de San Matías: población,
caudales de diseño (NB 689), reparto de caudales, diámetros y verificación
hidráulica real (motor EPANET vía la librería WNTR).

## Estructura del proyecto

```
san_matias_app/
├── app.py            # Interfaz Streamlit (7 pestañas)
├── calculos.py        # Fórmulas: población, caudales, reparto, diámetros, hidráulica
├── data.py             # Datos base: censos, topología, elevaciones, longitudes
├── requirements.txt
├── .streamlit/config.toml
└── README.md
```

## 1. Probarla en tu computadora

```bash
# 1. Clona el repo (o entra a la carpeta si ya la tienes)
git clone https://github.com/TU_USUARIO/san-matias-agua-potable.git
cd san-matias-agua-potable

# 2. Crea un entorno virtual (opcional pero recomendado)
python -m venv venv
source venv/bin/activate        # En Windows: venv\Scripts\activate

# 3. Instala dependencias
pip install -r requirements.txt

# 4. Corre la app
streamlit run app.py
```

Se abrirá automáticamente en `http://localhost:8501`.

## 2. Subirla a GitHub

```bash
cd san_matias_app
git init
git add .
git commit -m "Proyecto San Matias - app de diseno de red de agua potable"
git branch -M main
git remote add origin https://github.com/TU_USUARIO/san-matias-agua-potable.git
git push -u origin main
```

(Antes crea el repo vacío en https://github.com/new — dale un nombre, por
ejemplo `san-matias-agua-potable`, y NO lo inicialices con README para evitar
conflictos con el `git push`.)

## 3. Desplegarla en Streamlit Community Cloud

1. Ve a https://share.streamlit.io/ e inicia sesión con tu cuenta de GitHub.
2. Clic en **"New app"**.
3. Elige tu repositorio (`TU_USUARIO/san-matias-agua-potable`), la rama
   (`main`) y el archivo principal (`app.py`).
4. Clic en **"Deploy"**.
5. Espera 1-3 minutos (instala `wntr` y las demás dependencias) y tu app
   quedará publicada en una URL tipo
   `https://tu-usuario-san-matias-agua-potable.streamlit.app`.

Cada vez que hagas `git push` a `main`, Streamlit Cloud vuelve a desplegar la
app automáticamente.

## Notas técnicas

- `wntr` incluye el motor de cálculo de EPANET (compilado), así que la
  verificación hidráulica de la pestaña 7 corre una simulación real, no una
  aproximación.
- Los parámetros de diseño (dotación, coeficientes k1/k2, velocidad de
  diseño, tabla de diámetros comerciales) son ajustables desde la interfaz;
  los datos "duros" del proyecto (censos, topología, elevaciones, longitudes
  de tramos) están en `data.py`.
