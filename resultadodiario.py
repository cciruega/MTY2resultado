import gspread
from google.oauth2.service_account import Credentials
import streamlit as st
import pandas as pd
from streamlit_option_menu import option_menu
import datetime
import requests
import zipfile
import io
import numpy as np
import re
import os
import glob
from html import escape
from streamlit_gsheets import GSheetsConnection
import plotly.express as px
import json

# ============================================================
# 1. CONFIGURACIÓN PRINCIPAL DE LA PÁGINA
# ============================================================
st.set_page_config(
    page_title="Monterrey (Seguimiento y Reportes)", 
    page_icon="📊", 
    layout="wide"
)

# Ocultar marcas de agua de Streamlit
ocultar_iconos = """

"""
st.markdown(ocultar_iconos, unsafe_allow_html=True)

# ============================================================
# 2. FUNCIONES - REPORTE TELCEL (EXCLUSIVO MTY )
# ============================================================
estructura_cac = {
    "MONTERREY 1": [
        "MTY1_MON106_MASTER CONECT_A_MONTERREY 13", "MTY1_MON106_MASTER CONECT_A_MONTERREY 15",
        "MTY1_MON106_MASTER CONECT_A_MONTERREY 16", "MTY1_MON106_MASTER CONECT_A_MONTERREY 19",
        "MTY1_MON106_MASTER CONECT_A_MONTERREY 112", "MTY1_MON104_MASTER CONECT_A_MONTERREY 14",
        "MTY1_MON104_MASTER CONECT_A_MONTERREY 110", "MTY1_MON104_MASTER CONECT_A_MONTERREY 111",
        "MTY1_MON105_MASTER CONECT_A_MONTERREY 11", "MTY1_MON105_MASTER CONECT_A_MONTERREY 17",
        "MTY1_MON105_MASTER CONECT_A_MONTERREY 12", "MTY3_MON106_MASTER CONECT_A_MONTERREY 33",
        "MTY1_MON106_MASTER CONECT_A_MONTERREY 113", "2008604 TCC MON106 EXPRESS PASEO TEC",
        "MTY1_MON106_MASTER CONECT_A_MONTERREY 114", "MTY1_MON106_MASTER CONECT_A_MONTERREY 115",
        "MTY1_MON106_MASTER CONECT_A_MONTERREY 18"
    ],
    "MONTERREY 2": [
        "MTY2_MON109_MASTER CONECT_A_MONTERREY 24", "MTY2_MON109_MASTER CONECT_A_MONTERREY 25",
        "MTY2_MON108_MASTER CONECT_A_MONTERREY 21", "MTY2_MON108_MASTER CONECT_A_MONTERREY 29",
        "MTY2_MON108_MASTER CONECT_A_MONTERREY 27", "MTY2_MON108_MASTER CONECT_A_MONTERREY 28",
        "MTY2_MON109_MASTER CONECT_A_MONTERREY 22", "MTY2_MON109_MASTER CONECT_A_MONTERREY 26",
        "MTY2_MON110_MASTER CONECT_A_MONTERREY 23"
    ],
    "MONTERREY 3": [
        "MTY3_MON111_MASTER CONECT_A_MONTERREY 31", "MTY3_MON111_MASTER CONECT_A_MONTERREY 32",
        "2008604 TCC MON112 EXPRESS MONTEMORELOS"
    ]
}

estructura_cope_mty = {
    "MONTERREY 1": ["CT COLON (MTY)", "CT GONZALITOS", "CT LINCOLN", "CT REVOLUCION", "CT SAN PEDRO [NL]"],
    "MONTERREY 2": ["CT LA SILLA", "CT PUENTES", "CT SANTA CATARINA", "CT SANTA FE [MTY]", "CT UNIVERSIDAD (NL)"],
    "MONTERREY 3": ["CT APODACA", "CT CADEREYTA", "CT GENERAL ESCOBEDO (BRISAS)", "CT LINARES", "CT MONTEMORELOS"]
}

catalogo_asesores_mty = {
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 13": 22, "MTY1_MON106_MASTER CONECT_A_MONTERREY 15": 10,
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 16": 7, "MTY1_MON106_MASTER CONECT_A_MONTERREY 19": 14,
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 112": 14, "MTY1_MON104_MASTER CONECT_A_MONTERREY 14": 29,
    "MTY1_MON104_MASTER CONECT_A_MONTERREY 110": 30, "MTY1_MON104_MASTER CONECT_A_MONTERREY 111": 19,
    "MTY1_MON105_MASTER CONECT_A_MONTERREY 11": 15, "MTY1_MON105_MASTER CONECT_A_MONTERREY 17": 25,
    "MTY1_MON105_MASTER CONECT_A_MONTERREY 12": 24, "MTY3_MON106_MASTER CONECT_A_MONTERREY 33": 6,
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 113": 13, "2008604 TCC MON106 EXPRESS PASEO TEC": 7,
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 114": 4, "MTY1_MON106_MASTER CONECT_A_MONTERREY 115": 11,
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 18": 18,
    "MTY2_MON109_MASTER CONECT_A_MONTERREY 24": 20, "MTY2_MON109_MASTER CONECT_A_MONTERREY 25": 28,
    "MTY2_MON108_MASTER CONECT_A_MONTERREY 21": 20, "MTY2_MON108_MASTER CONECT_A_MONTERREY 29": 8,
    "MTY2_MON108_MASTER CONECT_A_MONTERREY 27": 25, "MTY2_MON108_MASTER CONECT_A_MONTERREY 28": 22,
    "MTY2_MON109_MASTER CONECT_A_MONTERREY 22": 25, "MTY2_MON109_MASTER CONECT_A_MONTERREY 26": 20,
    "MTY2_MON110_MASTER CONECT_A_MONTERREY 23": 20,
    "MTY3_MON111_MASTER CONECT_A_MONTERREY 31": 26, "MTY3_MON111_MASTER CONECT_A_MONTERREY 32": 20,
    "2008604 TCC MON112 EXPRESS MONTEMORELOS": 8
}

nombres_simples_mty = {
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 13": "COUNTRY",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 15": "EXPRESS ESFERA",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 16": "EXPRESS NUEVO SUR",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 19": "SATELITE",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 112": "VALLE ORIENTE",
    "MTY1_MON104_MASTER CONECT_A_MONTERREY 14": "CUMBRES",
    "MTY1_MON104_MASTER CONECT_A_MONTERREY 110": "SENDERO LINCOLN",
    "MTY1_MON104_MASTER CONECT_A_MONTERREY 111": "AZTLAN SERVICIO TECNICO TLC Y CENTRO",
    "MTY1_MON105_MASTER CONECT_A_MONTERREY 11": "CENTRIKA",
    "MTY1_MON105_MASTER CONECT_A_MONTERREY 17": "GALERIAS",
    "MTY1_MON105_MASTER CONECT_A_MONTERREY 12": "CENTRO",
    "MTY3_MON106_MASTER CONECT_A_MONTERREY 33": "EXPRESS FASHION DRIVE",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 113": "EXPRESS HUMBERTO LOBO",
    "2008604 TCC MON106 EXPRESS PASEO TEC": "EXPRESS PASEO TEC",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 114": "EXPRESS VILLAS VALLE",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 115": "PUNTO VALLE",
    "MTY1_MON106_MASTER CONECT_A_MONTERREY 18": "SAN AGUSTIN",
    "MTY2_MON109_MASTER CONECT_A_MONTERREY 24": "EXPOSICION",
    "MTY2_MON109_MASTER CONECT_A_MONTERREY 25": "GUADALUPE",
    "MTY2_MON108_MASTER CONECT_A_MONTERREY 21": "ANAHUAC",
    "MTY2_MON108_MASTER CONECT_A_MONTERREY 29": "EXPRESS PLAZA FIESTA ANAHUAC",
    "MTY2_MON108_MASTER CONECT_A_MONTERREY 27": "PLAZA BELLA",
    "MTY2_MON108_MASTER CONECT_A_MONTERREY 28": "SANTA CATARINA",
    "MTY2_MON109_MASTER CONECT_A_MONTERREY 22": "CITADEL",
    "MTY2_MON109_MASTER CONECT_A_MONTERREY 26": "LAS AMERICAS",
    "MTY2_MON110_MASTER CONECT_A_MONTERREY 23": "ESCOBEDO",
    "MTY3_MON111_MASTER CONECT_A_MONTERREY 31": "APODACA",
    "MTY3_MON111_MASTER CONECT_A_MONTERREY 32": "SUN MALL VIP",
    "2008604 TCC MON112 EXPRESS MONTEMORELOS": "MONTEMORELOS"
}

def _parsear_periodo_telcel(valor):
    if pd.isna(valor):
        return None
    if isinstance(valor, (datetime.datetime, pd.Timestamp)):
        return (int(valor.year), int(valor.month))
    texto = str(valor).strip().lower()
    meses_es = {
        'ene': 1, 'feb': 2, 'mar': 3, 'abr': 4, 'may': 5, 'jun': 6,
        'jul': 7, 'ago': 8, 'sep': 9, 'oct': 10, 'nov': 11, 'dic': 12,
        'jan': 1, 'apr': 4, 'aug': 8, 'dec': 12
    }
    for sep in ['-', '/', ' ']:
        if sep in texto:
            partes = [p.strip() for p in texto.split(sep) if p.strip()]
            if len(partes) >= 2:
                mes_str = partes[0][:3]
                anio_str = partes[1]
                if mes_str in meses_es and anio_str.isdigit():
                    anio = int(anio_str)
                    if anio < 100:
                        anio += 2000
                    return (anio, meses_es[mes_str])
    return None

@st.cache_data(ttl=600, show_spinner=False)
def cargar_historico_asesores_telcel():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    rutas_posibles = [
        os.path.join(base_dir, "Nuevo Directorio Telcel.xlsx"),
        os.path.join(base_dir, "reportetcel", "Nuevo Directorio Telcel.xlsx"),
        "Nuevo Directorio Telcel.xlsx",
        "reportetcel/Nuevo Directorio Telcel.xlsx"
    ]
    ruta_encontrada = next((r for r in rutas_posibles if os.path.exists(r)), None)
    if not ruta_encontrada:
        return None
    try:
        raw = pd.read_excel(ruta_encontrada, sheet_name="Asesores", header=None)
        fila_periodos = raw.iloc[0].ffill()
        fila_subheaders = raw.iloc[1].astype(str).str.strip().str.upper()

        col_estrategia = None
        for idx, val in enumerate(fila_subheaders):
            if val == "NOM_ESTRATEGIA":
                col_estrategia = idx
                break
        if col_estrategia is None:
            col_estrategia = 1

        mapa_columnas = {}
        for col_idx in range(col_estrategia + 1, raw.shape[1]):
            periodo = _parsear_periodo_telcel(fila_periodos.iloc[col_idx])
            tipo_col = fila_subheaders.iloc[col_idx]
            if periodo and tipo_col in ("ASESORES", "META"):
                mapa_columnas.setdefault(periodo, {})[tipo_col] = col_idx

        historico = {}
        for row_idx in range(2, raw.shape[0]):
            nom_est = raw.iloc[row_idx, col_estrategia]
            if pd.isna(nom_est) or str(nom_est).strip() == "":
                continue
            nom_est = str(nom_est).strip()
            historico[nom_est] = {}

            for periodo in sorted(mapa_columnas.keys()):
                cols = mapa_columnas[periodo]
                val_asesores = raw.iloc[row_idx, cols['ASESORES']] if 'ASESORES' in cols else None
                val_meta = raw.iloc[row_idx, cols['META']] if 'META' in cols else None

                asesores_num = pd.to_numeric(val_asesores, errors='coerce')
                meta_num = pd.to_numeric(val_meta, errors='coerce')

                if pd.notna(asesores_num) or pd.notna(meta_num):
                    historico[nom_est][periodo] = {
                        "asesores": int(asesores_num) if pd.notna(asesores_num) else 0,
                        "meta": int(meta_num) if pd.notna(meta_num) else 0
                    }
        return historico
    except Exception as e:
        st.warning(f"⚠️ Error al leer la hoja 'Asesores' de {ruta_encontrada}: {e}")
        return None

def obtener_asesores_y_meta_telcel(cac, anio, mes, historico_excel, catalogo_respaldo):
    if historico_excel and cac in historico_excel and historico_excel[cac]:
        periodos_cac = historico_excel[cac]
        objetivo = (anio, mes)
        if objetivo in periodos_cac:
            dato = periodos_cac[objetivo]
            return dato["asesores"], dato["meta"]
        anteriores = [p for p in periodos_cac.keys() if p <= objetivo]
        if anteriores:
            ultimo_valido = max(anteriores)
            dato = periodos_cac[ultimo_valido]
            return dato["asesores"], dato["meta"]
        primer_valido = min(periodos_cac.keys())
        dato = periodos_cac[primer_valido]
        return dato["asesores"], dato["meta"]

    asesores = catalogo_respaldo.get(cac, 0)
    return asesores, asesores * 2

def colorear_semaforo(val):
    if isinstance(val, str):
        return ''
    if val >= 80.0:
        color = '#28a745'
    elif val >= 50.0:
        color = '#ffc107'
    else:
        color = '#dc3545'
    return f'color: {color}; font-weight: bold;'

def generar_boton_descarga_telcel(df, nombre_archivo, btn_key):
    df_export = df.copy()
    try:
        for col in ['Avance', 'Efectividad']:
            if col in df_export.columns:
                df_export[col] = pd.to_numeric(df_export[col], errors='coerce').fillna(0)
                df_export[col] = df_export[col].apply(lambda x: f"{x:.0f}%")

        output = io.BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df_export.to_excel(writer, index=False, sheet_name='Resultados')
        excel_data = output.getvalue()

        st.download_button(
            label=f"📥 Descargar {nombre_archivo}.xlsx",
            data=excel_data,
            file_name=f"{nombre_archivo}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            key=btn_key
        )
    except Exception:
        csv_data = df_export.to_csv(index=False).encode('utf-8')
        st.download_button(
            label=f"📥 Descargar {nombre_archivo} (CSV)",
            data=csv_data,
            file_name=f"{nombre_archivo}.csv",
            mime="text/csv",
            key=f"{btn_key}_csv"
        )

def cargar_datos_telcel(archivo):
    df_temp = pd.read_excel(archivo, sheet_name="Detalle1", header=2)
    if 'NOM_ESTRATEGIA' in df_temp.columns:
        return df_temp
    return pd.read_excel(archivo, sheet_name="Detalle1")

@st.cache_data(ttl=600)
def obtener_archivo_clarodrive_telcel():
    url_carpeta = "https://i0000.clarodrive.com/s/FSXKpraaEE8owPZ"
    url_descarga = url_carpeta.rstrip('/') + '/download'
    try:
        respuesta = requests.get(url_descarga, timeout=15)
        if respuesta.status_code == 200:
            with zipfile.ZipFile(io.BytesIO(respuesta.content)) as archivo_zip:
                excel_infos = [
                    info for info in archivo_zip.infolist()
                    if info.filename.endswith('.xlsx') and not os.path.basename(info.filename).startswith('~')
                ]
                if excel_infos:
                    excel_reciente = max(excel_infos, key=lambda x: x.date_time)
                    archivo_bytes = io.BytesIO(archivo_zip.read(excel_reciente.filename))

                    fecha_tupla = excel_reciente.date_time
                    fecha_utc = datetime.datetime(
                        year=fecha_tupla[0], month=fecha_tupla[1], day=fecha_tupla[2],
                        hour=fecha_tupla[3], minute=fecha_tupla[4], second=fecha_tupla[5]
                    )
                    fecha_mexico = fecha_utc - datetime.timedelta(hours=6)
                    fecha_str = fecha_mexico.strftime('%d/%m/%Y %H:%M:%S')
                    return archivo_bytes.getvalue(), os.path.basename(excel_reciente.filename), fecha_str
    except Exception:
        pass
    return None, None, None

# ============================================================
# 3. CREACIÓN DEL MENÚ SUPERIOR
# ============================================================
st.title("Monterrey (Seguimiento y Reportes)")

seleccion = option_menu(
    menu_title=None, 
    options=[
        "Resultados Diarios", 
        "Reporte Telcel", 
        "Tablero Bolsas", 
        "Reporte Quejas", 
        "Presentacion Ejecutiva"
    ],
    icons=[
        "bar-chart-line", 
        "phone", 
        "briefcase", 
        "exclamation-diamond", 
        "easel"
    ], 
    menu_icon="cast",
    default_index=0,
    orientation="horizontal",
    styles={
        "container": {"padding": "0!important", "background-color": "#fafafa"},
        "icon": {"color": "orange", "font-size": "18px"}, 
        "nav-link": {"font-size": "15px", "text-align": "center", "margin":"0px", "--hover-color": "#eee"},
        "nav-link-selected": {"background-color": "#024B7A"}, 
    }
)
st.markdown("---")

# ============================================================
# 4. VISTAS DE LA APLICACIÓN
# ============================================================

def mostrar_resultados_diarios():


    # ============================================================
    # CONFIGURACIÓN DE STREAMLIT
    # ============================================================


    st.title("📊 Avance Resultados MTY 2")


    # ============================================================
    # CONFIGURACIÓN DE GOOGLE SHEETS
    # ============================================================

    SHEET_ID = "1arev4xR1GoG2ncP4NhZea3ea0NVwDb9q5DUB5qRFUyY"
    GID = 404326982


    # ============================================================
    # CARGA DE DATOS DESDE GOOGLE SHEETS
    # ============================================================

    @st.cache_data(ttl=300)
    def cargar_datos_gspread():
        """
        Conecta con Google Sheets y devuelve los datos
        de la hoja cuyo GID coincida con GID, junto con la hora de actualización.
        """

        try:
            scopes = [
                "https://www.googleapis.com/auth/spreadsheets.readonly",
                "https://www.googleapis.com/auth/drive.readonly",
            ]

            # Credenciales almacenadas en Streamlit Secrets
            creds_dict = dict(st.secrets["gcp_service_account"])

            credentials = Credentials.from_service_account_info(
                creds_dict,
                scopes=scopes
            )

            # Autenticación
            gc = gspread.authorize(credentials)

            # Abrir archivo
            sh = gc.open_by_key(SHEET_ID)

            # Buscar la hoja por GID
            worksheet = None

            for ws in sh.worksheets():
                if ws.id == GID:
                    worksheet = ws
                    break

            # Si no encuentra el GID, usar la primera hoja
            if worksheet is None:
                worksheet = sh.get_worksheet(0)

            # Obtener todos los valores
            data = worksheet.get_all_values()

            # Convertir a DataFrame
            df = pd.DataFrame(data)

            # Capturar la hora exacta de lectura en Monterrey
            hora_extrac = pd.Timestamp.now(tz="America/Monterrey").strftime("%d/%m/%Y a las %I:%M %p")

            return df, hora_extrac

        except Exception as e:
            st.error(
                f"❌ Error al conectar con Google Sheets: {e}"
            )
            return None


    # ============================================================
    # FUNCIÓN AUXILIAR PARA LEER CELDAS
    # ============================================================

    def obtener_valor(df, fila, columna):
        """
        Devuelve el valor de una celda como texto.
        Si la celda no existe o está vacía, devuelve "".
        """

        try:
            valor = df.iloc[fila, columna]

            if pd.isna(valor):
                return ""

            # Escapar caracteres especiales para HTML
            return escape(str(valor))

        except (IndexError, TypeError):
            return ""


    # ============================================================
    # GENERACIÓN DEL DASHBOARD HTML
    # ============================================================

    def generar_html_dashboard(df):
        """
        Genera el dashboard HTML a partir del DataFrame.
        """

        h = []

        # --------------------------------------------------------
        # ESTILOS CSS
        # --------------------------------------------------------

        h.append("""
    <style>

        .dashboard {
            width: 100%;
            font-family: Arial, sans-serif;
        }

        .titulo-seccion {
            font-size: 20px;
            font-weight: bold;
            margin-top: 8px;
            margin-bottom: 3px;
        }

        .subtitulo {
            font-size: 11px;
            margin-bottom: 6px;
            color: #555;
        }

        .tabla-dashboard {
            width: 100%;
            border-collapse: collapse;
            margin-bottom: 12px;
            table-layout: fixed;
        }

        .tabla-dashboard th {
            background-color: #1f4e78;
            color: white;
            padding: 5px 4px;
            text-align: center;
            font-size: 11px;
            line-height: 1.1;
            border: 1px solid white;
        }

        .tabla-dashboard td {
            border: 1px solid #d0d0d0;
            padding: 4px 3px;
            text-align: center;
            vertical-align: middle;
            line-height: 1.1;
        }

        .dato-label {
            font-size: 10px;
            font-weight: bold;
            margin-bottom: 2px;
            line-height: 1.1;
        }

        .dato-valor {
            font-size: 16px;
            font-weight: bold;
            line-height: 1;
        }

        /* CIERRE = CREMA */
        .cierre .dato-valor {
            background-color: #fce4d6;
            padding: 4px 3px;
            border-radius: 4px;
        }

        /* ARRANQUE = VERDE */
        .arranque .dato-valor {
            background-color: #d9ead3;
            padding: 4px 3px;
            border-radius: 4px;
        }

        .separador {
            height: 5px;
        }

        /* =====================================================
           CIERRE DEL DÍA - TIENDAS
           ===================================================== */
        .tiendas-grid {
            display: grid;
            grid-template-columns: repeat(4, minmax(0, 1fr));
            gap: 12px;
            width: 100%;
            align-items: start;
            margin-bottom: 8px;
        }

        .tiendas-fila-inferior .tienda-card:first-child {
            grid-column: 2;
        }

        .tiendas-fila-inferior .tienda-card:nth-child(2) {
            grid-column: 3;
        }

        .tienda-card {
            min-width: 0;
            font-family: Arial, sans-serif;
        }

        .tienda-titulo {
            background-color: #cfe2f3;
            color: #111;
            font-size: 11px;
            font-weight: bold;
            text-align: center;
            padding: 5px 3px;
            margin-bottom: 2px;
        }

        .tienda-tabla {
            width: 100%;
            border-collapse: collapse;
            table-layout: auto;
        }

        .tienda-tabla td {
            border: none;
            padding: 3px 2px;
            vertical-align: middle;
            line-height: 1.15;
        }

        .tienda-label {
            width: 68%;
            text-align: left;
            font-size: 10px;
            font-weight: bold;
            overflow-wrap: anywhere;
        }

        .tienda-valor {
            width: 32%;
            text-align: center;
            font-size: 12px;
            font-weight: bold;
            background-color: #fce4d6;
            border-radius: 3px;
            white-space: nowrap;
        }

        @media (max-width: 900px) {
            .tiendas-grid {
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 10px;
            }

            .tiendas-fila-inferior .tienda-card:first-child,
            .tiendas-fila-inferior .tienda-card:nth-child(2) {
                grid-column: auto;
            }
        }

        @media (max-width: 520px) {
            .tiendas-grid {
                grid-template-columns: minmax(0, 1fr);
            }
        }

    </style>
    """)

        # ========================================================
        # CIERRE DEL DÍA
        # ========================================================

        t_cierre = obtener_valor(
            df, 0, 0
        ) or "Cierre del Día"

        h.append(
            f'<div class="titulo-seccion">{t_cierre}</div>'
        )

        # --------------------------------------------------------
        # TABLA DE CIERRE
        # --------------------------------------------------------

        h.append("""
        <table class="tabla-dashboard cierre">
                <thead>
                    <tr>
        """)

        columnas_cierre = [0, 3, 6, 9]

        for col in columnas_cierre:
            encabezado = obtener_valor(
                df, 2, col
            )

            h.append(
                f"<th>{encabezado}</th>"
            )

        h.append("""
                    </tr>
                </thead>
                <tbody>
        """)

        # Filas de cierre: 3 a 8
        for r in range(3, 9):

            h.append("<tr>")

            for col in columnas_cierre:

                etiqueta = obtener_valor(
                    df, r, col
                )

                valor = obtener_valor(
                    df, r, col + 1
                )

                h.append(f"""
                    <td>
                        <div class="dato-label">
                            {etiqueta}
                        </div>

                        <div class="dato-valor">
                            {valor}
                        </div>
                    </td>
                """)

            h.append("</tr>")

        h.append("""
                </tbody>
            </table>
        """)

        # ========================================================
        # ESPACIO ENTRE SECCIONES
        # ========================================================

        h.append(
            '<div class="separador"></div>'
        )

        # ========================================================
        # ARRANQUE DEL DÍA
        # ========================================================

        t_arranque = obtener_valor(
            df, 10, 0
        ) or "Arranque del Día"

        subt = obtener_valor(
            df, 11, 3
        )

        h.append(
            f'<div class="titulo-seccion">{t_arranque}</div>'
        )

        if subt:
            h.append(
                f'<div class="subtitulo">{subt}</div>'
            )

        # --------------------------------------------------------
        # TABLA DE ARRANQUE
        # --------------------------------------------------------

        h.append("""
            <table class="tabla-dashboard arranque">
                <thead>
                    <tr>
        """)

        columnas_arranque = [0, 3, 6, 9]

        for col in columnas_arranque:

            encabezado = obtener_valor(
                df, 12, col
            )

            h.append(
                f"<th>{encabezado}</th>"
            )

        h.append("""
                    </tr>
                </thead>
                <tbody>
        """)

        # Filas de arranque: 13 a 17
        for r in range(13, 18):

            h.append("<tr>")

            for col in columnas_arranque:

                etiqueta = obtener_valor(
                    df, r, col
                )

                valor = obtener_valor(
                    df, r, col + 1
                )

                h.append(f"""
                    <td>
                        <div class="dato-label">
                            {etiqueta}
                        </div>

                        <div class="dato-valor">
                            {valor}
                        </div>
                    </td>
                """)

            h.append("</tr>")

        h.append("""
                </tbody>
            </table>
        """)

        # ========================================================
        # CIERRE DEL DÍA - TIENDAS (DESDE LA FILA 20 DE SHEETS)
        # ========================================================

        t_tiendas = obtener_valor(df, 19, 0) or "Cierre del Día Tiendas"
        h.append('<div class="separador"></div>')
        h.append(f'<div class="titulo-seccion">{t_tiendas}</div>')

        def agregar_tarjeta_tienda(fila_encabezado, fila_inicio, fila_fin, col):
            """Agrega una tarjeta de tienda leyendo las celdas de Google Sheets."""
            encabezado = obtener_valor(df, fila_encabezado, col)
            if not encabezado:
                return

            h.append('<div class="tienda-card">')
            h.append(f'<div class="tienda-titulo">{encabezado}</div>')
            h.append('<table class="tienda-tabla"><tbody>')

            for r in range(fila_inicio, fila_fin + 1):
                etiqueta = obtener_valor(df, r, col)
                valor = obtener_valor(df, r, col + 1)

                # No mostrar renglones completamente vacíos.
                if not etiqueta and not valor:
                    continue

                h.append(
                    '<tr>'
                    f'<td class="tienda-label">{etiqueta}</td>'
                    f'<td class="tienda-valor">{valor}</td>'
                    '</tr>'
                )

            h.append('</tbody></table></div>')

        # Primera fila de tarjetas: Escobedo, La Silla, Guadalupe y Santa Fe.
        # Hoja de cálculo: fila 22 (encabezados) y filas 23 a 30 (datos).
        h.append('<div class="tiendas-grid">')
        for col in [0, 3, 6, 9]:
            agregar_tarjeta_tienda(
                fila_encabezado=21,
                fila_inicio=22,
                fila_fin=29,
                col=col,
            )
        h.append('</div>')

        # Segunda fila: Santa Catarina y Puentes, ubicadas al centro como en Sheets.
        # Hoja de cálculo: fila 32 (encabezados) y filas 33 a 40 (datos).
        h.append('<div class="tiendas-grid tiendas-fila-inferior">')
        for col in [3, 6]:
            agregar_tarjeta_tienda(
                fila_encabezado=31,
                fila_inicio=32,
                fila_fin=39,
                col=col,
            )
        h.append('</div>')

        # ========================================================
        # CERRAR CONTENEDOR
        # ========================================================

        h.append("</div>")

        return "".join(h)


    # ============================================================
    # SIDEBAR / CONTROLES
    # ============================================================

    st.sidebar.header("Configuración")

    if st.sidebar.button("🔄 Actualizar Datos Ahora"):

        st.cache_data.clear()
        st.rerun()


    # ============================================================
    # CARGAR INFORMACIÓN
    # ============================================================

    resultado = cargar_datos_gspread()


    # ============================================================
    # RENDERIZAR DASHBOARD
    # ============================================================

    if resultado is not None:

        df_sheets, hora_actualizacion = resultado

        if not df_sheets.empty:

            st.markdown(
                f"**⏱️ Última lectura de datos:** `{hora_actualizacion}`"
            )

            tabla_estilizada = generar_html_dashboard(df_sheets)

            st.html(tabla_estilizada)

        else:

            st.info(
                "ℹ️ La conexión fue exitosa, pero "
                "la hoja de Google Sheets está vacía."
            )

    else:

        st.warning(
            "⚠️ No se pudieron obtener los datos. "
            "Revisa la conexión con Google Sheets y tus "
            "secretos de Streamlit."
        )


def mostrar_reporte_telcel():

    st.subheader("📱 Reporte Telcel - Monterrey")

    # ============================================================
    # DESCARGA AUTOMÁTICA
    # ============================================================

    bytes_automatico, nombre_corto, fecha_actualizacion = (
        obtener_archivo_clarodrive_telcel()
    )

    archivo_a_procesar_telcel = None

    col1, col2 = st.columns([2, 1])

    with col1:
        if bytes_automatico:
            archivo_automatico = io.BytesIO(bytes_automatico)
            st.success(
                f"☁️ **Base de datos (Claro Drive):** {nombre_corto}  \n"
                f"⏱️ **Actualizado:** {fecha_actualizacion}"
            )
            archivo_a_procesar_telcel = archivo_automatico
        else:
            st.warning(
                "⚠️ No se pudo conectar con Claro Drive "
                "o la carpeta está vacía."
            )

    with col2:
        usar_manual = st.checkbox(
            "Subir archivo manualmente",
            value=False if bytes_automatico else True,
            key="telcel_subir_manual"
        )

    if usar_manual:
        archivo_a_procesar_telcel = st.file_uploader(
            "Arrastra aquí tu archivo de Excel (Telcel)",
            type=["xlsx", "xls"],
            key="telcel_uploader"
        )

    # ============================================================
    # SI NO HAY ARCHIVO
    # ============================================================

    if not archivo_a_procesar_telcel:

        st.info("Esperando archivo de Telcel...")

        return

    # ============================================================
    # CARGAR ARCHIVO
    # ============================================================

    try:
        df_telcel = cargar_datos_telcel(archivo_a_procesar_telcel)
        historico_asesores = cargar_historico_asesores_telcel()
    except Exception as e:
        st.error(f"❌ Error al leer el archivo de Telcel: {e}")
        return

    # ============================================================
    # LIMPIEZA BÁSICA
    # ============================================================

    df_telcel.columns = df_telcel.columns.str.strip()

    if "NOM_ESTRATEGIA" in df_telcel.columns:
        df_telcel["NOM_ESTRATEGIA"] = (
            df_telcel["NOM_ESTRATEGIA"].astype(str).str.strip()
        )

    if "FECHA_POSTEO" in df_telcel.columns:
        df_telcel["FECHA_POSTEO"] = pd.to_datetime(
            df_telcel["FECHA_POSTEO"], errors="coerce"
        )

    # ============================================================
    # FILTROS LATERALES
    # ============================================================

    st.sidebar.divider()
    st.sidebar.header("🎛️ Filtros Telcel")

    if historico_asesores is None:
        st.sidebar.warning(
            "⚠️ No se encontró 'Nuevo Directorio Telcel.xlsx' en el repositorio. Usando plantilla de respaldo."
        )

    tipo_vista = st.sidebar.selectbox(
        "👁️ Selecciona la Vista:",
        options=["CACs", "COPEs"],
        index=0,
        key="telcel_tipo_vista",
        help="Elige si deseas ver el reporte por CACs o agrupado por COPEs (CT)."
    )

    areas_telcel = ["MONTERREY 1", "MONTERREY 2", "MONTERREY 3"]
    areas_seleccionadas = st.sidebar.multiselect(
        "🏢 Áreas a visualizar:",
        options=areas_telcel,
        default=["MONTERREY 2"],
        key="telcel_areas"
    )

    if not areas_seleccionadas:
        st.warning("⚠️ Selecciona al menos un área.")
        return

    # ============================================================
    # FILTRO DE FECHAS (FECHA_CAPTURA O MES_CAPTURA)
    # ============================================================

    fecha_hoy = datetime.datetime.now()
    anio_seleccionado = fecha_hoy.year
    mes_seleccionado = fecha_hoy.month

    if "FECHA_CAPTURA" in df_telcel.columns:
        df_telcel["FECHA_CAPTURA"] = pd.to_datetime(
            df_telcel["FECHA_CAPTURA"], errors="coerce"
        )
        anios_disponibles = sorted(
            df_telcel["FECHA_CAPTURA"].dt.year.dropna().unique().astype(int).tolist(),
            reverse=True
        )

        if anios_disponibles:
            anio_pred = fecha_hoy.year if fecha_hoy.year in anios_disponibles else anios_disponibles[0]
            anio_seleccionado = st.sidebar.selectbox(
                "📆 Año de Captura:",
                options=anios_disponibles,
                index=anios_disponibles.index(anio_pred),
                key="telcel_anio"
            )

            df_temp_anio = df_telcel[df_telcel["FECHA_CAPTURA"].dt.year == anio_seleccionado]
            meses_disponibles = sorted(
                df_temp_anio["FECHA_CAPTURA"].dt.month.dropna().unique().astype(int).tolist(),
                reverse=True
            )

            if meses_disponibles:
                mes_pred = (
                    fecha_hoy.month
                    if (anio_seleccionado == fecha_hoy.year and fecha_hoy.month in meses_disponibles)
                    else meses_disponibles[0]
                )
                mes_seleccionado = st.sidebar.selectbox(
                    "📅 Mes de Captura:",
                    options=meses_disponibles,
                    index=meses_disponibles.index(mes_pred),
                    key="telcel_mes"
                )
                df_filtrado_t = df_telcel[
                    (df_telcel["FECHA_CAPTURA"].dt.year == anio_seleccionado) &
                    (df_telcel["FECHA_CAPTURA"].dt.month == mes_seleccionado)
                ].copy()
            else:
                st.warning(f"No hay meses disponibles para el año {anio_seleccionado}.")
                df_filtrado_t = df_telcel.copy()
        else:
            st.warning("No se encontraron fechas válidas en FECHA_CAPTURA.")
            df_filtrado_t = df_telcel.copy()

    elif "MES_CAPTURA" in df_telcel.columns:
        df_telcel["MES_CAPTURA"] = pd.to_datetime(
            df_telcel["MES_CAPTURA"], errors="coerce"
        )
        meses_disponibles = sorted(
            df_telcel["MES_CAPTURA"].dt.month.dropna().unique().astype(int).tolist(),
            reverse=True
        )
        if meses_disponibles:
            mes_pred = fecha_hoy.month if fecha_hoy.month in meses_disponibles else meses_disponibles[0]
            mes_seleccionado = st.sidebar.selectbox(
                "📅 Mes de Captura:",
                options=meses_disponibles,
                index=meses_disponibles.index(mes_pred),
                key="telcel_mes_num"
            )
            df_filtrado_t = df_telcel[
                df_telcel["MES_CAPTURA"].dt.month == mes_seleccionado
            ].copy()
        else:
            df_filtrado_t = df_telcel.copy()
    else:
        st.error("No se encontró 'FECHA_CAPTURA' ni 'MES_CAPTURA'. Verifica el archivo.")
        df_filtrado_t = df_telcel.copy()

    st.caption(
        f"Filtros activos → Vista: **{tipo_vista}** | "
        f"Periodo: **{mes_seleccionado:02d}/{anio_seleccionado}** | "
        f"Áreas: **{', '.join(areas_seleccionadas)}**"
    )

    # ============================================================
    # VISTA 1: CACs
    # ============================================================
    if tipo_vista == "CACs":
        if "NOM_ESTRATEGIA" not in df_filtrado_t.columns:
            st.error("❌ La columna 'NOM_ESTRATEGIA' no existe en el archivo.")
            return

        resumen_cacs = (
            df_filtrado_t.groupby("NOM_ESTRATEGIA")
            .size()
            .reset_index(name="Avance Mes")
        )

        ranking_areas = []

        for area in areas_seleccionadas:
            cacs_area = estructura_cac.get(area, [])
            if not cacs_area:
                st.warning(f"⚠️ No hay CAC configurados para {area}.")
                continue

            datos_area = []
            total_avance = total_asesores = total_meta = total_instaladas = 0

            for cac in cacs_area:
                avance_fila = resumen_cacs[resumen_cacs["NOM_ESTRATEGIA"] == cac]
                avance = int(avance_fila["Avance Mes"].iloc[0]) if not avance_fila.empty else 0

                asesores, meta = obtener_asesores_y_meta_telcel(
                    cac,
                    anio_seleccionado,
                    mes_seleccionado,
                    historico_asesores,
                    catalogo_asesores_mty
                )
                porcentaje = (avance / meta * 100) if meta > 0 else 0

                df_cac = df_filtrado_t[df_filtrado_t["NOM_ESTRATEGIA"] == cac]
                instaladas = 0
                if "FECHA_POSTEO" in df_cac.columns:
                    instaladas = len(df_cac[
                        (df_cac["FECHA_POSTEO"].dt.year == anio_seleccionado) &
                        (df_cac["FECHA_POSTEO"].dt.month == mes_seleccionado)
                    ])

                efectividad = (instaladas / avance * 100) if avance > 0 else 0

                datos_area.append({
                    "Area/CAC": nombres_simples_mty.get(cac, cac),
                    "Avance Mes": avance,
                    "Asesores": asesores,
                    "Meta": meta,
                    "Avance": porcentaje,
                    "Instaladas": instaladas,
                    "Efectividad": efectividad
                })

                total_avance += avance
                total_asesores += asesores
                total_meta += meta
                total_instaladas += instaladas

            total_porcentaje = (total_avance / total_meta * 100) if total_meta > 0 else 0
            total_efectividad = (total_instaladas / total_avance * 100) if total_avance > 0 else 0

            ranking_areas.append({"Área": area, "Cumplimiento %": total_porcentaje})

            datos_area.insert(0, {
                "Area/CAC": f"[-] {area} (TOTAL)",
                "Avance Mes": total_avance,
                "Asesores": total_asesores,
                "Meta": total_meta,
                "Avance": total_porcentaje,
                "Instaladas": total_instaladas,
                "Efectividad": total_efectividad
            })

            df_area_final = pd.DataFrame(datos_area)

            st.markdown("---")
            st.subheader(f"📊 {area}")

            altura_tabla = (len(df_area_final) + 1) * 35 + 3
            st.dataframe(
                df_area_final.style.map(colorear_semaforo, subset=["Avance"]),
                width="content",
                hide_index=True,
                height=altura_tabla,
                column_config={
                    "Avance": st.column_config.ProgressColumn("Avance", format="%.0f%%", min_value=0, max_value=100),
                    "Efectividad": st.column_config.ProgressColumn("Efectividad", format="%.0f%%", min_value=0, max_value=100)
                }
            )

            df_detalle_area = df_filtrado_t[df_filtrado_t["NOM_ESTRATEGIA"].isin(cacs_area)].copy()
            generar_boton_descarga_telcel(
                df_detalle_area,
                f"Detalle_{area.replace(' ', '_')}",
                f"btn_descarga_{area.replace(' ', '_').lower()}"
            )

        if len(ranking_areas) > 1:
            st.divider()
            st.subheader("📊 Ranking de Cumplimiento")
            st.bar_chart(
                pd.DataFrame(ranking_areas)
                .sort_values(by="Cumplimiento %", ascending=False)
                .set_index("Área")["Cumplimiento %"]
            )

    # ============================================================
    # VISTA 2: COPEs (FILTRADA POR SUBCANAL CAC)
    # ============================================================
    elif tipo_vista == "COPEs":
        if "CT" not in df_filtrado_t.columns:
            st.error("❌ La columna 'CT' no se encontró en la base de datos.")
            return

        if "TELCEL_SUBCANAL" in df_filtrado_t.columns:
            df_copes_filtrado = df_filtrado_t[
                df_filtrado_t["TELCEL_SUBCANAL"].astype(str).str.strip().str.upper() == "CAC"
            ].copy()
        else:
            st.warning("⚠️ No se encontró la columna 'TELCEL_SUBCANAL' para filtrar. Se mostrarán todos los subcanales.")
            df_copes_filtrado = df_filtrado_t.copy()

        resumen_copes = df_copes_filtrado.groupby("CT").size().reset_index(name="Venta Mes")

        for area in areas_seleccionadas:
            copes = estructura_cope_mty.get(area, [])
            st.markdown("---")
            st.subheader(f"🏢 {area} — COPEs (Subcanal CAC)")

            datos_cope_area = []
            total_venta_area = 0
            total_instaladas_area = 0

            for ct in copes:
                venta_fila = resumen_copes[resumen_copes["CT"] == ct]
                venta = int(venta_fila["Venta Mes"].iloc[0]) if not venta_fila.empty else 0

                df_ct = df_copes_filtrado[df_copes_filtrado["CT"] == ct]
                instaladas = 0
                if "FECHA_POSTEO" in df_ct.columns:
                    instaladas = len(df_ct[
                        (df_ct["FECHA_POSTEO"].dt.year == anio_seleccionado) &
                        (df_ct["FECHA_POSTEO"].dt.month == mes_seleccionado)
                    ])

                efectividad = (instaladas / venta * 100) if venta > 0 else 0
                datos_cope_area.append({
                    "Etiquetas de fila": ct,
                    "Venta Mes": venta,
                    "Instaladas": instaladas,
                    "Efectividad": efectividad
                })

                total_venta_area += venta
                total_instaladas_area += instaladas

            if datos_cope_area:
                total_efectividad_area = (total_instaladas_area / total_venta_area * 100) if total_venta_area > 0 else 0
                df_copes_area = pd.DataFrame(datos_cope_area)

                fila_total = pd.DataFrame([{
                    "Etiquetas de fila": "Total general",
                    "Venta Mes": total_venta_area,
                    "Instaladas": total_instaladas_area,
                    "Efectividad": total_efectividad_area
                }])
                df_copes_area = pd.concat([df_copes_area, fila_total], ignore_index=True)

                altura_tabla = (len(df_copes_area) + 1) * 35 + 3
                st.dataframe(
                    df_copes_area.style.map(colorear_semaforo, subset=["Efectividad"]),
                    width="content",
                    hide_index=True,
                    height=altura_tabla,
                    column_config={
                        "Efectividad": st.column_config.ProgressColumn("Efectividad", format="%.0f%%", min_value=0, max_value=100)
                    }
                )

                df_detalle_cope_area = df_copes_filtrado[df_copes_filtrado["CT"].isin(copes)].copy()
                generar_boton_descarga_telcel(
                    df_detalle_cope_area,
                    f"Detalle_COPE_{area.replace(' ', '_')}",
                    f"btn_descarga_cope_{area.replace(' ', '_').lower()}"
                )
            else:
                st.info(f"No hay registros de COPEs (CAC) para {area}.")
    # ============================================================
    # FUNCIÓN PARA GENERAR TABLA DE CADA ÁREA
    # ============================================================

    def generar_tabla_area_telcel(area):

        cacs_area = estructura_cac.get(
            area,
            []
        )

        if not cacs_area:

            st.warning(
                f"⚠️ No hay CAC configurados para {area}."
            )

            return

        # --------------------------------------------------------
        # FILTRAR SOLO CAC DEL ÁREA
        # --------------------------------------------------------

        df_area = df_filtrado_t[
            df_filtrado_t["NOM_ESTRATEGIA"].isin(cacs_area)
        ].copy()

        # --------------------------------------------------------
        # RESUMEN
        # --------------------------------------------------------

        resumen_cacs = (
            df_area
            .groupby("NOM_ESTRATEGIA")
            .size()
            .reset_index(name="Avance Mes")
        )

        datos_area = []

        total_avance = 0
        total_asesores = 0
        total_meta = 0

        # --------------------------------------------------------
        # GENERAR CADA CAC
        # --------------------------------------------------------

        for cac in cacs_area:

            avance_fila = resumen_cacs[
                resumen_cacs["NOM_ESTRATEGIA"] == cac
            ]

            if not avance_fila.empty:

                avance = int(
                    avance_fila["Avance Mes"].iloc[0]
                )

            else:

                avance = 0

            asesores = catalogo_asesores_mty.get(
                cac,
                0
            )

            meta = asesores * 2

            porcentaje = (
                avance / meta
                if meta > 0
                else 0
            )

            nombre_mostrar = nombres_simples_mty.get(
                cac,
                cac
            )

            datos_area.append({

                "Area/CAC":
                    nombre_mostrar,

                "Avance Mes":
                    avance,

                "Asesores":
                    asesores,

                "Meta":
                    meta,

                "Avance":
                    porcentaje
            })

            total_avance += avance
            total_asesores += asesores
            total_meta += meta

        # --------------------------------------------------------
        # PORCENTAJE TOTAL DEL ÁREA
        # --------------------------------------------------------

        total_porcentaje = (
            total_avance / total_meta
            if total_meta > 0
            else 0
        )

        # --------------------------------------------------------
        # INSERTAR TOTAL AL PRINCIPIO
        # --------------------------------------------------------

        datos_area.insert(
            0,
            {
                "Area/CAC":
                    f"[-] {area} (TOTAL)",

                "Avance Mes":
                    total_avance,

                "Asesores":
                    total_asesores,

                "Meta":
                    total_meta,

                "Avance":
                    total_porcentaje
            }
        )

        # --------------------------------------------------------
        # DATAFRAME FINAL
        # --------------------------------------------------------

        df_area_final = pd.DataFrame(
            datos_area
        )

        # --------------------------------------------------------
        # TÍTULO DEL ÁREA
        # --------------------------------------------------------

        st.markdown("---")

        st.subheader(
            f"📊 {area}"
        )

        # --------------------------------------------------------
        # TABLA
        # --------------------------------------------------------

        altura_tabla = (
            (len(df_area_final) + 1) * 35 + 3
        )

        st.dataframe(

            df_area_final.style
            .format({
                "Avance": "{:.0%}"
            })
            .map(
                colorear_semaforo,
                subset=["Avance"]
            ),

            width="content",

            hide_index=True,

            height=altura_tabla,

            column_config={

                "Avance": st.column_config.ProgressColumn(

                    "Avance",

                    help="Cumplimiento de la meta",

                    format="%.2f",

                    min_value=0,

                    max_value=1
                )
            }
        )

        # --------------------------------------------------------
        # DETALLE DE DESCARGA
        # --------------------------------------------------------

        df_detalle_area = df_filtrado_t[
            df_filtrado_t["NOM_ESTRATEGIA"].isin(
                cacs_area
            )
        ].copy()

        generar_boton_descarga_telcel(

            df_detalle_area,

            f"Detalle_{area.replace(' ', '_')}",

            f"btn_descarga_{area.replace(' ', '_').lower()}"
        )

    # ============================================================
    # MOSTRAR ÁREAS SELECCIONADAS
    # ============================================================

    for area in areas_seleccionadas:

        generar_tabla_area_telcel(
            area
        )

        # 2. FUNCIÓN DE EXTRACCIÓN CON ANTI-BLOQUEO
        
@st.cache_data(ttl=3600, show_spinner=False)  
def obtener_base_fielders_clarodrive():
    # Simulamos ser un navegador (Headers) para evitar rechazos de Clarodrive
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36'}
    url = "https://i0000.clarodrive.com/s/9LdJSbwx9yBC5mi/download"

    res = requests.get(url, headers=headers)
    res.raise_for_status()

    # Manejo dinámico de ZIP o Excel directo
    try:
        with zipfile.ZipFile(io.BytesIO(res.content)) as z:
            archivos_xlsx = [f for f in z.infolist() if f.filename.lower().endswith('.xlsx')]
            if archivos_xlsx:
                archivos_xlsx.sort(key=lambda x: x.date_time)
                with z.open(archivos_xlsx[-1]) as f:
                    contenido_excel = f.read()
            else:
                contenido_excel = res.content
    except zipfile.BadZipFile:
        contenido_excel = res.content

    # Leemos fila 3 (header=2) y estrictamente las columnas P y Y
    df_ext = pd.read_excel(
        io.BytesIO(contenido_excel), 
        sheet_name='Detalle1', 
        header=2, 
        usecols="P,Y" 
    )
    # Renombramos a la fuerza para ignorar errores
    df_ext.columns = ['osalta', 'NOM_ESTRATEGIA']
    return df_ext
    
def mostrar_tablero_bolsas():

    # ---------------------------------------------------------
    # 🎨 ESTILOS CORPORATIVOS (OCULTAR ICONOS DE STREAMLIT/GITHUB)
    # ---------------------------------------------------------
    ocultar_iconos = """
    <style>
    /* 1. Ocultar pie de página (marca de agua de Streamlit) */
    footer {
        display: none !important;
    }

    /* 2. Ocultar el espacio en blanco que deja el encabezado al desaparecer */
    .stApp > header {
        background-color: transparent !important;
    }
    </style>
    """
    st.markdown(ocultar_iconos, unsafe_allow_html=True)

    # ---------------------------------------------------------
    # 🎛️ FILTROS LATERALES DEL TABLERO
    # ---------------------------------------------------------
    st.sidebar.header("🎛️ Filtros del Tablero Bolsas")
    st.sidebar.caption("Por defecto: Monterrey 2")

    region_seleccionada = st.sidebar.selectbox(
        "📍 Región:",
        ["Monterrey", "Tamaulipas"],
        index=0,
        key="tablero_region"
    )
    # ---------------------------------------------------------

    # --- INYECCIÓN DE CSS PARA COMPACTAR, ESCALAR Y HACER RESPONSIVAS LAS TABLAS ---
    st.markdown("""
        <style>
            /* 💻 ESTILOS GENERALES */
            [data-testid="stTable"] { 
                width: max-content !important; 
                max-width: 100%; 
                overflow-x: auto; 
                font-size: 85% !important;
                color: black !important;
            }
            [data-testid="stTable"] table { width: auto !important; }

            /* 👇 SOLO centrar los encabezados superiores (Columnas) */
            [data-testid="stTable"] thead th {
                text-align: center !important;
                vertical-align: middle !important;
            }

            /* 👇 Mantener a la izquierda la columna de CTs (Índices) */
            [data-testid="stTable"] tbody th {
                text-align: left !important;
            }

            [data-testid="stTable"] th, [data-testid="stTable"] td {
                white-space: nowrap !important;
                padding: 5px 10px !important;
                color: black !important;
            }

            /* 📱 ESTILOS PARA CELULARES */
            @media (max-width: 768px) {
                [data-testid="stTable"] th, [data-testid="stTable"] td {
                    font-size: 10px !important; 
                    padding: 4px 6px !important;
                    color: black !important;
                }
            }
        </style>
    """, unsafe_allow_html=True)

    # ---------------------------------------------------------
    # ☁️ LÓGICA DE DETECCIÓN AUTOMÁTICA (CLARO DRIVE)
    # ---------------------------------------------------------
    def obtener_archivo_clarodrive():
        # Truco de ClaroDrive: Agregamos /download a tu liga para bajar la carpeta
        url_carpeta = "https://i0000.clarodrive.com/s/KRrAxbKcriJiwcK"
        url_descarga = url_carpeta.rstrip('/') + '/download'

        try:
            respuesta = requests.get(url_descarga, timeout=15)
            if respuesta.status_code == 200:
                # Leemos el archivo ZIP directamente en la memoria del servidor
                with zipfile.ZipFile(io.BytesIO(respuesta.content)) as archivo_zip:
                    # Buscamos todos los archivos Excel (ignorando los temporales que empiezan con ~)
                    excel_infos = [info for info in archivo_zip.infolist() if info.filename.endswith('.xlsx') and not info.filename.startswith('~')]

                    if excel_infos:
                        # Si hay varios, tomamos el más reciente por fecha de modificación
                        excel_reciente = max(excel_infos, key=lambda x: x.date_time)

                        # Lo extraemos a la memoria
                        archivo_bytes = io.BytesIO(archivo_zip.read(excel_reciente.filename))

                        # =========================================================
                        # 🕒 AJUSTE DE ZONA HORARIA (UTC A CENTRO DE MÉXICO)
                        # =========================================================
                        fecha_tupla = excel_reciente.date_time 

                        # 1. Convertimos la tupla del ZIP a un formato de fecha manipulable
                        fecha_utc = datetime.datetime(
                            year=fecha_tupla[0], month=fecha_tupla[1], day=fecha_tupla[2],
                            hour=fecha_tupla[3], minute=fecha_tupla[4], second=fecha_tupla[5]
                        )

                        # 2. Le restamos 6 horas (Diferencia de México respecto a UTC)
                        fecha_mexico = fecha_utc - datetime.timedelta(hours=6)

                        # 3. Lo convertimos al texto final
                        fecha_str = fecha_mexico.strftime('%d/%m/%Y %H:%M:%S')
                        # =========================================================

                        return archivo_bytes, excel_reciente.filename, fecha_str
        except Exception:
            pass # Si falla el internet del servidor o la liga, no rompe el programa

        return None, None, None

    archivo_automatico, nombre_corto, fecha_actualizacion = obtener_archivo_clarodrive()
    archivo_a_procesar = None

    col1, col2 = st.columns([2, 1])
    with col1:
        if archivo_automatico:
            st.success(f"☁️ **Base de datos (Sharepoint):** {nombre_corto}  \n⏱️ **Actualizado:** {fecha_actualizacion}")
            archivo_a_procesar = archivo_automatico
        else:
            st.warning("⚠️ No se pudo conectar con Claro Drive o la carpeta está vacía.")

    with col2:
        # Si Claro Drive falla, habilitamos la subida manual como "Plan B"
        usar_manual = st.checkbox("Subir archivo manualmente", value=False if archivo_automatico else True)

    if usar_manual:
        archivo_a_procesar = st.file_uploader("Arrastra aquí tu archivo de Excel", type=['xlsx'])
    
    st.divider ()
    
    # ---------------------------------------------------------
    # PROCESAMIENTO GENERAL
    # ---------------------------------------------------------
    if archivo_a_procesar is not None:
        datos_listos = False
        with st.spinner(f"⏳ Estructurando datos para {region_seleccionada}..."):
            try:
                df = pd.read_excel(archivo_a_procesar, sheet_name='Detalle')
                df.columns = df.columns.str.strip()

                # Limpieza Básica
                columnas_clave = ['ULTIMOS_6_MESES', 'ESTATUS_AGR_N2', 'ESTATUS_AGR_N1', 'ETAPA_OS', 'PORTABILIDAD', 'TIPO_MOVIMIENTO', 'ESTATUS_OS']
                for col in columnas_clave:
                    if col in df.columns:
                        df[col] = df[col].astype(str).str.strip().str.upper()

                # 🧹 1. FILTRO DE ESTATUS: Conservar solo PENDIENTES
                if 'ESTATUS_OS' in df.columns:
                    df = df[df['ESTATUS_OS'] == 'PENDIENTE']

                # 🧹 2. FILTRO DE CT Y "PASES VIP" PARA BLANCOS
                if 'CT' in df.columns:
                    df = df[df['CT'].astype(str).str.upper() != 'CT TULANCINGO']

                    es_ct_vacio = df['CT'].isna() | (df['CT'].astype(str).str.strip() == '')

                    estatus_n2 = df['ESTATUS_AGR_N2'].astype(str).str.upper()
                    pase_vip = estatus_n2.str.contains('4 EN VALIDACION') | estatus_n2.str.contains('6. PENDIENTE')

                    df = df[~es_ct_vacio | (es_ct_vacio & pase_vip)]

                    df['CT'] = df['CT'].fillna('SIN CT')
                    df.loc[df['CT'].astype(str).str.strip() == '', 'CT'] = 'SIN CT'

                # =========================================================
                # 🗺️ LÓGICA DE RUTEO POR REGIÓN
                # =========================================================
                if region_seleccionada == "Monterrey":
                    diccionario_ct_area = {
                        "CT SANTA FE [MTY]": "MONTERREY 2", "CT UNIVERSIDAD (NL)": "MONTERREY 2", "CT LA SILLA": "MONTERREY 2",
                        "CT PUENTES": "MONTERREY 2", "CT SANTA CATARINA": "MONTERREY 2",
                        "CT REVOLUCION": "MONTERREY 1", "CT LINCOLN": "MONTERREY 1", "CT SAN PEDRO [NL]": "MONTERREY 1",
                        "CT COLON (MTY)": "MONTERREY 1", "CT GONZALITOS": "MONTERREY 1",
                        "CT GENERAL ESCOBEDO (BRISAS)": "MONTERREY 3", "CT CADEREYTA": "MONTERREY 3",
                        "CT MONTEMORELOS": "MONTERREY 3", "CT APODACA": "MONTERREY 3", "CT LINARES": "MONTERREY 3"
                    }
                    df['AREA_CORREGIDA'] = df['CT'].map(diccionario_ct_area).fillna(df.get('AREA', "ÁREA NO DEFINIDA"))
                    df = df[df['AREA_CORREGIDA'].isin(["MONTERREY 1", "MONTERREY 2", "MONTERREY 3"])]

                elif region_seleccionada == "Tamaulipas":
                    df['AREA_TEMP'] = df.get('AREA', '').astype(str).str.strip().str.upper()
                    diccionario_tam = {
                        "MATAMOROS": "MATAMOROS-REYNOSA",
                        "REYNOSA": "MATAMOROS-REYNOSA",
                        "CD VICTORIA": "CIUDAD VICTORIA",
                        "CD. VICTORIA": "CIUDAD VICTORIA",
                        "VICTORIA": "CIUDAD VICTORIA"
                    }
                    df['AREA_CORREGIDA'] = df['AREA_TEMP'].map(diccionario_tam).fillna(df['AREA_TEMP'])
                    df = df[df['AREA_CORREGIDA'].isin(["CIUDAD VICTORIA", "NUEVO LAREDO", "MATAMOROS-REYNOSA", "TAMPICO"])]
                # =========================================================

                # Rangos
                if 'DIL2' in df.columns:
                    df['DIL2'] = pd.to_numeric(df['DIL2'], errors='coerce')
                    cortes = [-float('inf'), 2, 5, 10, 20, 50, 100, float('inf')]
                    etiquetas = ['0 A 2', '3 A 5', '6 A 10', '11 A 20', '21 A 50', '51 A 100', '> 100']
                    df['Rango x Dil'] = pd.cut(df['DIL2'], bins=cortes, labels=etiquetas).astype(str).replace('nan', 'Sin Rango')

                datos_listos = True
            except Exception as e:
                st.error(f"Error al procesar los datos: {e}")
                st.stop()

        if datos_listos:
            orden_columnas = ['0 A 2', '3 A 5', '6 A 10', '11 A 20', '21 A 50', '51 A 100', '> 100', 'Sin Rango', 'Total']

            # =========================================================================
            # 🏗️ DICCIONARIO MAESTRO EXTRACTO DE 'Relacion MTY.xlsx' (242 RUTAS)
            # =========================================================================
            diccionario_tiendas = {
                '95L': 'CAT GES', 'AAB': 'CAT ALL', 'ACE': 'CAT GPE', 'AFO': 'CAT BRI', 
                'AIG': 'CAT SCA', 'AKA': 'CAT LIN', 'ALL': 'CAT ALL', 'AMB': 'CAT STD', 
                'ANA': 'CAT PUN', 'AOQ': 'CAT STD', 'APO': 'CAT STD', 'AUU': 'CAT BRI', 
                'BDA': 'CAT GES', 'BES': 'CAT GES', 'BIT': 'CAT CAD', 'BKL': 'CAT ECE', 
                'BLN': 'CAT SFE', 'BLX': 'CAT LIN', 'BQN': 'CAT BRI', 'BQS': 'CAT CAD', 
                'BRI': 'CAT BRI', 'BSD': 'CAT STD', 'CAD': 'CAT CAD', 'CAR': 'CAT CUA', 
                'CBT': 'CAT VVE', 'CEX': 'CAT GPE', 'CGL': 'CAT MOM', 'CHN': 'CAT CAD', 
                'CIE': 'CAT STD', 'CMT': 'CAT SCA', 'CPI': 'CAT GES', 'CPQ': 'CAT VAE', 
                'CRB': 'CAT SFE', 'CRV': 'CAT SCA', 'CTB': 'CAT GES', 'CUA': 'CAT CUA', 
                'CVY': 'CAT SCA', 'DAG': 'CAT BRI', 'DEC': 'CAT PUN', 'DGA': 'CAT BRI', 
                'DOT': 'CAT GZL', 'DRG': 'CAT BRI', 'DRL': 'CAT BRI', 'DRS': 'CAT LAS', 
                'DUL': 'CAT STD', 'EAS': 'CAT PUN', 'EBD': 'CAT GES', 'ECA': 'CAT STD', 
                'ECE': 'CAT ECE', 'ELB': 'CAT ECE', 'EOW': 'CAT SCA', 'ESM': 'CAT VVE', 
                'ETD': 'CAT CAD', 'ETV': 'CAT BRI', 'EVO': 'CAT LAS', 'EZL': 'CAT BRI', 
                'FAL': 'CAT VVE', 'FOY': 'CAT VVE', 'FRL': 'CAT VVE', 'FTR': 'CAT CON', 
                'GAL': 'CAT LIN', 'GBR': 'CAT CAD', 'GDX': 'CAT BRI', 'GDY': 'CAT BRI', 
                'GEE': 'CAT BRI', 'GES': 'CAT GES', 'GID': 'CAT BRI', 'GPE': 'CAT GPE', 
                'GTE': 'CAT MOM', 'GZU': 'CAT STD', 'HCC': 'CAT PUN', 'HCE': 'CAT STD', 
                'HHS': 'CAT LIN', 'HIA': 'CAT STD', 'HKM': 'CAT STD', 'HLR': 'CAT CAD', 
                'HOD': 'CAT ALL', 'HOT': 'CAT PUN', 'HSJ': 'CAT STD', 'IDV': 'CAT SFE', 
                'IMX': 'CAT CAD', 'INA': 'CAT STD', 'INC': 'CAT BRI', 'INM': 'CAT STD', 
                'INP': 'CAT GZL', 'IOS': 'CAT CAD', 'ISO': 'CAT STD', 'IST': 'CAT STD', 
                'ITE': 'CAT STD', 'JDS': 'CAT LAS', 'JOY': 'CAT GPE', 'LAE': 'CAT PUN', 
                'LAP': 'CAT BRI', 'LAS': 'CAT LAS', 'LBN': 'CAT GZL', 'LDE': 'CAT STD', 
                'LEB': 'CAT STD', 'LEO': 'CAT VVE', 'LFA': 'CAT GZL', 'LFQ': 'CAT GPE', 
                'LFS': 'CAT STD', 'LIN': 'CAT LIN', 'LJM': 'CAT BRI', 'LLB': 'CAT VVE', 
                'LMD': 'CAT CAD', 'LNE': 'CAT ECE', 'LNO': 'CAT STD', 'LNP': 'CAT CAD', 
                'LOP': 'CAT GES', 'LRO': 'CAT STD', 'LSC': 'CAT SCA', 'LVM': 'CAT BRI', 
                'LVZ': 'CAT ECE', 'LYX': 'CAT GES', 'LZI': 'CAT ALL', 'MAY': 'CAT CON', 
                'MER': 'CAT STD', 'MHK': 'CAT GZL', 'MIT': 'CAT GZL', 'MJS': 'CAT STD', 
                'MLE': 'CAT ECE', 'MLU': 'CAT SCA', 'MOM': 'CAT MOM', 'MQU': 'CAT STD', 
                'MRI': 'CAT STD', 'MRL': 'CAT PUN', 'MSF': 'CAT LAS', 'MSH': 'CAT STD', 
                'MSK': 'CAT SCA', 'MTB': 'CAT CAD', 'MUF': 'CAT STD', 'NAL': 'CAT CUA', 
                'NEK': 'CAT SCA', 'NNA': 'CAT STD', 'NRP': 'CAT VAE', 'NRS': 'CAT STD', 
                'NRT': 'CAT VVE', 'NSM': 'CAT SFE', 'NSY': 'CAT CAD', 'NVG': 'CAT VVE', 
                'NVZ': 'CAT VVE', 'OBI': 'CAT GZL', 'OGW': 'CAT CON', 'OIC': 'CAT CAD', 
                'OIL': 'CAT VAE', 'ONO': 'CAT GPE', 'OOE': 'CAT VAE', 'ORN': 'CAT SCA', 
                'ORQ': 'CAT GPE', 'OSJ': 'CAT CAD', 'OSY': 'CAT VAE', 'PBV': 'CAT STD', 
                'PEV': 'CAT BRI', 'PFS': 'CAT GES', 'PGI': 'CAT BRI', 'PGX': 'CAT BRI', 
                'PMD': 'CAT PUN', 'PMK': 'CAT STD', 'PNQ': 'CAT STD', 'PPD': 'CAT STD', 
                'PPQ': 'CAT STD', 'PPU': 'CAT GES', 'PQD': 'CAT LIN', 'PQG': 'CAT SCA', 
                'PQO': 'CAT STD', 'PQP': 'CAT SCA', 'PQX': 'CAT STD', 'PQZ': 'CAT STD', 
                'PSL': 'CAT GES', 'PSQ': 'CAT STD', 'PUF': 'CAT GES', 'PUN': 'CAT PUN', 
                'PVN': 'CAT GES', 'PVV': 'CAT SCA', 'PWR': 'CAT SCA', 'PXS': 'CAT BRI', 
                'PXZ': 'CAT GES', 'RBT': 'CAT BRI', 'RCI': 'CAT BRI', 'RCK': 'CAT VVE', 
                'RCU': 'CAT VVE', 'RDH': 'CAT PUN', 'RGJ': 'CAT BRI', 'RLO': 'CAT VVE', 
                'RMS': 'CAT SFE', 'RNJ': 'CAT STD', 'ROB': 'CAT VVE', 'RPG': 'CAT BRI', 
                'RVA': 'CAT BRI', 'SAS': 'CAT VAE', 'SBR': 'CAT VVE', 'SCA': 'CAT SCA', 
                'SCZ': 'CAT LAS', 'SDS': 'CAT STD', 'SFE': 'CAT SFE', 'SGE': 'CAT VAE', 
                'SGL': 'CAT SCA', 'SII': 'CAT VAE', 'SJM': 'CAT GZL', 'SNP': 'CAT VAE', 
                'SPW': 'CAT VAE', 'SRF': 'CAT SFE', 'SSF': 'CAT CAD', 'STD': 'CAT PUN', 
                'SVI': 'CAT STD', 'SWW': 'CAT PUN', 'TEC': 'CAT BRI', 'TOO': 'CAT VVE', 
                'TPK': 'CAT STD', 'UBR': 'CAT VVE', 'UDE': 'CAT CAD', 'UGN': 'CAT GZL', 
                'UHK': 'CAT GZL', 'UID': 'CAT VVE', 'UMO': 'CAT VVE', 'UOL': 'CAT ECE', 
                'UPE': 'CAT VVE', 'UPI': 'CAT LAS', 'URK': 'CAT ECE', 'VAF': 'CAT SCA', 
                'VAL': 'CAT VAE', 'VEP': 'CAT GES', 'VGA': 'CAT SCA', 'VJU': 'CAT CAD', 
                'VLB': 'CAT STD', 'VLC': 'CAT STD', 'VMT': 'CAT VVE', 'VNE': 'CAT VAE', 
                'VPP': 'CAT GZL', 'VSD': 'CAT SFE', 'VSE': 'CAT STD', 'VSK': 'CAT CAD', 
                'VSQ': 'CAT SFE', 'VVE': 'CAT VVE', 'VYD': 'CAT CAD', 'VYG': 'CAT VAE', 
                'XEP': 'CAT CAD', 'YES': 'CAT CAD', 'ZNL': 'CAT VVE', 'ZOZ': 'CAT SFE',  
                'EFA': 'CAT ALL', 'LXE': 'CAT ALL', 'NA5': 'CAT ALL', 'NA6': 'CAT ALL',
                'NA7': 'CAT ALL', 'NA8': 'CAT ALL', 'NA9': 'CAT ALL', 'BRQ': 'CAT CAD',
                'CH2': 'CAT CAD', 'CH4': 'CAT CAD', 'CYD': 'CAT CAD', 'DCO': 'CAT CAD',
                'GAG': 'CAT CAD', 'GPY': 'CAT CAD', 'GTA': 'CAT CAD', 'LHE': 'CAT CAD',
                'LRA': 'CAT CAD', 'NB1': 'CAT CAD', 'NB3': 'CAT CAD', 'NB5': 'CAT CAD',
                'NB6': 'CAT CAD', 'NB7': 'CAT CAD', 'NB8': 'CAT CAD', 'NB9': 'CAT CAD',
                'ND6': 'CAT CAD', 'ND7': 'CAT CAD', 'RXY': 'CAT CAD', 'SNJ': 'CAT CAD',
                'YGO': 'CAT CAD', 'YGP': 'CAT CAD', 'ROP': 'CAT CON', 'RTZ': 'CAT CON',
                'RBF': 'CAT ECE', 'AHF': 'CAT GES', 'DGN': 'CAT GES', 'HIS': 'CAT GES',
                'HDN': 'CAT LAS', 'HZI': 'CAT LAS', 'YRE': 'CAT LAS', 'AAM': 'CAT LIN',
                'CH5': 'CAT LIN', 'CH6': 'CAT LIN', 'EL9': 'CAT LIN', 'GBD': 'CAT LIN',
                'GDE': 'CAT LIN', 'GNZ': 'CAT LIN', 'ITR': 'CAT LIN', 'KS4': 'CAT LIN',
                'KS5': 'CAT LIN', 'KS6': 'CAT LIN', 'KS7': 'CAT LIN', 'LAI': 'CAT LIN',
                'MGU': 'CAT LIN', 'NC7': 'CAT LIN', 'NC8': 'CAT LIN', 'ND8': 'CAT LIN',
                'ND9': 'CAT LIN', 'NE0': 'CAT LIN', 'NE1': 'CAT LIN', 'NE2': 'CAT LIN',
                'NRI': 'CAT LIN', 'OOS': 'CAT LIN', 'OWP': 'CAT LIN', 'QA4': 'CAT LIN',
                'QN2': 'CAT LIN', 'QN3': 'CAT LIN', 'QN4': 'CAT LIN', 'QN5': 'CAT LIN',
                'QN6': 'CAT LIN', 'QN7': 'CAT LIN', 'QN8': 'CAT LIN', 'QN9': 'CAT LIN',
                'QO0': 'CAT LIN', 'QO1': 'CAT LIN', 'QO2': 'CAT LIN', 'QO3': 'CAT LIN',
                'QO4': 'CAT LIN', 'QO5': 'CAT LIN', 'QO6': 'CAT LIN', 'QO7': 'CAT LIN',
                'QO8': 'CAT LIN', 'QO9': 'CAT LIN', 'QP0': 'CAT LIN', 'QP1': 'CAT LIN',
                'QP2': 'CAT LIN', 'QP3': 'CAT LIN', 'QP4': 'CAT LIN', 'QP5': 'CAT LIN',
                'QP6': 'CAT LIN', 'QP7': 'CAT LIN', 'QP8': 'CAT LIN', 'QP9': 'CAT LIN',
                'QQ0': 'CAT LIN', 'QQ1': 'CAT LIN', 'QQ2': 'CAT LIN', 'QQ3': 'CAT LIN',
                'QQ4': 'CAT LIN', 'RFA': 'CAT LIN', 'RFY': 'CAT LIN', 'RJW': 'CAT LIN',
                'RNX': 'CAT LIN', 'S6D': 'CAT LIN', 'S6F': 'CAT LIN', 'SM9': 'CAT LIN',
                'SN0': 'CAT LIN', 'SN2': 'CAT LIN', 'SN5': 'CAT LIN', 'SN7': 'CAT LIN',
                'SN8': 'CAT LIN', 'SN9': 'CAT LIN', 'SO0': 'CAT LIN', 'SO1': 'CAT LIN',
                'SO2': 'CAT LIN', 'SO3': 'CAT LIN', 'SO4': 'CAT LIN', 'SO6': 'CAT LIN',
                'SO7': 'CAT LIN', 'SO9': 'CAT LIN', 'VF5': 'CAT LIN', 'VH2': 'CAT LIN',
                'VMI': 'CAT LIN', 'VX0': 'CAT LIN', 'VX1': 'CAT LIN', 'VX2': 'CAT LIN',
                'VX4': 'CAT LIN', 'VX5': 'CAT LIN', 'VX6': 'CAT LIN', 'GTN': 'CAT MOM',
                'MMF': 'CAT MOM', 'NC1': 'CAT MOM', 'NC2': 'CAT MOM', 'NC3': 'CAT MOM',
                'NC4': 'CAT MOM', 'NC5': 'CAT MOM', 'NC6': 'CAT MOM', 'NC9': 'CAT MOM',
                'ND0': 'CAT MOM', 'ND1': 'CAT MOM', 'ND2': 'CAT MOM', 'ND3': 'CAT MOM',
                'ND4': 'CAT MOM', 'ND5': 'CAT MOM', 'QB4': 'CAT MOM', 'RYS': 'CAT MOM',
                'EOX': 'CAT SCA', 'JCK': 'CAT SCA', 'RGQ': 'CAT SFE', 'SOI': 'CAT VVE',
                'ZPJ': 'CAT CAD'
            }

            # =========================================================================
            # 🛡️ EXTRACCIÓN Y MAPEO (BLINDADO CON 3 NIVELES DE RESPALDO)
            # =========================================================================
            def asignar_cat_definitivo(row):
                distrito = str(row.get('DISTRITO', '')).strip().upper()
                ct = str(row.get('CT', '')).strip().upper()
                area = str(row.get('AREA_CORREGIDA', '')).strip().upper()

                # 🧹 1. Limpiar nulos y falsos vacíos que genera Excel/Pandas
                if distrito == 'NAN': distrito = ''
                if ct == 'NAN': ct = ''

                # 🥇 2. Intento principal: Por Distrito (Exactitud de 3 letras)
                if distrito and not distrito.startswith('SIN'):
                    siglas = distrito[:3]
                    if siglas in diccionario_tiendas:
                        return diccionario_tiendas[siglas]

                # 🥈 3. Respaldo secundario: Por CT
                # Usamos palabras clave para que coincida aunque tenga espacios extras o prefijos
                diccionario_respaldo_ct = {
                    'MONTEMORELOS': 'CAT MOM',
                    'APODACA': 'CAT STD',
                    'ESCOBEDO': 'CAT STD', 
                    'CADEREYTA': 'CAT CAD',
                    'LINARES': 'CAT LIN',
                    'GONZALITOS': 'CAT CON',
                    'LINCOLN': 'CAT VVE',
                    'REVOLUCION': 'CAT BRI',
                    'SAN PEDRO': 'CAT VAE',
                    'COLON': 'CAT CUA',
                    'SANTA CATARINA': 'CAT SCA',
                    'PUENTES': 'CAT PUN',
                    'SANTA FE': 'CAT SFE',
                    'LA SILLA': 'CAT LAS',
                    'UNIVERSIDAD': 'CAT GES'
                }
                if ct and not ct.startswith('SIN'):
                    for clave, cat in diccionario_respaldo_ct.items():
                        if clave in ct:
                            return cat

                # 🥉 4. Último recurso: Fondo de Red por Área
                # Si el folio viene 100% en blanco (Sin Distrito Y Sin CT), lo mandamos 
                # a la tienda matriz del área para que NUNCA aparezca "SIN ASIGNAR".
                diccionario_respaldo_area = {
                    'MONTERREY 1': 'CAT BRI',
                    'MONTERREY 2': 'CAT GES',
                    'MONTERREY 3': 'CAT STD'
                }
                if area in diccionario_respaldo_area:
                    return diccionario_respaldo_area[area]

                return 'CAT SIN ASIGNAR'

            df['TIENDA'] = df.apply(asignar_cat_definitivo, axis=1)
            # =========================================================================

            # -----------------------------------------------------
            # 🛠️ FUNCIONES DE FORMATO Y LÓGICA
            # -----------------------------------------------------
            def ordenar_numerico(texto):
                if texto == 'Total': return 9999
                match = re.search(r'^(\d+)', str(texto))
                return int(match.group(1)) if match else 999

            def aplicar_subtotales(pt):
                if not isinstance(pt.index, pd.MultiIndex) or pt.empty: return pt
                if 'Total' in pt.index.get_level_values(0):
                    pt_sin_total = pt.drop('Total', level=0)
                    total_gen = pt.loc[['Total']]
                else:
                    pt_sin_total = pt
                    total_gen = pd.DataFrame()

                subtotales = pt_sin_total.groupby(level=0).sum()
                subtotales.index = pd.MultiIndex.from_arrays([subtotales.index, ['ZZZ_SUBTOTAL'] * len(subtotales.index)])
                pt_completa = pd.concat([pt_sin_total, subtotales]).sort_index()
                pt_completa = pt_completa.rename(index={'ZZZ_SUBTOTAL': '👉 TOTAL ÁREA'})

                if not total_gen.empty: 
                    pt_completa = pd.concat([pt_completa, total_gen])
                return pt_completa

            def estilo_resaltado(df):
                estilo = df.style.apply(
                    lambda x: ['background-color: #ADD8E6; font-weight: bold' if isinstance(x.name, tuple) and len(x.name) > 1 and x.name[1] == '👉 TOTAL ÁREA' else '' for _ in x], 
                    axis=1
                )
                return estilo

            def generar_boton_descarga(df_datos, base_nombre, btn_key):
                nombre_final = f"{base_nombre}_{region_seleccionada.lower()}.csv"
                csv = df_datos.to_csv(index=False).encode('utf-8')
                st.download_button(
                    label=f"📥 Descargar Folios",
                    data=csv,
                    file_name=nombre_final,
                    mime='text/csv',
                    key=btn_key
                )

            def estilo_tabla_1(df):
                def aplicar_colores(row):
                    nombre = str(row.name).replace('\u200b', '')
                    nombre_limpio = nombre.strip().upper()
                    es_subtotal_n2 = not nombre.startswith('\xa0') and nombre_limpio != 'TOTAL GENERAL'

                    if es_subtotal_n2 and '4 EN VALIDACION' in nombre_limpio:
                        return ['background-color: #FF0000; color: white; font-weight: bold'] * len(row)
                    elif es_subtotal_n2 and '9 VENTAS' in nombre_limpio:
                        return ['background-color: #F4A460; color: black; font-weight: bold'] * len(row)
                    elif '6.3 EN PROCESO' in nombre_limpio:
                        return ['background-color: #FFFF00; color: black; font-weight: bold'] * len(row)
                    elif '6.4 MANTENIMIENTO' in nombre_limpio:
                        return ['background-color: #FFE4B5; color: black'] * len(row)
                    elif es_subtotal_n2:
                        return ['background-color: #ADD8E6; color: black; font-weight: bold'] * len(row)
                    elif nombre_limpio == 'TOTAL GENERAL':
                        return ['font-weight: bold; background-color: #EFEFEF'] * len(row)
                    return [''] * len(row)
                return df.style.apply(aplicar_colores, axis=1)

            # =========================================================
            # 🎛️ SELECTORES LATERALES DE VISTA Y ÁREA
            # =========================================================
            st.sidebar.divider()
            opciones_vista = ["🏢 Operativa (Por CT)"]
            if region_seleccionada == "Monterrey":
                opciones_vista.append("🏪 Comercial (Por CAT)")

            vista_seleccionada = st.sidebar.selectbox(
                "👁️ Vista:",
                opciones_vista,
                index=1 if region_seleccionada == "Monterrey" else 0,
                key=f"tablero_vista_{region_seleccionada}"
            )

            # Usamos contenedores para conservar la lógica actual, pero ya sin pestañas.
            if vista_seleccionada.startswith("🏢"):
                tab_operativa = st.container()
                tab_comercial = None
            else:
                tab_operativa = None
                tab_comercial = st.container()

            st.caption(f"Filtros activos → Región: {region_seleccionada} | {vista_seleccionada.replace('🏢 ', '').replace('🏪 ', '')}")

            # =========================================================
            # PESTAÑA 1: VISTA OPERATIVA
            # =========================================================
            if tab_operativa is not None:
                with tab_operativa:
                    pass
                # 1. Obtener la lista de áreas únicas ya procesadas/corregidas
                # Se usa dropna() para evitar que valores nulos rompan el filtro y sorted() para orden alfabético
                areas_disponibles = sorted(df['AREA_CORREGIDA'].dropna().unique())

                # 2. Filtro lateral. Por defecto arranca en MONTERREY 2.
                if region_seleccionada == "Monterrey" and "MONTERREY 2" in areas_disponibles:
                    default_areas = ["MONTERREY 2"]
                else:
                    default_areas = [areas_disponibles[0]] if areas_disponibles else []

                areas_seleccionadas = st.sidebar.multiselect(
                    "🏢 Área / CT:",
                    options=areas_disponibles,
                    default=default_areas,
                    key=f"tablero_areas_{region_seleccionada}"
                )

                # 3. Filtrar el DataFrame original con las áreas que el usuario dejó en el selector
                if areas_seleccionadas:
                    df_filtrado = df[df['AREA_CORREGIDA'].isin(areas_seleccionadas)]
                else:
                    # Si el usuario borra todas las áreas, mostramos el df vacío
                    df_filtrado = df.iloc[0:0] 
                    st.warning("⚠️ Por favor, selecciona al menos un área para visualizar los datos.")

                # A PARTIR DE AQUÍ, TODAS LAS TABLAS LEEN 'df_filtrado' EN LUGAR DE 'df'

                st.subheader(f"📑 1. Últimos 6 Meses (Demanda por Bolsa) - {region_seleccionada}")
                df_6m = df_filtrado[df_filtrado['ULTIMOS_6_MESES'] == 'SI']
                estatus_excluidos = ["7. ASPECTOS TÉCNICOS", "8 PENDIENTES BOLSA VENTAS + CD", "10 NO VENTAS + CD"]
                df_6m = df_6m[~df_6m['ESTATUS_AGR_N2'].isin(estatus_excluidos)]

                if not df_6m.empty:
                    td_6m = pd.pivot_table(df_6m, index=['ESTATUS_AGR_N2', 'ESTATUS_AGR_N1'], columns='AREA_CORREGIDA', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')

                    total_gen_6m = td_6m.loc[['Total']] if 'Total' in td_6m.index.get_level_values(0) else pd.DataFrame()
                    td_6m_sin_total = td_6m.drop('Total', level=0) if 'Total' in td_6m.index.get_level_values(0) else td_6m

                    subtotales_n2 = td_6m_sin_total.groupby(level=0).sum()
                    subtotales_n2.index = pd.MultiIndex.from_arrays([subtotales_n2.index, [''] * len(subtotales_n2.index)])

                    td_6m_final = pd.concat([td_6m_sin_total, subtotales_n2])
                    nuevo_indice = sorted(td_6m_final.index, key=lambda x: (ordenar_numerico(x[0]), str(x[1])))
                    td_6m_final = td_6m_final.reindex(nuevo_indice)

                    if not total_gen_6m.empty:
                        td_6m_final = pd.concat([td_6m_final, total_gen_6m])

                    td_6m_final.index.names = ['ESTATUS_AGR_N2', 'ESTATUS_AGR_N1']
                    td_6m_final = td_6m_final.reset_index()

                    vistos = {}
                    def unificar_estatus(fila):
                        n2 = str(fila['ESTATUS_AGR_N2']) if pd.notna(fila['ESTATUS_AGR_N2']) else ''
                        n1 = str(fila['ESTATUS_AGR_N1']) if pd.notna(fila['ESTATUS_AGR_N1']) else ''
                        if n2 == 'Total': texto = 'Total General'
                        elif n1 == '': texto = n2  
                        else: texto = '\xa0\xa0\xa0\xa0\xa0\xa0' + n1
                        if texto in vistos: vistos[texto] += 1
                        else: vistos[texto] = 0
                        return texto + ('\u200b' * vistos[texto])

                    td_6m_final['ESTATUS_AGR'] = td_6m_final.apply(unificar_estatus, axis=1)
                    td_6m_final = td_6m_final.set_index('ESTATUS_AGR').drop(columns=['ESTATUS_AGR_N2', 'ESTATUS_AGR_N1'])

                    st.table(estilo_tabla_1(td_6m_final))
                    generar_boton_descarga(df_6m, 'folios_t1_6m', btn_key='btn1')
                else:
                    st.info("No hay datos para esta tabla.")

                st.divider()

                st.subheader("✔ 2. Ult 6 Meses (BOLSA 4xDIL2)")
                df_b4 = df_filtrado[df_filtrado['ESTATUS_AGR_N2'].str.contains('4', case=False, na=False)]
                if not df_b4.empty:
                    td_b4 = pd.pivot_table(df_b4, index=['AREA_CORREGIDA', 'ESTATUS_AGR_N1'], columns='Rango x Dil', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')
                    cols = [c for c in orden_columnas if c in td_b4.columns] + [c for c in td_b4.columns if c not in orden_columnas]
                    st.table(estilo_resaltado(aplicar_subtotales(td_b4[cols])))
                    generar_boton_descarga(df_b4, 'folios_t2_bolsa4', btn_key='btn2')
                else: st.info("No hay datos.")

                st.divider()

                st.subheader("🛠 3. Ult 6 Meses (BOLSA 5xDIL2 - Solo PS)")
                df_b5_ps = df_filtrado[(df_filtrado['ESTATUS_AGR_N2'].str.contains('5', case=False, na=False)) & (df_filtrado['ETAPA_OS'] == 'PS')]
                if not df_b5_ps.empty:
                    td_b5_ps = pd.pivot_table(df_b5_ps, index=['AREA_CORREGIDA', 'CT'], columns='Rango x Dil', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')
                    cols = [c for c in orden_columnas if c in td_b5_ps.columns] + [c for c in td_b5_ps.columns if c not in orden_columnas]
                    st.table(estilo_resaltado(aplicar_subtotales(td_b5_ps[cols])))
                    generar_boton_descarga(df_b5_ps, 'folios_t3_bolsa5_ps', btn_key='btn3')
                else: st.info("No hay datos.")

                st.divider()

                st.subheader("⚙ 4. Ult 6 Meses (BOLSA 5 por Etapa)")
                df_b5 = df_filtrado[df_filtrado['ESTATUS_AGR_N2'].str.contains('5', case=False, na=False)]
                if not df_b5.empty:
                    td_b5 = pd.pivot_table(df_b5, index=['AREA_CORREGIDA', 'CT'], columns='ETAPA_OS', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')
                    st.table(estilo_resaltado(aplicar_subtotales(td_b5)))
                    generar_boton_descarga(df_b5, 'folios_t4_bolsa5_etapas', btn_key='btn4')
                else: st.info("No hay datos.")

                st.divider()

                st.subheader("📞 5. Ult 6 Meses (PORTAS)")
                df_p = df_filtrado[(df_filtrado['PORTABILIDAD']=='SI') & (df_filtrado['ULTIMOS_6_MESES']=='SI') & (df_filtrado['ETAPA_OS']=='PS')]
                if not df_p.empty:
                    td_p = pd.pivot_table(df_p, index=['AREA_CORREGIDA', 'CT'], columns='Rango x Dil', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')
                    cols = [c for c in orden_columnas if c in td_p.columns] + [c for c in td_p.columns if c not in orden_columnas]
                    st.table(estilo_resaltado(aplicar_subtotales(td_p[cols])))
                    generar_boton_descarga(df_p, 'folios_t5_portas', btn_key='btn5')
                else: st.info("No hay datos.")

                st.divider()

                st.subheader("🛠 6. BOLSA 6.9 PENDIENTE PAGO GI x COPE")

                # 1. Se define correctamente la variable usando guiones bajos, sin puntos (df_b69_cp en lugar de df_b5_ps o df_b6.9_cp)
                df_b69_cp = df_filtrado[(df_filtrado['ESTATUS_AGR_N1'].str.contains('6.9', case=False, na=False)) & (df_filtrado['ETAPA_OS'] == 'CP')]

                if not df_b69_cp.empty:
                    # 2. Se usa la misma variable para crear la tabla dinámica
                    td_b69_cp = pd.pivot_table(df_b69_cp, index=['AREA_CORREGIDA', 'CT'], columns='Rango x Dil', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')

                    # 3. Se alinean los nombres en la definición de columnas
                    cols = [c for c in orden_columnas if c in td_b69_cp.columns] + [c for c in td_b69_cp.columns if c not in orden_columnas]

                    # 4. Se imprime la tabla dinámica correcta (td_b69_cp)
                    st.table(estilo_resaltado(aplicar_subtotales(td_b69_cp[cols])))

                    # 5. Se manda llamar la función de descarga con la variable sin el punto
                    generar_boton_descarga(df_b69_cp, 'folios_t6_bolsa69', btn_key='btn_bolsa_69')
                else: 
                    st.info("No hay datos.")

                st.divider()

                st.subheader("🏠 7. Ult 6 Meses (CAMB DOM)")        
                df_cd = df_filtrado[df_filtrado['TIPO_MOVIMIENTO'].str.contains('CAMB DOM', case=False, na=False)]
                if not df_cd.empty:
                    td_cd = pd.pivot_table(df_cd, index=['AREA_CORREGIDA', 'CT'], columns='ETAPA_OS', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')
                    st.table(estilo_resaltado(aplicar_subtotales(td_cd)))
                    generar_boton_descarga(df_cd, 'folios_t7_cambio_domicilio', btn_key='btn7')
                else: st.info("No hay datos.")

            # =========================================================
            # PESTAÑA 2: VISTA COMERCIAL (Por CAT) - Solo para Monterrey
            # =========================================================
            if region_seleccionada == "Monterrey" and tab_comercial is not None:
                with tab_comercial:
                    st.subheader("📊 Análisis General por CAT")

                    # Submenú horizontal (Áreas)
                    areas_disponibles = sorted(df['AREA_CORREGIDA'].dropna().unique().tolist())
                    opciones_filtro = ["Todas las Áreas"] + areas_disponibles

                    area_default_index = (
                        opciones_filtro.index("MONTERREY 2")
                        if "MONTERREY 2" in opciones_filtro else 0
                    )

                    area_seleccionada_com = st.sidebar.selectbox(
                        "🔎 Área comercial:",
                        opciones_filtro,
                        index=area_default_index,
                        key=f"tablero_area_com_{region_seleccionada}"
                    )

                    # --- NUEVO: SELECTOR DINÁMICO DE TIENDAS ---
                    # Obtener tiendas únicas dependiendo del área previamente seleccionada
                    if area_seleccionada_com == "Todas las Áreas":
                        opciones_tiendas = sorted(df['TIENDA'].dropna().unique().tolist())
                    else:
                        opciones_tiendas = sorted(df[df['AREA_CORREGIDA'] == area_seleccionada_com]['TIENDA'].dropna().unique().tolist())

                    tiendas_seleccionadas = st.sidebar.multiselect(
                        "🏪 Tienda / CAT:",
                        options=opciones_tiendas,
                        default=[],
                        key=f"tablero_tiendas_{region_seleccionada}_{area_seleccionada_com}"
                    )

                    st.divider()

                    # --- 🧹 LÓGICA EXCLUSIVA COMERCIAL ---
                    df_com = df.copy()

                    # 1. Regla: Sin folios Posteados
                    if 'ESTATUS_OS' in df_com.columns:
                        df_com = df_com[df_com['ESTATUS_OS'].astype(str).str.upper() != 'POSTEADA']

                    # 2. Regla: Sin Estatus Basura
                    if 'ESTATUS_AGR_N2' in df_com.columns:
                        excluir_n2 = '10 NO VENTAS|8 PENDIENTES BOLSA'
                        df_com = df_com[~df_com['ESTATUS_AGR_N2'].astype(str).str.contains(excluir_n2, case=False, na=False, regex=True)]

                    # --- ✂️ APLICAR FILTRO DEL SUBMENÚ ---
                    # Filtro Nivel 1: Área
                    if area_seleccionada_com != "Todas las Áreas":
                        df_com = df_com[df_com['AREA_CORREGIDA'] == area_seleccionada_com]

                    # Filtro Nivel 2: Tiendas (Solo filtra si el usuario escogió alguna opción)
                    if tiendas_seleccionadas:
                        df_com = df_com[df_com['TIENDA'].isin(tiendas_seleccionadas)]

                    # --- 📉 TABLA 1: Demanda cruzada por Tienda ---
                    st.subheader(f"📑 1. Últimos 6 Meses (Demanda por Bolsa) - {region_seleccionada}")
                    df_t1_com = df_com[df_com['ULTIMOS_6_MESES'] == 'SI']
                    df_t1_com = df_t1_com[~df_t1_com['ESTATUS_AGR_N2'].astype(str).str.contains('7. ASPECTOS TÉCNICOS', case=False, na=False)]

                    if not df_t1_com.empty:
                        td_t1_com = pd.pivot_table(df_t1_com, index=['ESTATUS_AGR_N2', 'ESTATUS_AGR_N1'], columns='TIENDA', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')

                        total_gen = td_t1_com.loc[['Total']] if 'Total' in td_t1_com.index.get_level_values(0) else pd.DataFrame()
                        td_sin_total = td_t1_com.drop('Total', level=0) if 'Total' in td_t1_com.index.get_level_values(0) else td_t1_com

                        subtotales = td_sin_total.groupby(level=0).sum()
                        subtotales.index = pd.MultiIndex.from_arrays([subtotales.index, [''] * len(subtotales.index)])

                        td_final = pd.concat([td_sin_total, subtotales])
                        td_final = td_final.reindex(sorted(td_final.index, key=lambda x: (ordenar_numerico(x[0]), str(x[1]))))

                        if not total_gen.empty:
                            td_final = pd.concat([td_final, total_gen])

                        td_final.index.names = ['ESTATUS_AGR_N2', 'ESTATUS_AGR_N1']
                        td_final = td_final.reset_index()

                        vistos_c = {}
                        def unificar_estatus_c(fila):
                            n2 = str(fila['ESTATUS_AGR_N2']) if pd.notna(fila['ESTATUS_AGR_N2']) else ''
                            n1 = str(fila['ESTATUS_AGR_N1']) if pd.notna(fila['ESTATUS_AGR_N1']) else ''
                            if n2 == 'Total': texto = 'Total General'
                            elif n1 == '': texto = n2  
                            else: texto = '\xa0\xa0\xa0\xa0\xa0\xa0' + n1
                            if texto in vistos_c: vistos_c[texto] += 1
                            else: vistos_c[texto] = 0
                            return texto + ('\u200b' * vistos_c[texto])

                        td_final['ESTATUS_AGR'] = td_final.apply(unificar_estatus_c, axis=1)
                        td_final = td_final.set_index('ESTATUS_AGR').drop(columns=['ESTATUS_AGR_N2', 'ESTATUS_AGR_N1'])

                        st.table(estilo_tabla_1(td_final))
                        # ⬇️ BOTÓN DE DESCARGA AÑADIDO ⬇️
                        generar_boton_descarga(df_t1_com, 'folios_comercial_t1', btn_key='btn_com_1')
                    else:
                        st.info("No hay datos para la Tabla 1 Comercial.")

                    st.divider()

                    # --- 📉 TABLA 2: Bolsa 4xDIL2 (Únicamente 4.2 Cliente en Contactación) ---
                    st.subheader("✔ 2. Ult 6 Meses (BOLSA 4xDIL2) - Contactación")
                    df_t2_com = df_com[df_com['ESTATUS_AGR_N1'].astype(str).str.contains(r'4\.2 CLIENTE EN CONTACTACION', case=False, na=False, regex=True)]

                    if not df_t2_com.empty:
                        td_t2_com = pd.pivot_table(df_t2_com, index=['AREA_CORREGIDA', 'TIENDA'], columns='Rango x Dil', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')
                        cols_t2 = [c for c in orden_columnas if c in td_t2_com.columns] + [c for c in td_t2_com.columns if c not in orden_columnas]
                        st.table(estilo_resaltado(aplicar_subtotales(td_t2_com[cols_t2])))
                        # ⬇️ BOTÓN DE DESCARGA AÑADIDO ⬇️
                        generar_boton_descarga(df_t2_com, 'folios_comercial_t2_contacto', btn_key='btn_com_2')
                    else:
                        st.info("No hay folios en 4.2 Cliente en Contactación.")

                    st.divider()

                    # --- 📉 TABLA 3: OS Comerciales ---
                    st.subheader("💼 3. OS Comerciales")

                    # Filtramos por las etapas comerciales requeridas
                    etapas_comerciales = ['C8', 'CD', 'CE', 'CL', 'CO', 'CP', 'CW', 'OQ', 'SN']
                    df_t3_com = df_com[df_com['ETAPA_OS'].isin(etapas_comerciales)]

                    if not df_t3_com.empty:
                        td_t3_com = pd.pivot_table(
                            df_t3_com, 
                            index=['AREA_CORREGIDA', 'TIENDA'], 
                            columns='Rango x Dil', 
                            values='FOLIO', 
                            aggfunc='count', 
                            fill_value=0, 
                            margins=True, 
                            margins_name='Total'
                        )
                        cols_t3 = [c for c in orden_columnas if c in td_t3_com.columns] + [c for c in td_t3_com.columns if c not in orden_columnas]
                        st.table(estilo_resaltado(aplicar_subtotales(td_t3_com[cols_t3])))
                        # ⬇️ BOTÓN DE DESCARGA AÑADIDO ⬇️
                        generar_boton_descarga(df_t3_com, 'folios_comercial_t3_631', btn_key='btn_com_3')
                    else:
                        st.info("No hay folios para las OS Comerciales seleccionadas.")

                    st.divider()

                    # --- 📉 TABLA 4: Portabilidad en TL ---
                    st.subheader("💼 4. Portabilidad en TL")

                    # Filtramos por la etapa 'TL'. 
                    # (Opcional: Agregué la condición de PORTABILIDAD == 'SI' basándome en el título. Si no aplica, puedes borrar ese fragmento).
                    df_t4_tl_com = df_com[(df_com['ETAPA_OS'] == 'TL') & (df_com['PORTABILIDAD'] == 'SI')]

                    # Validación correcta utilizando el dataframe de la Tabla 4
                    if not df_t4_tl_com.empty:
                        td_t4_com = pd.pivot_table(
                            df_t4_tl_com, 
                            index=['AREA_CORREGIDA', 'TIENDA'], 
                            columns='Rango x Dil', 
                            values='FOLIO', 
                            aggfunc='count', 
                            fill_value=0, 
                            margins=True, 
                            margins_name='Total'
                        )

                        # Acomodo de columnas respetando las variables de la Tabla 4
                        cols_t4 = [c for c in orden_columnas if c in td_t4_com.columns] + [c for c in td_t4_com.columns if c not in orden_columnas]

                        # Dibujado de la tabla
                        st.table(estilo_resaltado(aplicar_subtotales(td_t4_com[cols_t4])))

                        # ⬇️ BOTÓN DE DESCARGA AÑADIDO ⬇️
                        generar_boton_descarga(df_t4_tl_com, 'folios_comercial_t4_tl', btn_key='btn_com_4')
                    else:
                        st.info("No hay folios para las Portabilidades en TL.")

                    st.divider()

                    # --- 🛠 5. BOLSA 6.9 PENDIENTE PAGO GI x COPE ---
                    st.subheader("🛠 5. BOLSA 6.9 PENDIENTE PAGO GI x COPE")

                    # Filtro principal de la base (se mantiene igual)
                    df_b69_cp = df_com[(df_com['ESTATUS_AGR_N1'].str.contains('6.9', case=False, na=False)) & (df_com['ETAPA_OS'] == 'CP')]

                    if not df_b69_cp.empty:
                        # TABLA A: Vista Original (Por CT)
                        st.markdown("**Desglose por CT:**")
                        td_b69_cp = pd.pivot_table(df_b69_cp, index=['AREA_CORREGIDA', 'TIENDA'], columns='CT', values='FOLIO', aggfunc='count', fill_value=0, margins=True, margins_name='Total')
                        cols_ct = [c for c in orden_columnas if c in td_b69_cp.columns] + [c for c in td_b69_cp.columns if c not in orden_columnas]
                        st.table(estilo_resaltado(aplicar_subtotales(td_b69_cp[cols_ct])))

                        # TABLA B: Nueva Vista (Por CANAL)
                        st.markdown("**Desglose por CANAL:**")
                        td_b69_canal = pd.pivot_table(
                            df_b69_cp, 
                            index=['AREA_CORREGIDA', 'TIENDA'], 
                            columns='CANAL', 
                            values='FOLIO', 
                            aggfunc='count', 
                            fill_value=0, 
                            margins=True, 
                            margins_name='Total'  # <-- Corrección: Se regresa a 'Total' para que tu función lo reconozca
                        )
                        # Imprimimos la subtabla aplicando el mismo formato de estilos
                        st.table(estilo_resaltado(aplicar_subtotales(td_b69_canal)))

                        # Botón de descarga unificado para ambas vistas
                        generar_boton_descarga(df_b69_cp, 'folios_t5_bolsa69', btn_key='btn_com_bolsa_69') 

                    # TABLA C: Nueva Vista (FIELDERS por Empresa Externa)
                        st.markdown("**Desglose FIELDERS por Empresa:**")

                        # El checkbox sirve como interruptor manual
                        if st.checkbox("🚀 Generar y Cruzar Base de Empresas (Clarodrive)"):
                            with st.spinner("Paso 1: Conectando con Clarodrive y descargando archivo..."):
                                try:
                                    # Verificamos que la función exista en tu código
                                    if 'obtener_base_fielders_clarodrive' not in globals():
                                        st.error("❌ ERROR FATAL: No se encontró la función de extracción.")
                                    else:
                                        # 1. Ejecutamos la extracción
                                        df_empresas = obtener_base_fielders_clarodrive()
                                        st.success(f"✅ Archivo de Clarodrive descargado con éxito. Se encontraron {len(df_empresas)} registros.")

                                        # 2. Filtramos df_b69_cp para dejar estrictamente al canal Fielder
                                        df_fielders_b69 = df_b69_cp[df_b69_cp['CANAL'].astype(str).str.upper().str.contains('FIELDER', na=False)].copy()

                                        if not df_fielders_b69.empty:
                                            st.info(f"🔍 Cruzando {len(df_fielders_b69)} folios Fielder locales contra la base de Clarodrive...")

                                            # Normalizamos los folios para asegurar un Match perfecto
                                            df_fielders_b69['FOLIO'] = df_fielders_b69['FOLIO'].astype(str).str.strip()
                                            df_empresas['osalta'] = df_empresas['osalta'].astype(str).str.strip()

                                            # 3. Cruzamos nuestra tabla con la base de Clarodrive
                                            df_merge = pd.merge(
                                                df_fielders_b69, 
                                                df_empresas, 
                                                left_on='FOLIO', 
                                                right_on='osalta', 
                                                how='left'
                                            )

                                            # 4. Regla de vacíos
                                            df_merge['NOM_ESTRATEGIA'] = df_merge['NOM_ESTRATEGIA'].fillna('Empresa por definir')
                                            df_merge.loc[df_merge['NOM_ESTRATEGIA'].str.strip() == '', 'NOM_ESTRATEGIA'] = 'Empresa por definir'

                                            td_b69_empresas = pd.pivot_table(
                                                df_merge, 
                                                index=['AREA_CORREGIDA', 'TIENDA'], 
                                                columns='NOM_ESTRATEGIA', 
                                                values='FOLIO', 
                                                aggfunc='count', 
                                                fill_value=0, 
                                                margins=True, 
                                                margins_name='Total'
                                            )

                                            # --- NUEVO: Ordenar columnas de mayor a menor ---
                                            if 'Total' in td_b69_empresas.columns:
                                                # Separamos las columnas de las empresas, excluyendo la columna 'Total'
                                                cols_empresas = [c for c in td_b69_empresas.columns if c != 'Total']

                                                # Ordenamos las empresas basándonos en los valores de la última fila (iloc[-1])
                                                cols_ordenadas = td_b69_empresas[cols_empresas].iloc[-1].sort_values(ascending=False).index.tolist()

                                                # Aplicamos el nuevo orden a la tabla y regresamos la columna 'Total' al final
                                                td_b69_empresas = td_b69_empresas[cols_ordenadas + ['Total']]

                                            # Dibujamos en pantalla
                                            st.table(estilo_resaltado(aplicar_subtotales(td_b69_empresas)))

                                            # Botón de descarga exclusivo para la nueva subtabla cruzada
                                            generar_boton_descarga(df_merge, 'folios_t5_empresas_fielder', btn_key='btn_com_fielder_emp')
                                        else:
                                            st.warning("⚠️ No hay folios marcados como 'FIELDER' en la Bolsa 6.9 actual para cruzar.")

                                except Exception as e:
                                    st.error(f"❌ Error interno al procesar: {e}")
        #



# ============================================================
# 4. REPORTE DE QUEJAS
# ============================================================

# Nota:
# - Se integra como una nueva vista del portal existente.
# - Fuente: XLSX de Claro Drive.
# - Se toma el archivo XLSX más reciente del enlace compartido.
# - El detalle utiliza COPE, ZONA, TIENDA y distrito_co.
# - La columna de dilación se detecta por nombre y se normaliza a "dilacion".

PREFIJOS_TIENDA_QUEJAS = {
    # GPE
    "GPE": "GPE", "JOY": "GPE", "LFQ": "GPE", "ORQ": "GPE",
    "ACE": "GPE", "CEX": "GPE", "ONO": "GPE",

    # LAS
    "DRS": "LAS", "EVO": "LAS", "JDS": "LAS", "LAS": "LAS",
    "MSF": "LAS", "SCZ": "LAS", "UPI": "LAS",

    # PUN
    "ANA": "PUN", "EAS": "PUN", "SWW": "PUN",

    # GES
    "95L": "GES", "AHF": "GES", "BDA": "GES", "BES": "GES",
    "CPI": "GES", "CTB": "GES", "EBD": "GES", "GES": "GES",
    "LOP": "GES", "LYX": "GES", "PFS": "GES", "PPU": "GES",
    "PSL": "GES", "PUF": "GES", "PVN": "GES", "PXZ": "GES",
    "VEP": "GES",

    # SFE
    "BLN": "SFE", "CRB": "SFE", "IDV": "SFE", "NSM": "SFE",
    "RMS": "SFE", "SFE": "SFE", "SRF": "SFE", "VSD": "SFE",
    "VSQ": "SFE", "ZOZ": "SFE",
}

COPE_DIRECTO_TIENDA_QUEJAS = {
    "CTSCA": "SCA",
    "CTPUN": "PUN",
}

COPE_SIMPLE_TIENDA_QUEJAS = {
    "CTUND": "GES",
    "CTSFE": "SFE",
    "CTLAS": "LAS",
}


def _normalizar_columna_quejas(nombre):
    """Normaliza nombres para localizar columnas aunque cambie mayúsculas/espacios."""
    nombre = str(nombre).strip().upper()
    nombre = re.sub(r"\s+", "_", nombre)
    nombre = re.sub(r"[^A-Z0-9_]", "", nombre)
    return nombre


def _detectar_columna_quejas(df, candidatos):
    """Devuelve el nombre real de la primera columna que coincida con candidatos."""
    mapa = {_normalizar_columna_quejas(c): c for c in df.columns}
    for candidato in candidatos:
        clave = _normalizar_columna_quejas(candidato)
        if clave in mapa:
            return mapa[clave]
    return None


def _leer_xlsx_quejas_desde_respuesta(contenido):
    """
    Claro Drive puede devolver:
      1) un XLSX directamente, o
      2) un ZIP con varios XLSX.
    En ZIP se toma el XLSX con fecha de modificación más reciente.
    """
    # Intentar como ZIP
    try:
        with zipfile.ZipFile(io.BytesIO(contenido)) as archivo_zip:
            excel_infos = [
                info for info in archivo_zip.infolist()
                if info.filename.lower().endswith((".xlsx", ".xls"))
                and not info.filename.startswith("~")
                and not info.is_dir()
            ]

            if excel_infos:
                excel_reciente = max(excel_infos, key=lambda x: x.date_time)
                datos_excel = archivo_zip.read(excel_reciente.filename)

                fecha_tupla = excel_reciente.date_time
                fecha_archivo = datetime.datetime(
                    year=fecha_tupla[0],
                    month=fecha_tupla[1],
                    day=fecha_tupla[2],
                    hour=fecha_tupla[3],
                    minute=fecha_tupla[4],
                    second=fecha_tupla[5],
                )

                # La fecha del ZIP normalmente viene sin zona.
                # Se conserva el ajuste utilizado en tu portal actual.
                fecha_mexico = fecha_archivo - datetime.timedelta(hours=6)

                return (
                    datos_excel,
                    excel_reciente.filename,
                    fecha_mexico.strftime("%d/%m/%Y %H:%M:%S"),
                )
    except zipfile.BadZipFile:
        pass

    # Si no era ZIP, tratarlo como Excel directo.
    return contenido, "Archivo_Quejas.xlsx", datetime.datetime.now().strftime(
        "%d/%m/%Y %H:%M:%S"
    )


@st.cache_data(ttl=600, show_spinner=False)
def obtener_archivo_clarodrive_quejas():
    """
    Descarga la carpeta compartida de Claro Drive y devuelve el XLSX más reciente.

    También permite configurar una URL directa al XLSX mediante:
    st.secrets["CLARO_DRIVE_QUEJAS_DOWNLOAD_URL"]

    En caso de no existir ese secreto, utiliza la liga compartida indicada
    para el reporte de quejas.
    """
    url_carpeta = "https://i0000.clarodrive.com/s/iZ5Qtm6aQAwyWkn"

    # Opción preferente si en Secrets ya se configuró una URL directa.
    try:
        url_directa = st.secrets.get("CLARO_DRIVE_QUEJAS_DOWNLOAD_URL", "")
    except Exception:
        url_directa = ""

    url = url_directa.strip() if str(url_directa).strip() else (
        url_carpeta.rstrip("/") + "/download"
    )

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/154.0.0.0 Safari/537.36"
        )
    }

    try:
        respuesta = requests.get(url, headers=headers, timeout=30)
        respuesta.raise_for_status()

        return _leer_xlsx_quejas_desde_respuesta(respuesta.content)

    except Exception as e:
        return None, None, None


def _cargar_datos_quejas(archivo_bytes):
    """
    Lee el XLSX buscando automáticamente la hoja que contenga:
      - cope
      - distrito_co
      - dilación
      - zona (si existe)

    La tecnología se toma físicamente de la columna AQ del XLSX
    (posición 43 de Excel / índice 42 de pandas), con respaldo por
    nombre de columna si la estructura cambiara.
    """
    libro = pd.ExcelFile(io.BytesIO(archivo_bytes))

    mejor_df = None
    mejor_score = -1
    mejor_hoja = None
    mejor_header = None

    for hoja in libro.sheet_names:
        try:
            for header in [0, 1, 2, 3]:
                try:
                    df_tmp = pd.read_excel(
                        libro,
                        sheet_name=hoja,
                        header=header
                    )
                except Exception:
                    continue

                if df_tmp.empty:
                    continue

                columnas_normalizadas = {
                    _normalizar_columna_quejas(c): c
                    for c in df_tmp.columns
                }

                score = 0

                if "COPE" in columnas_normalizadas:
                    score += 3

                if "DISTRITO_CO" in columnas_normalizadas:
                    score += 3

                for cand in [
                    "DILACION",
                    "DILACION_DIAS",
                    "DILACION_DIA",
                    "DIL6",
                    "DIL",
                ]:
                    if _normalizar_columna_quejas(cand) in columnas_normalizadas:
                        score += 4
                        break

                if "ZONA" in columnas_normalizadas:
                    score += 1

                # Damos un pequeño peso a que el archivo tenga al menos AQ.
                if len(df_tmp.columns) >= 43:
                    score += 1

                if score > mejor_score:
                    mejor_score = score
                    mejor_df = df_tmp.copy()
                    mejor_hoja = hoja
                    mejor_header = header

        except Exception:
            continue

    if mejor_df is None or mejor_score < 7:
        raise ValueError(
            "No se encontró una hoja con la estructura esperada "
            "(cope, distrito_co y dilación)."
        )

    mejor_df.columns = [str(c).strip() for c in mejor_df.columns]

    col_cope = _detectar_columna_quejas(mejor_df, ["cope"])
    col_zona = _detectar_columna_quejas(mejor_df, ["zona"])
    col_distrito = _detectar_columna_quejas(mejor_df, ["distrito_co"])

    col_dilacion = _detectar_columna_quejas(
        mejor_df,
        [
            "dilacion",
            "dilacion_dias",
            "dilacion_dia",
            "dil6",
            "dil",
        ],
    )

    # La tecnología solicitada se encuentra en AQ.
    # AQ = columna 43 de Excel = índice 42 en pandas.
    col_tecnologia = None
    if len(mejor_df.columns) > 42:
        col_tecnologia = mejor_df.columns[42]

    # Respaldo por nombre si, por alguna razón, AQ no existe.
    if col_tecnologia is None:
        col_tecnologia = _detectar_columna_quejas(
            mejor_df,
            [
                "tecnologia",
                "tecnología",
                "tipo_tecnologia",
                "tipo_tecnología",
            ],
        )

    if not col_cope or not col_distrito or not col_dilacion:
        raise ValueError(
            "Faltan columnas obligatorias. "
            f"Detectadas: COPE={col_cope}, ZONA={col_zona}, "
            f"DISTRITO_CO={col_distrito}, DILACION={col_dilacion}."
        )

    renombrar = {
        col_cope: "cope",
        col_distrito: "distrito_co",
        col_dilacion: "dilacion",
    }

    if col_zona:
        renombrar[col_zona] = "zona"

    if col_tecnologia:
        renombrar[col_tecnologia] = "tecnologia"

    df = mejor_df.rename(columns=renombrar).copy()

    if "zona" not in df.columns:
        df["zona"] = "SIN ZONA"

    if "tecnologia" not in df.columns:
        df["tecnologia"] = ""

    return df, mejor_hoja


def _normalizar_datos_quejas(df):
    """Limpieza y normalización básica de los campos utilizados en el visor."""
    df = df.copy()

    for col in ["cope", "zona", "distrito_co", "tecnologia"]:
        if col not in df.columns:
            df[col] = ""

        df[col] = (
            df[col]
            .fillna("")
            .astype(str)
            .str.strip()
            .str.upper()
        )

    df["cope"] = df["cope"].replace("", "SIN COPE")
    df["distrito_co"] = df["distrito_co"].replace("", "")

    # Normalización de zonas para el filtro del portal.
    # LA FE y ESTADIO se muestran como una sola zona: LA FE-ESTADIO.
    def normalizar_zona(zona):
        z = str(zona).strip().upper()
        z = re.sub(r"\s+", " ", z)

        equivalencias = {
            "ANAHUAC": "ANAHUAC",
            "ANÁHUAC": "ANAHUAC",
            "ESCOBEDO": "ESCOBEDO",
            "LA FE": "LA FE-ESTADIO",
            "ESTADIO": "LA FE-ESTADIO",
            "LA FE - ESTADIO": "LA FE-ESTADIO",
            "LA FE-ESTADIO": "LA FE-ESTADIO",
            "LA FE / ESTADIO": "LA FE-ESTADIO",
            "LA FE ESTADIO": "LA FE-ESTADIO",
        }

        if z in equivalencias:
            return equivalencias[z]

        return z if z else "SIN ZONA"

    df["zona"] = df["zona"].map(normalizar_zona)

    # Dilación numérica.
    df["dilacion"] = pd.to_numeric(
        df["dilacion"],
        errors="coerce"
    ).fillna(0)

    df["dilacion"] = df["dilacion"].round().astype(int)

    # Tecnología:
    # GPON = Fibra
    # Cualquier otro concepto, incluyendo blancos = Cobre.
    df["tecnologia"] = (
        df["tecnologia"]
        .fillna("")
        .astype(str)
        .str.strip()
        .str.upper()
    )

    df["TECNOLOGIA_GRUPO"] = np.where(
        df["tecnologia"].eq("GPON"),
        "Fibra",
        "Cobre",
    )

    return df


def _asignar_tienda_quejas(df):
    """
    Regla exacta acordada:
      Nivel 1:
        CTSCA -> SCA
        CTPUN -> PUN

      Nivel 2:
        CTUND / CTSFE / CTLAS -> prefijo de distrito_co

      Nivel 3:
        Si distrito_co está vacío o el prefijo no existe:
          CTUND -> GES
          CTSFE -> SFE
          CTLAS -> LAS

      Caso no clasificable:
        SIN ASIGNAR
    """
    df = df.copy()

    def resolver(row):
        cope = str(row["cope"]).strip().upper()
        distrito = str(row["distrito_co"]).strip().upper()

        # Nivel 1: asociaciones directas.
        if cope in COPE_DIRECTO_TIENDA_QUEJAS:
            return COPE_DIRECTO_TIENDA_QUEJAS[cope]

        # Nivel 2 + 3: COPE especial.
        if cope in COPE_SIMPLE_TIENDA_QUEJAS or cope in {
            "CTUND", "CTSFE", "CTLAS"
        }:
            prefijo = distrito[:3] if distrito else ""

            if prefijo in PREFIJOS_TIENDA_QUEJAS:
                return PREFIJOS_TIENDA_QUEJAS[prefijo]

            return COPE_SIMPLE_TIENDA_QUEJAS.get(
                cope,
                "SIN ASIGNAR"
            )

        # Cualquier otro COPE no definido.
        return "SIN ASIGNAR"

    df["TIENDA"] = df.apply(resolver, axis=1)

    return df


def _aplicar_filtros_quejas(
    df,
    zonas_seleccionadas,
    copes_seleccionados,
    dilaciones_seleccionadas,
    tecnologias_seleccionadas,
):
    """Aplica todos los filtros laterales al universo operativo."""
    df_filtrado = df.copy()

    if zonas_seleccionadas:
        df_filtrado = df_filtrado[
            df_filtrado["zona"].isin(zonas_seleccionadas)
        ].copy()

    if copes_seleccionados:
        df_filtrado = df_filtrado[
            df_filtrado["cope"].isin(copes_seleccionados)
        ].copy()

    if tecnologias_seleccionadas:
        df_filtrado = df_filtrado[
            df_filtrado["TECNOLOGIA_GRUPO"].isin(
                tecnologias_seleccionadas
            )
        ].copy()

    # "Todas" ignora las demás opciones. Si se eligen varios umbrales,
    # se aplica la condición OR. Al ser umbrales acumulativos, escoger
    # el menor seleccionado equivale al universo más amplio.
    if dilaciones_seleccionadas and "Todas" not in dilaciones_seleccionadas:
        condiciones = []

        if "≥ 3 días" in dilaciones_seleccionadas:
            condiciones.append(df_filtrado["dilacion"] >= 3)

        if "≥ 6 días" in dilaciones_seleccionadas:
            condiciones.append(df_filtrado["dilacion"] >= 6)

        if "≥ 9 días" in dilaciones_seleccionadas:
            condiciones.append(df_filtrado["dilacion"] >= 9)

        if "> 10 días" in dilaciones_seleccionadas:
            condiciones.append(df_filtrado["dilacion"] > 10)

        if condiciones:
            mascara = condiciones[0]
            for condicion in condiciones[1:]:
                mascara = mascara | condicion

            df_filtrado = df_filtrado[mascara].copy()

    return df_filtrado


# Compatibilidad con cualquier referencia anterior.
def _aplicar_filtro_dilacion_quejas(df, filtro):
    if filtro == "Todas":
        return df.copy()

    mapa = {
        "≥ 3 días": ["≥ 3 días"],
        "≥ 6 días": ["≥ 6 días"],
        "≥ 9 días": ["≥ 9 días"],
        "> 10 días": ["> 10 días"],
    }

    return _aplicar_filtros_quejas(
        df,
        zonas_seleccionadas=[],
        copes_seleccionados=[],
        dilaciones_seleccionadas=mapa.get(filtro, ["Todas"]),
        tecnologias_seleccionadas=[],
    )


def _estilo_tabla_quejas(df, ocultar_indice=True):
    """
    Estilo compacto para mantener el portal visualmente limpio y ajustado al contenido.
    """
    estilos = [
        {
            "selector": "thead th",  # Aplica SOLO a los encabezados superiores
            "props": [
                ("background-color", "#1f4e78"),
                ("color", "white"),
                ("font-weight", "bold"),
                ("text-align", "center"),
                ("font-size", "12px"),
                ("padding", "4px 6px"),
                ("white-space", "nowrap")
            ],
        },
        {
            "selector": "tbody tr:nth-child(even)",
            "props": [
                ("background-color", "#f7f9fb"),
            ],
        },
        {
            "selector": "table",
            "props": [
                ("width", "max-content"),
                ("margin-bottom", "15px")
            ]
        }
    ]

    # Si NO se oculta el índice, le damos el estilo crema a la columna lateral
    if not ocultar_indice:
        estilos.append({
            "selector": "tbody th",  # Aplica SOLO a los encabezados de fila (ej. distrito_co)
            "props": [
                ("background-color", "#fce4d6"),
                ("color", "black"), 
                ("font-weight", "bold"),
                ("text-align", "left"),
                ("font-size", "12px"),
                ("padding", "4px 6px"),
                ("white-space", "nowrap")
            ]
        })

    styler = (
        df.style
        .format(na_rep="")
        .set_properties(**{
            "text-align": "center",
            "font-size": "12px",
            "padding": "3px 6px",
            "white-space": "nowrap"
        })
        .set_table_styles(estilos)
    )
    
    if ocultar_indice:
        styler = styler.hide(axis="index")
        
    return styler

def _tabla_resumen_dilacion_quejas(df, dimension):
    """
    Tabla 1:
      DIMENSION | TOTAL | >=3 | >=6 | >=9 | >10

    Se ordena siempre por TOTAL descendente.
    """
    datos = []

    for entidad, grupo in df.groupby(dimension, dropna=False):
        datos.append({
            dimension.upper(): entidad,
            "TOTAL": len(grupo),
            ">=3": int((grupo["dilacion"] >= 3).sum()),
            ">=6": int((grupo["dilacion"] >= 6).sum()),
            ">=9": int((grupo["dilacion"] >= 9).sum()),
            ">10": int((grupo["dilacion"] > 10).sum()),
        })

    resultado = pd.DataFrame(datos)

    if resultado.empty:
        return pd.DataFrame(
            columns=[
                dimension.upper(),
                "TOTAL",
                ">=3",
                ">=6",
                ">=9",
                ">10",
            ]
        )

    resultado = resultado.sort_values(
        by="TOTAL",
        ascending=False
    ).reset_index(drop=True)

    return resultado


def _tabla_dilacion_exacta_quejas(df, dimension):
    """
    Tabla 2:
      DIMENSION | 0 | 1 | 2 | ... | TOTAL
      TOTAL     | ...               | TOTAL
      % DEL TOTAL| ...              | 100.0%

    Los conteos se calculan con crosstab sobre el número de registros.
    El % DEL TOTAL de cada día es:
        total de folios de ese día / total general de folios.
    """
    if df.empty:
        return pd.DataFrame()

    trabajo = df[[dimension, "dilacion"]].copy()

    trabajo[dimension] = (
        trabajo[dimension]
        .fillna("SIN DATO")
        .astype(str)
        .str.strip()
        .replace("", "SIN DATO")
    )

    trabajo["dilacion"] = pd.to_numeric(
        trabajo["dilacion"],
        errors="coerce"
    ).fillna(0).round().astype(int)

    dias = sorted(trabajo["dilacion"].unique().tolist())

    pivot = pd.crosstab(
        trabajo[dimension],
        trabajo["dilacion"],
        dropna=False,
    ).reindex(
        columns=dias,
        fill_value=0
    )

    pivot["TOTAL"] = pivot.sum(axis=1)

    # Entidades ordenadas por backlog.
    pivot = pivot.sort_values(
        by="TOTAL",
        ascending=False
    )

    total_general = int(pivot["TOTAL"].sum())

    # Fila TOTAL con conteos.
    fila_total = pivot.sum(axis=0).astype(int)

    # Construimos la salida como objetos para poder mostrar
    # simultáneamente conteos enteros y porcentajes como texto.
    resultado = pivot.astype(int).astype(object)

    # Fila TOTAL al final de los conteos.
    resultado.loc["TOTAL"] = fila_total

    # % DEL TOTAL: total del día / total general de folios.
    fila_pct = {}

    for col in dias:
        valor = int(fila_total[col])
        pct = (valor / total_general) if total_general else 0
        fila_pct[col] = f"{pct:.1%}"

    fila_pct["TOTAL"] = "100.0%"

    resultado.loc["% DEL TOTAL"] = pd.Series(fila_pct)

    # Convertir columna de índice en columna visible.
    resultado = resultado.reset_index()
    resultado = resultado.rename(
        columns={
            dimension: dimension.upper()
        }
    )

    # Orden de columnas.
    columnas_dia = [int(c) for c in dias]
    columnas_dia_reales = [c for c in resultado.columns if c in columnas_dia]

    return resultado[
        [dimension.upper()] + columnas_dia_reales + ["TOTAL"]
    ]


def _tabla_distritos_quejas(df, dimension):
    """
    Tabla 3:
      DISTRITO_CO | entidades... | TOTAL

    Las columnas son COPE, ZONA o TIENDA según la vista.
    Las filas se ordenan por TOTAL descendente.
    """
    if df.empty:
        return pd.DataFrame()

    pivot = pd.pivot_table(
        df,
        index="distrito_co",
        columns=dimension,
        values="dilacion",
        aggfunc="count",
        fill_value=0,
    )

    pivot["TOTAL"] = pivot.sum(axis=1)

    pivot = pivot.sort_values(
        by="TOTAL",
        ascending=False
    )

    # Asegurar que distrito vacío sea identificable.
    pivot.index = pivot.index.map(
        lambda x: "SIN DISTRITO" if str(x).strip() == "" else x
    )

    return pivot


def _mostrar_kpi_quejas(label, value):
    st.markdown(
        f"""
        <div style="
            border:1px solid #d9e2f3;
            border-radius:8px;
            padding:10px 12px;
            background:#f8fbff;
            text-align:center;
            min-height:80px;
        ">
            <div style="
                font-size:12px;
                color:#5b6573;
                font-weight:600;
                margin-bottom:5px;
            ">{escape(str(label))}</div>
            <div style="
                font-size:27px;
                font-weight:700;
                color:#1f4e78;
            ">{escape(str(value))}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _altura_tabla_quejas(df, fila_px=30, encabezado_px=34, margen_px=4):
    """
    Calcula una altura compacta para st.dataframe según las filas reales.
    Evita que Streamlit muestre filas vacías debajo de tablas pequeñas.
    """
    return encabezado_px + (len(df) * fila_px) + margen_px


def _mostrar_resumen_general_quejas(df):
    st.markdown("### 📄 Resumen General")

    total = len(df)
    dil6 = int((df["dilacion"] > 6).sum())
    dil10 = int((df["dilacion"] > 10).sum())

    # ============================================================
    # KPIs
    # ============================================================
    k1, k2, k3 = st.columns(3)

    with k1:
        _mostrar_kpi_quejas("TOTAL FOLIOS", f"{total:,}")

    with k2:
        _mostrar_kpi_quejas("> 6 DÍAS", f"{dil6:,}")

    with k3:
        _mostrar_kpi_quejas("> 10 DÍAS", f"{dil10:,}")

    # Solo mostramos las tres zonas operativas solicitadas.
    zonas_operativas = [
        "ANAHUAC",
        "ESCOBEDO",
        "LA FE-ESTADIO",
    ]

    df_zonas = df[df["zona"].isin(zonas_operativas)].copy()

    # ============================================================
    # QUEJAS POR ZONA + DILACIÓN POR ZONA + TOP 5 COPE
    # TODAS EN LA MISMA FILA
    # ============================================================
    col_zona, col_dil, col_cope = st.columns(3)

    with col_zona:
        st.markdown("#### 📍 Quejas por Zona")

        zonas = (
            df_zonas.groupby("zona")
            .size()
            .rename("FOLIOS")
            .reindex(zonas_operativas, fill_value=0)
            .reset_index()
        )

        st.table(
            _estilo_tabla_quejas(zonas)
        )

    with col_dil:
        st.markdown("#### ⏳ Dilación por Zona")

        dilacion_zona = (
            df_zonas.groupby("zona")
            .agg(
                FOLIOS=("dilacion", "size"),
                MAYOR_6=("dilacion", lambda s: int((s > 6).sum())),
                MAYOR_10=("dilacion", lambda s: int((s > 10).sum())),
            )
            .reindex(zonas_operativas, fill_value=0)
            .reset_index()
        )

        st.table(
            _estilo_tabla_quejas(dilacion_zona)
        )

    with col_cope:
        st.markdown("#### 🚩 Quejas por COPE")

        top_copes = (
            df.groupby("cope")
            .size()
            .sort_values(ascending=False)
            .head(5)
            .rename("FOLIOS")
            .reset_index()
        )

        st.table(
            _estilo_tabla_quejas(top_copes)
        )

    # ============================================================
    # TOP 3 DISTRITOS POR ZONA
    # ============================================================
    st.markdown("#### 🗺️ Top 3 Distritos por Zona")

    columnas_zonas = st.columns(3)

    for col, zona in zip(columnas_zonas, zonas_operativas):
        with col:
            st.markdown(f"**{zona}**")

            sub = df_zonas[df_zonas["zona"] == zona].copy()

            if sub.empty:
                st.info("Sin folios")
                continue

            top3 = (
                sub.groupby("distrito_co")
                .size()
                .sort_values(ascending=False)
                .head(3)
                .rename("FOLIOS")
                .reset_index()
            )

            top3["distrito_co"] = (
                top3["distrito_co"]
                .replace("", "SIN DISTRITO")
                .fillna("SIN DISTRITO")
            )

            st.markdown(_estilo_tabla_quejas(top3).to_html(), unsafe_allow_html=True)


def mostrar_reporte_quejas():
    st.subheader("📊 Reporte de Quejas MTY 2")

    # ============================================================
    # CARGA AUTOMÁTICA
    # ============================================================
    (
        bytes_automatico,
        nombre_archivo,
        fecha_actualizacion,
    ) = obtener_archivo_clarodrive_quejas()

    archivo_a_procesar = None

    c1, c2 = st.columns([3, 1])

    with c1:
        if bytes_automatico:
            archivo_a_procesar = io.BytesIO(bytes_automatico)

            st.success(
                f"☁️ **Base de datos (Claro Drive):** {nombre_archivo}  \n"
                f"⏱️ **Actualizado:** {fecha_actualizacion}"
            )
        else:
            st.warning(
                "⚠️ No se pudo conectar con Claro Drive o no se encontró "
                "un XLSX en la carpeta compartida."
            )

    with c2:
        usar_manual = st.checkbox(
            "Subir archivo manualmente",
            value=False if bytes_automatico else True,
            key="quejas_subir_manual",
        )

    if usar_manual:
        archivo_a_procesar = st.file_uploader(
            "Arrastra aquí el archivo XLSX de Quejas",
            type=["xlsx", "xls"],
            key="quejas_uploader",
        )

    if archivo_a_procesar is None:
        st.info("Esperando archivo de Quejas...")
        return

    # ============================================================
    # PROCESAMIENTO
    # ============================================================
    with st.spinner("⏳ Procesando reporte de quejas..."):
        try:
            if hasattr(archivo_a_procesar, "getvalue"):
                archivo_bytes = archivo_a_procesar.getvalue()
            else:
                archivo_bytes = bytes(archivo_a_procesar)

            df_quejas, hoja_utilizada = _cargar_datos_quejas(
                archivo_bytes
            )

            df_quejas = _normalizar_datos_quejas(
                df_quejas
            )

            df_quejas = _asignar_tienda_quejas(
                df_quejas
            )

        except Exception as e:
            st.error(
                f"❌ Error al procesar el archivo de Quejas: {e}"
            )
            return

    st.caption(
        f"Hoja utilizada: **{hoja_utilizada}** | "
        f"Registros: **{len(df_quejas):,}**"
    )

    # ============================================================
    # RESUMEN GENERAL — BASE COMPLETA
    # ============================================================
    _mostrar_resumen_general_quejas(df_quejas)

    st.divider()

    # ============================================================
    # DETALLE OPERATIVO
    # ============================================================
    st.markdown("### 🎛️ Detalle Operativo")

    st.sidebar.divider()
    st.sidebar.header("🎛️ Filtros Reporte de Quejas")

    # ------------------------------------------------------------
    # DIMENSIÓN DE LAS TABLAS
    # ------------------------------------------------------------
    dimension_seleccionada = st.sidebar.selectbox(
        "Agrupar tablas por:",
        options=["COPE", "ZONA", "TIENDA"],
        index=2,
        key="quejas_dimension",
    )

    # ------------------------------------------------------------
    # FILTRO ZONA — MULTISELECCIÓN
    # ------------------------------------------------------------
    zonas_opciones = [
        "ANAHUAC",
        "ESCOBEDO",
        "LA FE-ESTADIO",
    ]

    # Las tres opciones siempre permanecen visibles, aunque alguna
    # temporalmente no tenga registros en el archivo.
    zonas_disponibles = zonas_opciones.copy()

    zonas_seleccionadas = st.sidebar.multiselect(
        "📍 Zona:",
        options=zonas_disponibles,
        default=zonas_disponibles,
        key="quejas_zonas",
    )

    # ------------------------------------------------------------
    # FILTRO COPE — MULTISELECCIÓN
    # ------------------------------------------------------------
    copes_disponibles = sorted(
        [
            str(x)
            for x in df_quejas["cope"]
            .dropna()
            .unique()
            .tolist()
            if str(x).strip()
        ]
    )

    copes_seleccionados = st.sidebar.multiselect(
        "🏢 COPE:",
        options=copes_disponibles,
        default=copes_disponibles,
        key="quejas_copes",
    )

    # ------------------------------------------------------------
    # FILTRO DILACIÓN — MULTISELECCIÓN
    # ------------------------------------------------------------
    opciones_dilacion = [
        "Todas",
        "≥ 3 días",
        "≥ 6 días",
        "≥ 9 días",
        "> 10 días",
    ]

    dilaciones_seleccionadas = st.sidebar.multiselect(
        "⏳ Dilación:",
        options=opciones_dilacion,
        default=["Todas"],
        key="quejas_dilaciones",
    )

    # ------------------------------------------------------------
    # FILTRO TECNOLOGÍA — MULTISELECCIÓN
    # ------------------------------------------------------------
    tecnologias_seleccionadas = st.sidebar.multiselect(
        "🌐 Tecnología:",
        options=["Fibra", "Cobre"],
        default=["Fibra", "Cobre"],
        help="Fibra = GPON. Cobre = cualquier otro concepto, incluyendo blancos.",
        key="quejas_tecnologia",
    )

    # ------------------------------------------------------------
    # APLICAR FILTROS
    # ------------------------------------------------------------
    df_detalle = _aplicar_filtros_quejas(
        df_quejas,
        zonas_seleccionadas=zonas_seleccionadas,
        copes_seleccionados=copes_seleccionados,
        dilaciones_seleccionadas=dilaciones_seleccionadas,
        tecnologias_seleccionadas=tecnologias_seleccionadas,
    )

    filtro_dilacion_texto = (
        ", ".join(dilaciones_seleccionadas)
        if dilaciones_seleccionadas
        else "Todas"
    )

    st.info(
        f"Filtros activos → "
        f"**Zonas:** {', '.join(zonas_seleccionadas) if zonas_seleccionadas else 'Ninguna'} | "
        f"**COPE:** {len(copes_seleccionados):,} seleccionados | "
        f"**Dilación:** {filtro_dilacion_texto} | "
        f"**Tecnología:** {', '.join(tecnologias_seleccionadas) if tecnologias_seleccionadas else 'Ninguna'} | "
        f"**Folios considerados:** {len(df_detalle):,}"
    )

    if dimension_seleccionada == "COPE":
        dimension = "cope"
        nombre_dimension = "COPE"
    elif dimension_seleccionada == "ZONA":
        dimension = "zona"
        nombre_dimension = "ZONA"
    else:
        dimension = "TIENDA"
        nombre_dimension = "TIENDA"

    # ============================================================
    # TABLA 1
    # ============================================================
    st.markdown(
        f"#### 1️⃣ Backlog por {nombre_dimension} y rango de dilación"
    )

    tabla1 = _tabla_resumen_dilacion_quejas(
        df_detalle,
        dimension,
    )

    if tabla1.empty:
        st.info("No hay datos para el backlog con los filtros seleccionados.")
    else:
        st.markdown(_estilo_tabla_quejas(tabla1).to_html(), unsafe_allow_html=True)

    # ============================================================
    # TABLA 2
    # ============================================================
    st.markdown(
        f"#### 2️⃣ Distribución exacta por días de dilación — {nombre_dimension}"
    )

    tabla2 = _tabla_dilacion_exacta_quejas(
        df_detalle,
        dimension,
    )

    if tabla2.empty:
        st.info("No hay datos para la distribución de dilación.")
    else:
        st.markdown(_estilo_tabla_quejas(tabla2).to_html(), unsafe_allow_html=True)

        st.caption(
            "En la fila **% DEL TOTAL**, cada día representa el total de folios "
            "de ese día dividido entre el total general de folios."
        )

    # ============================================================
    # TABLA 3
    # ============================================================
    st.markdown(
        f"#### 3️⃣ Quejas por Distrito — {nombre_dimension}"
    )

    tabla3 = _tabla_distritos_quejas(
        df_detalle,
        dimension,
    )

    if tabla3.empty:
        st.info("No hay datos para la matriz de quejas por distrito.")
    else:
        tabla3_mostrar = tabla3.head(10)
        html_tabla3 = _estilo_tabla_quejas(
            tabla3,
            ocultar_indice=False
        ).to_html()

        contenedor_html = f"""
        <div style="
            width: max-content;
            max-width: 100%;
            max-height: 350px;
            overflow-x: auto;
            overflow-y: auto;
            border: 1px solid #ddd;
            border-radius: 6px;
        ">
            <div style="
                width: max-content;
                min-width: 100%;
            ">
                {html_tabla3}
            </div>
        </div>
        """

        st.markdown(
            contenedor_html,
            unsafe_allow_html=True
        )

    # ============================================================
    # DESCARGA DEL UNIVERSO FILTRADO
    # ============================================================
    st.markdown("#### 📥 Descargar detalle filtrado")

    df_descarga = df_detalle.copy()

    st.download_button(
        label="📥 Descargar Excel del detalle filtrado",
        data=_crear_excel_quejas(df_descarga),
        file_name="Reporte_Quejas_Detalle.xlsx",
        mime=(
            "application/vnd.openxmlformats-officedocument."
            "spreadsheetml.sheet"
        ),
        key="quejas_descarga_excel",
    )


def _crear_excel_quejas(df):
    """Crea un XLSX en memoria con el detalle filtrado."""
    output = io.BytesIO()

    with pd.ExcelWriter(
        output,
        engine="openpyxl"
    ) as writer:
        df.to_excel(
            writer,
            index=False,
            sheet_name="Quejas"
        )

    output.seek(0)
    return output.getvalue()

# ============================================================
# 5. VISTA: PRESENTACIÓN EJECUTIVA INTERACTIVA (ÁREA MTY 2)
# ============================================================
def mostrar_presentacion_ejecutiva():
    st.markdown("""
        <style>
            .block-container { padding-top: 1.5rem; padding-bottom: 1rem; }
            .titulo-bloque {
                background-color: #002060; color: white; padding: 4px 8px;
                font-weight: bold; font-size: 13px; border-radius: 3px;
                margin-top: 8px; margin-bottom: 4px; text-align: left;
            }
            .sub-bloque {
                background-color: #1f4e78; color: white; padding: 3px 4px;
                font-weight: bold; font-size: 11.5px; text-align: center;
                border-radius: 2px; margin-bottom: 3px; white-space: nowrap;
            }
            .tabla-ejecutiva {
                width: 100%;
                border-collapse: collapse;
                font-size: 12.5px;
                margin-bottom: 6px;
            }
            .tabla-ejecutiva th {
                background-color: #1f4e78;
                color: white;
                padding: 4px 6px;
                text-align: center;
                white-space: nowrap;
                border: 1px solid #d0d7de;
            }
            .tabla-ejecutiva td {
                padding: 3px 6px;
                border-bottom: 1px solid #e0e0e0;
                white-space: nowrap;
            }
            .tabla-ejecutiva tr:nth-child(even) { background-color: #f4f7fa; }
            .tabla-mini {
                font-size: 11.5px;
            }
            .tabla-mini th, .tabla-mini td {
                padding: 2px 4px;
            }
        </style>
    """, unsafe_allow_html=True)

    def render_tabla_compacta(df_in, cols_izq=None, mini=False):
        if df_in is None or df_in.empty:
            return
        if cols_izq is None:
            cols_izq = [df_in.columns[0]]

        cols_negritas = {
            "VALOR", "DATO", "MES", "FOLIOS", "%", "CANT",
            "TOTAL", "VENTAS", ">=3", ">=6", ">=9", ">10"
        }

        clase_extra = " tabla-mini" if mini else ""
        html = [f'<table class="tabla-ejecutiva{clase_extra}"><thead><tr>']
        for col in df_in.columns:
            html.append(f"<th>{escape(str(col))}</th>")
        html.append("</tr></thead><tbody>")
        for _, row in df_in.iterrows():
            es_total = str(row[df_in.columns[0]]).strip().upper() == "TOTAL"
            estilo_fila = ' style="font-weight:bold; background-color:#dce6f1; border-top:1.5px solid #1f4e78;"' if es_total else ""
            html.append(f"<tr{estilo_fila}>")
            for col in df_in.columns:
                alineacion = "left" if col in cols_izq else "center"
                negrita_celda = " font-weight:bold;" if str(col).strip().upper() in cols_negritas else ""
                val = row[col]
                if isinstance(val, (int, np.integer)):
                    val_str = f"{val:,}"
                else:
                    val_str = escape(str(val))
                html.append(f'<td style="text-align:{alineacion};{negrita_celda}">{val_str}</td>')
            html.append("</tr>")
        html.append("</tbody></table>")
        st.markdown("".join(html), unsafe_allow_html=True)

    MAPA_MUNICIPIO_TIENDAS = {
        "GARCIA": ["SCA"],
        "SANTA CATARINA": ["SCA"],
        "ESCOBEDO": ["GES"],
        "SAN NICOLAS": ["PUN"],
        "GUADALUPE": ["GPE", "LAS"]
    }

    MAPA_MUNI_ARCHIVO_ABG = {
        "AREA MONTERREY 2": "ABG AREA",
        "ESCOBEDO": "ABG MUNICIPIO GES",
        "GUADALUPE": "ABG MUNICIPIO GPE",
        "SANTA CATARINA": "ABG MUNICIPIO SCA",
        "SAN NICOLAS": "ABG MUNICIPIO SNI",
        "GARCIA": "ABG MUNICIPIO VGA",
    }

    MAPA_MUNI_FILA_8COL = {
        "AREA MONTERREY 2": 31,
        "GUADALUPE": 44,
        "ESCOBEDO": 47,
        "SAN NICOLAS": 48,
        "GARCIA": 49,
        "SANTA CATARINA": 50,
    }

    MAPA_MUNI_CLAVE_DENUE = {
        "GARCIA": "19018",
        "ESCOBEDO": "19021",
        "GUADALUPE": "19026",
        "SAN NICOLAS": "19046",
        "SANTA CATARINA": "19048",
    }

    if "muni_activo" not in st.session_state:
        st.session_state.muni_activo = "AREA MONTERREY 2"
    if "mapa_reset_id" not in st.session_state:
        st.session_state.mapa_reset_id = 0

    # --------------------------------------------------------
    # BARRA LATERAL: CARGA DE FUENTES COMPLEMENTARIAS
    # --------------------------------------------------------
    st.sidebar.header("⚙️ Fuentes de Presentación")
    archivo_8col_manual = st.sidebar.file_uploader(
        "📂 Cargar 'Reporte 8 Columnas' (Opcional)",
        type=["xlsx", "xls"],
        key="pres_inv_uploader",
        help="Si no se sube aquí, se busca automáticamente en ClaroDrive o en el repositorio."
    )
    geojson_file = st.sidebar.file_uploader(
        "🗺️ Cargar GeoJSON Municipios NL (Opcional)",
        type=["json", "geojson"],
        key="pres_geojson_uploader"
    )

    # --------------------------------------------------------
    # ENCABEZADO DINÁMICO Y BOTÓN DE REINICIO
    # --------------------------------------------------------
    c_espacio, c_tit, c_btn = st.columns([1, 4, 1], vertical_alignment="center")
    with c_tit:
        st.markdown(
            f"<h2 style='text-align:center; margin:0; color:#002060; width:100%;'>{st.session_state.muni_activo}</h2>",
            unsafe_allow_html=True
        )
    with c_btn:
        if st.session_state.muni_activo != "AREA MONTERREY 2":
            if st.button("🔄 Vista General MTY 2", width="stretch"):
                st.session_state.muni_activo = "AREA MONTERREY 2"
                st.session_state.mapa_reset_id += 1
                st.rerun()

    # --------------------------------------------------------
    # FUNCIONES AUXILIARES DE LECTURA (ABG, 8 COLUMNAS Y DENUE)
    # --------------------------------------------------------
    def _col_excel_a_idx(col_str):
        idx = 0
        for ch in col_str.upper():
            idx = idx * 26 + (ord(ch) - ord("A") + 1)
        return idx - 1

    def _a_numero(val):
        if pd.isna(val) or str(val).strip() == "":
            return 0.0
        if isinstance(val, (int, float, np.number)):
            return float(val)
        s = str(val).strip().replace(",", "").replace("%", "")
        try:
            return float(s)
        except ValueError:
            return 0.0

    def _formatear_valor_abg(val, es_porcentaje=False):
        if pd.isna(val) or str(val).strip() == "":
            return "0%" if es_porcentaje else "0"
        if isinstance(val, str):
            s = val.strip()
            if "%" in s:
                return s
            try:
                num = float(s.replace(",", ""))
            except ValueError:
                return s
        else:
            num = float(val)

        if es_porcentaje:
            if -2.0 <= num <= 2.0 and num != 0:
                return f"{num * 100:,.1f}%"
            return f"{num:,.1f}%"
        return f"{int(round(num)):,}"

    @st.cache_data(ttl=600, show_spinner=False)
    def obtener_datos_abg_y_8col_clarodrive():
        url_abg = "https://i0000.clarodrive.com/s/LRA8fWmQ9SBeLNx/download"
        headers = {"User-Agent": "Mozilla/5.0"}
        datos_por_clave = {}
        bytes_8col = None
        try:
            resp = requests.get(url_abg, headers=headers, timeout=20)
            resp.raise_for_status()
            with zipfile.ZipFile(io.BytesIO(resp.content)) as z:
                for info in z.infolist():
                    if info.is_dir() or not info.filename.lower().endswith((".xlsx", ".xls")):
                        continue
                    base_name = os.path.basename(info.filename)
                    if base_name.startswith("~"):
                        continue
                    nombre_limpio = os.path.splitext(base_name)[0].upper().strip()

                    if nombre_limpio.startswith("REPORTE 8 COLUMNAS"):
                        bytes_8col = z.read(info.filename)
                        continue

                    for clave_buscada in MAPA_MUNI_ARCHIVO_ABG.values():
                        if clave_buscada in nombre_limpio:
                            raw_bytes = z.read(info.filename)
                            df_raw = pd.read_excel(io.BytesIO(raw_bytes), header=None)
                            header_row = 0
                            if len(df_raw) > 2:
                                fila0_txt = " ".join(df_raw.iloc[0].fillna("").astype(str)).upper()
                                fila1_txt = " ".join(df_raw.iloc[1].fillna("").astype(str)).upper()
                                if "VENTA" not in fila0_txt and "VENTA" in fila1_txt:
                                    header_row = 1
                            if len(df_raw) > header_row + 1:
                                datos_por_clave[clave_buscada] = {
                                    "titulos": df_raw.iloc[header_row].tolist(),
                                    "valores": df_raw.iloc[header_row + 1].tolist()
                                }
        except Exception:
            pass
        return datos_por_clave, bytes_8col

    def _cargar_df_8_columnas(bytes_cd):
        dir_actual = os.path.dirname(os.path.abspath(__file__))
        if archivo_8col_manual is not None:
            return pd.read_excel(archivo_8col_manual, header=None)
        if bytes_cd is not None:
            return pd.read_excel(io.BytesIO(bytes_cd), header=None)
        for archivo in os.listdir(dir_actual):
            if archivo.upper().startswith("REPORTE 8 COLUMNAS") and archivo.lower().endswith((".xlsx", ".xls")):
                return pd.read_excel(os.path.join(dir_actual, archivo), header=None)
        return None

    @st.cache_data(ttl=3600, show_spinner=False)
    def _cargar_mapa_distrito_municipio():
        ruta_dtos = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dtos municipio.xlsx")
        if not os.path.exists(ruta_dtos):
            return {}, {}

        df_dt = pd.read_excel(ruta_dtos)
        if df_dt.empty or len(df_dt.columns) < 3:
            return {}, {}

        reemplazos = {
            "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U",
            "GENERAL ESCOBEDO": "ESCOBEDO",
            "SAN NICOLAS DE LOS GARZA": "SAN NICOLAS"
        }

        def _norm_muni(val):
            s = str(val).strip().upper()
            for k, v in reemplazos.items():
                s = s.replace(k, v)
            return s

        # Col A (0): Distrito | Col B (1): CENTRAL | Col C (2): MUNICIPIO
        mapa_dto_muni = {}
        central_munis = {}

        for _, row in df_dt.iterrows():
            dto = str(row.iloc[0]).strip().upper()
            central = str(row.iloc[1]).strip().upper()
            muni = _norm_muni(row.iloc[2])

            if dto and dto != "NAN" and muni and muni != "NAN":
                mapa_dto_muni[dto] = muni
            if central and central != "NAN" and muni and muni != "NAN":
                central_munis.setdefault(central, set()).add(muni)

        # Respaldo: si una central atiende un solo municipio, se asigna por prefijo de 3 letras
        mapa_central_unico = {
            c: next(iter(ms)) for c, ms in central_munis.items() if len(ms) == 1
        }
        return mapa_dto_muni, mapa_central_unico

    @st.cache_data(ttl=3600, show_spinner=False)
    def _cargar_denue_nl():
        ruta_csv = os.path.join(os.path.dirname(os.path.abspath(__file__)), "nuevo-leon-municipios.csv")
        if not os.path.exists(ruta_csv):
            return {}
        for enc in ("utf-8", "latin-1", "cp1252"):
            try:
                df_d = pd.read_csv(ruta_csv, encoding=enc)
                break
            except Exception:
                df_d = None
        if df_d is None or df_d.empty or len(df_d.columns) < 3:
            return {}

        col_est = df_d.columns[2]
        for c in df_d.columns:
            if "ESTABLECIMIENTO" in str(c).upper():
                col_est = c
                break

        reemplazos = {"Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U"}
        nombres_a_clave = {
            "GARCIA": "19018",
            "GENERAL ESCOBEDO": "19021",
            "ESCOBEDO": "19021",
            "GUADALUPE": "19026",
            "SAN NICOLAS DE LOS GARZA": "19046",
            "SAN NICOLAS": "19046",
            "SANTA CATARINA": "19048",
        }

        resultado = {}
        for _, row in df_d.iterrows():
            c0 = str(row.iloc[0]).strip().upper()
            c1 = str(row.iloc[1]).strip().upper()
            for k, v in reemplazos.items():
                c0 = c0.replace(k, v)
                c1 = c1.replace(k, v)

            clave_encontrada = None
            for token in (c0.zfill(5) if c0.isdigit() else c0, c1.zfill(5) if c1.isdigit() else c1):
                if token in MAPA_MUNI_CLAVE_DENUE.values():
                    clave_encontrada = token
                    break
                if token in nombres_a_clave:
                    clave_encontrada = nombres_a_clave[token]
                    break

            if clave_encontrada:
                resultado[clave_encontrada] = int(round(_a_numero(row[col_est])))
        return resultado

    # --------------------------------------------------------
    # CARGA EN CACHÉ DE BOLSAS Y QUEJAS EN VIVO (CLARODRIVE)
    # --------------------------------------------------------
    @st.cache_data(ttl=600, show_spinner=False)
    def obtener_datos_consolidados_pres():
        df_bolsa_raw = pd.DataFrame()
        url_bolsas = "https://i0000.clarodrive.com/s/KRrAxbKcriJiwcK/download"
        try:
            r_b = requests.get(url_bolsas, timeout=15)
            if r_b.status_code == 200:
                with zipfile.ZipFile(io.BytesIO(r_b.content)) as z:
                    excels = [f for f in z.infolist() if f.filename.endswith('.xlsx') and not f.filename.startswith('~')]
                    if excels:
                        reciente = max(excels, key=lambda x: x.date_time)
                        df_b = pd.read_excel(io.BytesIO(z.read(reciente.filename)), sheet_name='Detalle')
                        df_b.columns = df_b.columns.str.strip()
                        for col in ['ULTIMOS_6_MESES', 'ESTATUS_AGR_N2', 'ESTATUS_AGR_N1', 'ESTATUS_OS', 'CT', 'DISTRITO', 'CANAL']:
                            if col in df_b.columns:
                                df_b[col] = df_b[col].astype(str).str.strip().str.upper()
                        df_b = df_b[df_b['ESTATUS_OS'] == 'PENDIENTE']
                        dic_ct = {
                            "CT SANTA FE [MTY]": "MONTERREY 2", "CT UNIVERSIDAD (NL)": "MONTERREY 2",
                            "CT LA SILLA": "MONTERREY 2", "CT PUENTES": "MONTERREY 2", "CT SANTA CATARINA": "MONTERREY 2"
                        }
                        df_b['AREA_CORREGIDA'] = df_b['CT'].map(dic_ct)
                        df_b = df_b[df_b['AREA_CORREGIDA'] == 'MONTERREY 2']
                        dic_ct_tienda = {
                            "CT SANTA FE [MTY]": "SFE", "CT UNIVERSIDAD (NL)": "GES",
                            "CT LA SILLA": "LAS", "CT PUENTES": "PUN", "CT SANTA CATARINA": "SCA"
                        }
                        df_b['TIENDA_CORTA'] = df_b['CT'].map(dic_ct_tienda).fillna("GES")
                        df_bolsa_raw = df_b
        except Exception:
            pass

        df_quejas_raw = pd.DataFrame()
        bytes_q, _, _ = obtener_archivo_clarodrive_quejas()
        if bytes_q:
            try:
                df_q, _ = _cargar_datos_quejas(bytes_q)
                df_q = _normalizar_datos_quejas(df_q)
                df_q = _asignar_tienda_quejas(df_q)
                df_quejas_raw = df_q
            except Exception:
                pass

        return df_bolsa_raw, df_quejas_raw

    with st.spinner("Sincronizando fuentes en vivo..."):
        df_bolsas_mty2, df_quejas_mty2 = obtener_datos_consolidados_pres()
        datos_abg_todos, bytes_8col_cd = obtener_datos_abg_y_8col_clarodrive()
        df_8col = _cargar_df_8_columnas(bytes_8col_cd)
        mapa_denue = _cargar_denue_nl()
        mapa_dto_muni, mapa_central_unico = _cargar_mapa_distrito_municipio()

    muni_sel = st.session_state.muni_activo
    clave_abg_actual = MAPA_MUNI_ARCHIVO_ABG.get(muni_sel, "ABG AREA")
    info_abg = datos_abg_todos.get(clave_abg_actual)

    def _leer_abg_col(col_letra, es_pct=False):
        if not info_abg:
            return "0%" if es_pct else "0"
        idx = _col_excel_a_idx(col_letra)
        vals = info_abg["valores"]
        if idx < len(vals):
            return _formatear_valor_abg(vals[idx], es_porcentaje=es_pct)
        return "0%" if es_pct else "0"

    tiendas_filtradas = (
        ["SFE", "SCA", "GES", "PUN", "GPE", "LAS"]
        if muni_sel == "AREA MONTERREY 2"
        else MAPA_MUNICIPIO_TIENDAS.get(muni_sel, [])
    )

    df_b_view = (
        df_bolsas_mty2[df_bolsas_mty2['TIENDA_CORTA'].isin(tiendas_filtradas)]
        if not df_bolsas_mty2.empty else pd.DataFrame()
    )

    # Filtrado exacto de Quejas por distrito_co -> MUNICIPIO (dtos municipio.xlsx)
    if not df_quejas_mty2.empty:
        df_q_calc = df_quejas_mty2.copy()
        col_dto = "distrito_co" if "distrito_co" in df_q_calc.columns else df_q_calc.columns[46]
        dtos_norm = df_q_calc[col_dto].fillna("").astype(str).str.strip().str.upper()

        if mapa_dto_muni:
            muni_asignado = dtos_norm.map(mapa_dto_muni)
            # Respaldo por central (primeros 3 caracteres) si el distrito aún no figura en el Excel
            sin_match = muni_asignado.isna()
            if sin_match.any() and mapa_central_unico:
                muni_asignado.loc[sin_match] = dtos_norm.loc[sin_match].str[:3].map(mapa_central_unico)

            df_q_calc["MUNI_DTO"] = muni_asignado.fillna("")
            if muni_sel == "AREA MONTERREY 2":
                df_q_view = df_q_calc
            else:
                df_q_view = df_q_calc[df_q_calc["MUNI_DTO"] == muni_sel]
        else:
            df_q_view = df_q_calc[df_q_calc["TIENDA"].isin(tiendas_filtradas)]
    else:
        df_q_view = pd.DataFrame()

    # ========================================================
    # ESTRUCTURA DE 3 COLUMNAS
    # ========================================================
    col_izq, col_centro, col_der = st.columns([1.25, 1.65, 1.1], gap="small")

    # --------------------------------------------------------
    # COLUMNA IZQUIERDA:
    # 1. Resultados -> 2. Inventarios -> 3. Venta por Clase / Portabilidad -> 4. Bajas
    # --------------------------------------------------------
    with col_izq:
        # 1. RESULTADOS (Cols H:L y AD:AG)
        st.markdown(f'<div class="titulo-bloque">{muni_sel} — Resultados</div>', unsafe_allow_html=True)
        df_resultados_abg = pd.DataFrame([
            {"Concepto": "Cierre Mes Venta", "Valor": _leer_abg_col("H")},
            {"Concepto": "Cierre Mes Ant Venta", "Valor": _leer_abg_col("I")},
            {"Concepto": "Cierre Act vs Cierre Ant Ventas", "Valor": _leer_abg_col("J", es_pct=True)},
            {"Concepto": "Año Act Venta", "Valor": _leer_abg_col("K")},
            {"Concepto": "Año Ant Venta", "Valor": _leer_abg_col("L")},
            {"Concepto": "Mes Act Alta", "Valor": _leer_abg_col("AD")},
            {"Concepto": "Mes Act Aa Alta", "Valor": _leer_abg_col("AE")},
            {"Concepto": "Mes Ant Alta", "Valor": _leer_abg_col("AF")},
            {"Concepto": "Mes Act vs Mes Ant Alta", "Valor": _leer_abg_col("AG", es_pct=True)},
        ])
        render_tabla_compacta(df_resultados_abg)

        # 2. INVENTARIOS E INFRAESTRUCTURA (Justo debajo de Resultados)
        st.markdown('<div class="titulo-bloque">Inventarios e Infraestructura</div>', unsafe_allow_html=True)
        fila_excel_1idx = MAPA_MUNI_FILA_8COL.get(muni_sel, 31)
        fila_idx = fila_excel_1idx - 1

        def _celda_8col(col_letra):
            if df_8col is None or fila_idx >= len(df_8col):
                return None
            c_idx = _col_excel_a_idx(col_letra)
            if c_idx >= len(df_8col.columns):
                return None
            return df_8col.iloc[fila_idx, c_idx]

        if muni_sel == "AREA MONTERREY 2":
            denue_val = sum(mapa_denue.values()) if mapa_denue else 0
        else:
            cve_denue = MAPA_MUNI_CLAVE_DENUE.get(muni_sel, "")
            denue_val = mapa_denue.get(cve_denue, 0)

        if df_8col is not None and fila_idx < len(df_8col):
            pdm_mty2 = _formatear_valor_abg(_celda_8col("P"), es_porcentaje=True)
            viviendas = f"{int(round(_a_numero(_celda_8col('T')))):,}"
            casas_ftth = f"{int(round(_a_numero(_celda_8col('AB')))):,}"
            val_y = _a_numero(_celda_8col("Y"))
            suma_vwx = _a_numero(_celda_8col("V")) + _a_numero(_celda_8col("W")) + _a_numero(_celda_8col("X"))
            pct_ftth = f"{(val_y / suma_vwx * 100):.1f}%" if suma_vwx > 0 else "0.0%"
            puertos_ftth = f"{int(round(_a_numero(_celda_8col('AD')))):,}"
            migraciones_pend = f"{int(round(suma_vwx - val_y)):,}"
            mayor_comp = str(_celda_8col("R") or "").strip()
            pdm_comp = _formatear_valor_abg(_celda_8col("S"), es_porcentaje=True)
        else:
            pdm_mty2, viviendas, casas_ftth = "23.0%", "645,992", "406,137"
            val_y, pct_ftth, puertos_ftth, migraciones_pend = 193232, "99.0%", "117,700", "1,011"
            mayor_comp, pdm_comp = "IZZI", "N/D"

        df_inv_final = pd.DataFrame([
            {"Concepto": "Municipios MTY 2", "Dato": "5" if muni_sel == "AREA MONTERREY 2" else "1"},
            {"Concepto": "PDM Monterrey 2", "Dato": pdm_mty2},
            {"Concepto": "Viviendas", "Dato": viviendas},
            {"Concepto": "Casas pasadas FTTH", "Dato": casas_ftth},
            {"Concepto": "INFINITUMS FTTH", "Dato": f"{int(round(val_y)):,}"},
            {"Concepto": "% Clientes FTTH", "Dato": pct_ftth},
            {"Concepto": "Puertos FTTH disp.", "Dato": puertos_ftth},
            {"Concepto": "Migraciones pend.", "Dato": migraciones_pend},
            {"Concepto": "Mercado INEGI DENUE", "Dato": f"{denue_val:,}" if denue_val else "85,355"},
            {"Concepto": "Mayor Competidor", "Dato": mayor_comp},
            {"Concepto": "PDM Competidor", "Dato": pdm_comp},
        ])
        render_tabla_compacta(df_inv_final)

        # 3. VENTA POR CLASE (Cols U:V) y PORTABILIDAD (Cols W:Y)
        sub_c1, sub_c2 = st.columns(2, gap="small")
        with sub_c1:
            st.markdown('<div class="titulo-bloque">Venta por Clase</div>', unsafe_allow_html=True)
            df_clase = pd.DataFrame([
                {"Clase": "Comerciales", "Mes": _leer_abg_col("U")},
                {"Clase": "Residenciales", "Mes": _leer_abg_col("V")},
            ])
            render_tabla_compacta(df_clase)

        with sub_c2:
            st.markdown('<div class="titulo-bloque">Portabilidad</div>', unsafe_allow_html=True)
            df_porta = pd.DataFrame([
                {"Concepto": "Mes Act Porta", "Dato": _leer_abg_col("W")},
                {"Concepto": "Mes Act Donado", "Dato": _leer_abg_col("X")},
                {"Concepto": "Relacion Mes Porta", "Dato": _leer_abg_col("Y", es_pct=True)},
            ])
            render_tabla_compacta(df_porta)

        # 4. BAJAS (Debajo de Venta por Clase y Portabilidad)
        st.markdown('<div class="titulo-bloque">Bajas</div>', unsafe_allow_html=True)
        df_bajas = pd.DataFrame([
            {"Concepto": "Mes Act Baja", "Valor": _leer_abg_col("AP")},
            {"Concepto": "Mes Act Aa Baja", "Valor": _leer_abg_col("AQ")},
            {"Concepto": "Mes Ant Baja", "Valor": _leer_abg_col("AR")},
            {"Concepto": "Mes Act vs Mes Ant Baja", "Valor": _leer_abg_col("AS", es_pct=True)},
            {"Concepto": "Mes Act vs Mismo Mes AA Baja", "Valor": _leer_abg_col("AT", es_pct=True)},
            {"Concepto": "Año Act Baja", "Valor": _leer_abg_col("AX")},
            {"Concepto": "Año Ant Baja", "Valor": _leer_abg_col("AY")},
            {"Concepto": "Año Act vs Año Ant Baja", "Valor": _leer_abg_col("AZ", es_pct=True)},
        ])
        render_tabla_compacta(df_bajas)

    # --------------------------------------------------------
    # COLUMNA CENTRAL:
    # 1. Mapa -> 2. Backlog/COPE -> 3. Top 3 Distritos -> 4. Gráfica Ganancia -> 5. Ganancia Acumulada
    # --------------------------------------------------------
    with col_centro:
        df_coords = pd.DataFrame({
            "CVE_MUN": ["018", "048", "021", "046", "026"],
            "MUNICIPIO": ["GARCIA", "SANTA CATARINA", "ESCOBEDO", "SAN NICOLAS", "GUADALUPE"],
            "lat": [25.811, 25.673, 25.808, 25.741, 25.677],
            "lon": [-100.598, -100.458, -100.326, -100.283, -100.259],
            "Viviendas": [135000, 110000, 145000, 120000, 135992]
        })

        geojson_nl = None
        ruta_repo_geojson = os.path.join(os.path.dirname(os.path.abspath(__file__)), "19mun.json")

        if geojson_file is not None:
            geojson_nl = json.load(geojson_file)
        elif os.path.exists(ruta_repo_geojson):
            with open(ruta_repo_geojson, "r", encoding="utf-8") as f:
                geojson_nl = json.load(f)

        if geojson_nl is not None:
            reemplazos = {
                "Á": "A", "É": "E", "Í": "I", "Ó": "O", "Ú": "U",
                "GENERAL ESCOBEDO": "ESCOBEDO",
                "SAN NICOLAS DE LOS GARZA": "SAN NICOLAS"
            }
            cves_mty2 = {"018", "048", "021", "046", "026"}
            mapa_cve_nombre = dict(zip(df_coords["CVE_MUN"], df_coords["MUNICIPIO"]))
            features_filtradas = []

            centros_ref = {
                "GARCIA": (-100.58, 25.82),
                "SANTA CATARINA": (-100.46, 25.62),
                "ESCOBEDO": (-100.33, 25.81),
                "SAN NICOLAS": (-100.28, 25.74),
                "GUADALUPE": (-100.22, 25.67),
            }

            def _centro_poligono(geom):
                coords = []
                def _extraer(arr):
                    if arr and isinstance(arr[0], (int, float)):
                        coords.append(arr)
                    else:
                        for item in arr:
                            _extraer(item)
                _extraer(geom.get("coordinates", []))
                if not coords:
                    return None
                lons = [c[0] for c in coords]
                lats = [c[1] for c in coords]
                return ((min(lons) + max(lons)) / 2, (min(lats) + max(lats)) / 2)

            for feature in geojson_nl.get("features", []):
                props = feature.get("properties") or {}
                feature["properties"] = props

                cve = str(props.get("CVE_MUN", "")).zfill(3)
                nom = str(props.get("NOMGEO") or props.get("NOM_MUN") or props.get("name") or "").upper().strip()
                for k, v in reemplazos.items():
                    nom = nom.replace(k, v)

                if cve in cves_mty2:
                    props["MUNI_KEY"] = mapa_cve_nombre[cve]
                    features_filtradas.append(feature)
                elif nom in MAPA_MUNICIPIO_TIENDAS:
                    props["MUNI_KEY"] = nom
                    features_filtradas.append(feature)
                elif not props:
                    centro = _centro_poligono(feature.get("geometry", {}))
                    if centro:
                        for m_nom, (rlon, rlat) in centros_ref.items():
                            if abs(centro[0] - rlon) < 0.045 and abs(centro[1] - rlat) < 0.045:
                                props["MUNI_KEY"] = m_nom
                                features_filtradas.append(feature)
                                break

            geojson_mty2 = {"type": "FeatureCollection", "features": features_filtradas}

            fig_mapa = px.choropleth_map(
                df_coords,
                geojson=geojson_mty2,
                locations="MUNICIPIO",
                featureidkey="properties.MUNI_KEY",
                color="MUNICIPIO",
                hover_name="MUNICIPIO",
                map_style="carto-positron",
                zoom=9.1,
                center={"lat": 25.74, "lon": -100.42},
                opacity=0.65,
                height=290
            )
        else:
            fig_mapa = px.scatter_map(
                df_coords,
                lat="lat", lon="lon",
                size="Viviendas",
                color="MUNICIPIO",
                hover_name="MUNICIPIO",
                text="MUNICIPIO",
                map_style="carto-positron",
                zoom=9.1,
                center={"lat": 25.74, "lon": -100.42},
                height=290
            )
            fig_mapa.update_traces(marker=dict(sizemin=18))

        fig_mapa.update_layout(margin=dict(l=0, r=0, t=0, b=0), showlegend=False, clickmode="event+select")

        evento = st.plotly_chart(fig_mapa, width="stretch", on_select="rerun", key=f"mapa_ejecutivo_mty2_{st.session_state.mapa_reset_id}")
        if evento and getattr(evento, "selection", None) and evento.selection.get("points"):
            pt = evento.selection["points"][0]
            muni_clic = pt.get("hovertext") or pt.get("location") or pt.get("text")
            if muni_clic:
                muni_clic = str(muni_clic).upper().strip()
                if muni_clic in MAPA_MUNICIPIO_TIENDAS and muni_clic != st.session_state.muni_activo:
                    st.session_state.muni_activo = muni_clic
                    st.rerun()

        # Backlog por TIENDA + Quejas por COPE
        t_backlog = _tabla_resumen_dilacion_quejas(df_q_view, "TIENDA") if not df_q_view.empty else pd.DataFrame()
        if not df_q_view.empty:
            t_cope = (
                df_q_view.groupby("cope").size()
                .sort_values(ascending=False)
                .rename("FOLIOS")
                .reset_index()
            )
            fila_total_cope = pd.DataFrame([{
                "cope": "Total",
                "FOLIOS": int(t_cope["FOLIOS"].sum())
            }])
            t_cope = pd.concat([t_cope, fila_total_cope], ignore_index=True)
        else:
            t_cope = pd.DataFrame()

        if not t_backlog.empty or not t_cope.empty:
            sub_b1, sub_b2 = st.columns([1.3, 0.9], gap="small")
            with sub_b1:
                if not t_backlog.empty:
                    st.markdown('<div class="titulo-bloque">1️⃣ Backlog por TIENDA y dilación</div>', unsafe_allow_html=True)
                    render_tabla_compacta(t_backlog)
            with sub_b2:
                if not t_cope.empty:
                    st.markdown('<div class="titulo-bloque">🚩 Quejas por COPE</div>', unsafe_allow_html=True)
                    render_tabla_compacta(t_cope)

        # Top 3 Distritos por Zona
        if not df_q_view.empty:
            zonas_con_datos = []
            for z_nom in ["ANAHUAC", "LA FE-ESTADIO", "ESCOBEDO"]:
                sub_z = df_q_view[df_q_view["zona"] == z_nom]
                if not sub_z.empty:
                    top3_z = (
                        sub_z.groupby("distrito_co").size()
                        .sort_values(ascending=False).head(3)
                        .rename("cant").reset_index()
                        .rename(columns={"distrito_co": "distrito"})
                    )
                    top3_z["distrito"] = top3_z["distrito"].replace("", "SIN DIST.").fillna("SIN DIST.")
                    zonas_con_datos.append((z_nom, top3_z))

            if zonas_con_datos:
                st.markdown('<div class="titulo-bloque">Top 3 Distritos por Zona</div>', unsafe_allow_html=True)
                cols_z = st.columns(len(zonas_con_datos), gap="small")
                for cz, (z_nom, df_z_tabla) in zip(cols_z, zonas_con_datos):
                    with cz:
                        st.markdown(f'<div class="sub-bloque">{z_nom}</div>', unsafe_allow_html=True)
                        render_tabla_compacta(df_z_tabla, mini=True)

        # Gráfica Ganancia Mensual (BC:BL) debajo de las tablas por zonas
        st.markdown(f'<div class="titulo-bloque">Ganancia Mensual — {muni_sel}</div>', unsafe_allow_html=True)
        cols_ganancia = ["BC", "BD", "BE", "BF", "BG", "BH", "BI", "BJ", "BK", "BL"]
        nombres_default = [
            "Enero", "Febrero", "Marzo",
            "Abril", "Mayo", "Junio",
            "Julio", "Agosto", "Septiembre",
            "Octubre"
        ]
        datos_graf = []
        for i, col_l in enumerate(cols_ganancia):
            idx = _col_excel_a_idx(col_l)
            etiqueta_mes = nombres_default[i]
            valor_num = 0.0
            if info_abg:
                if idx < len(info_abg["titulos"]) and pd.notna(info_abg["titulos"][idx]):
                    t_str = str(info_abg["titulos"][idx]).strip()
                    if t_str:
                        # Acortamos "Enero Ganancia" -> "Enero" para que quepa limpio en el centro
                        etiqueta_mes = t_str.replace(" Ganancia", "").replace(" GANANCIA", "").strip()
                if idx < len(info_abg["valores"]) and pd.notna(info_abg["valores"][idx]):
                    try:
                        valor_num = float(str(info_abg["valores"][idx]).replace(",", ""))
                    except ValueError:
                        valor_num = 0.0
            datos_graf.append({
                "Mes": etiqueta_mes,
                "Ganancia": int(round(valor_num)),
                "Etiqueta": f"{int(round(valor_num)):,}"
            })

        df_ganancia_graf = pd.DataFrame(datos_graf)
        fig_gan = px.line(
            df_ganancia_graf,
            x="Mes",
            y="Ganancia",
            text="Etiqueta",
            markers=True,
            height=210
        )
        fig_gan.update_traces(
            line=dict(color="#156082", width=2.5),
            marker=dict(size=7, color="#156082"),
            textposition="top center",
            textfont=dict(size=10, color="#333333")
        )
        fig_gan.update_layout(
            margin=dict(l=10, r=20, t=20, b=10),
            xaxis_title=None,
            yaxis_title=None,
            plot_bgcolor="white",
            yaxis=dict(gridcolor="#e0e0e0", zeroline=True, zerolinecolor="#999999", tickfont=dict(size=10)),
            xaxis=dict(showgrid=False, tickfont=dict(size=10))
        )
        st.plotly_chart(fig_gan, width="stretch", key="grafica_ganancia_mty2")

        # Tabla Ganancia Acumulada (BA:BB) justo debajo de la gráfica
        st.markdown('<div class="titulo-bloque">Ganancia Acumulada</div>', unsafe_allow_html=True)
        df_gan_anual = pd.DataFrame([
            {"Concepto": "Año Act Ganancia", "Valor": _leer_abg_col("BA")},
            {"Concepto": "Año Ant Ganancia", "Valor": _leer_abg_col("BB")},
        ])
        render_tabla_compacta(df_gan_anual)

    # --------------------------------------------------------
    # COLUMNA DERECHA:
    # 1. CANAL (Venta del Mes) -> 2. Bolsa Área -> 3. Bolsa por Canal
    # --------------------------------------------------------
    with col_der:
        # 1. CANAL — Resultado por Canal de Venta (Cols N:T)
        st.markdown('<div class="titulo-bloque">CANAL (Venta del Mes)</div>', unsafe_allow_html=True)
        canales_abg_cols = [
            ("Fielders Mes", "N"),
            ("Telmex Mes", "O"),
            ("Cat Mes", "P"),
            ("T2P Mes", "Q"),
            ("Call Center Mes", "R"),
            ("Ceico Mes", "S"),
            ("Otros Mes", "T"),
        ]
        filas_canal_venta = []
        total_canal_venta = 0.0
        for etiqueta, col_l in canales_abg_cols:
            raw_v = 0.0
            if info_abg:
                idx = _col_excel_a_idx(col_l)
                if idx < len(info_abg["valores"]) and pd.notna(info_abg["valores"][idx]):
                    try:
                        raw_v = float(str(info_abg["valores"][idx]).replace(",", ""))
                    except ValueError:
                        raw_v = 0.0
            total_canal_venta += raw_v
            filas_canal_venta.append({"Canal": etiqueta, "Ventas": int(round(raw_v)), "_raw": raw_v})

        df_canal_venta = pd.DataFrame(filas_canal_venta)
        df_canal_venta["%"] = df_canal_venta["_raw"].apply(
            lambda x: f"{(x / total_canal_venta * 100):.0f}%" if total_canal_venta > 0 else "0%"
        )
        render_tabla_compacta(df_canal_venta[["Canal", "Ventas", "%"]])

        # 2. BOLSA ÁREA (Justo debajo de CANAL Venta del Mes)
        if not df_b_view.empty and "ESTATUS_AGR_N2" in df_b_view.columns:
            estatus_excluir = [
                "10 NO VENTAS + CD",
                "7. ASPECTOS TÉCNICOS",
                "7. ASPECTOS TECNICOS"
            ]
            df_6m_p = df_b_view[
                (df_b_view["ULTIMOS_6_MESES"] == "SI") &
                (~df_b_view["ESTATUS_AGR_N2"].isin(estatus_excluir))
            ]
            t_bolsa = (
                df_6m_p.groupby("ESTATUS_AGR_N2").size()
                .rename("Total").reset_index()
                .rename(columns={"ESTATUS_AGR_N2": "ESTATUS_AGR"})
            )
            if not t_bolsa.empty:
                st.markdown('<div class="titulo-bloque">Bolsa Área</div>', unsafe_allow_html=True)
                render_tabla_compacta(t_bolsa)

        # 3. BOLSA POR CANAL (Debajo de Bolsa Área - Solo Bolsa 5: Instaladores)
        if not df_b_view.empty and "CANAL" in df_b_view.columns and "ESTATUS_AGR_N1" in df_b_view.columns:
            df_bolsa5_canal = df_b_view[
                df_b_view["ESTATUS_AGR_N1"].astype(str).str.strip().str.upper() == "5 EN PROCESO (INSTALADORES)"
            ]
            df_can_bolsa = df_bolsa5_canal.groupby("CANAL").size().sort_values(ascending=False).rename("FOLIOS").reset_index()
            if not df_can_bolsa.empty:
                st.markdown('<div class="titulo-bloque">Bolsa 5 por Canal</div>', unsafe_allow_html=True)
                total_c = df_can_bolsa["FOLIOS"].sum()
                df_can_bolsa["%"] = (df_can_bolsa["FOLIOS"] / total_c * 100).round(0).astype(int).astype(str) + "%"
                render_tabla_compacta(df_can_bolsa)
# ============================================================
# 6. RUTEO PRINCIPAL
# ============================================================

if seleccion == "Resultados Diarios":
    mostrar_resultados_diarios()

elif seleccion == "Reporte Telcel":
    mostrar_reporte_telcel()

elif seleccion == "Tablero Bolsas":
    mostrar_tablero_bolsas()

elif seleccion == "Reporte Quejas":
    mostrar_reporte_quejas()

elif seleccion == "Presentacion Ejecutiva":
    mostrar_presentacion_ejecutiva()
