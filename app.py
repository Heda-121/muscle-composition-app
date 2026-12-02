import streamlit as st
import pandas as pd
from estilos import aplicar_estilos
from vistas import inicio, pacientes, nueva_evaluacion, evolucion

# 1. Configuración general de la página
st.set_page_config(
    page_title="LexCorpus | Composición Corporal",
    page_icon="🧬",
    layout="wide"
)
aplicar_estilos()

RUTA_EXCEL = "base_datos_composicion_corporal.xlsx"


@st.cache_data
def cargar_datos(ruta_excel: str):
    df_p = (
        pd.read_excel(ruta_excel, sheet_name="Pacientes", header=3)
        .dropna(subset=["id_paciente"])
        .reset_index(drop=True)
    )
    df_e = (
        pd.read_excel(ruta_excel, sheet_name="Evaluaciones", header=3)
        .dropna(subset=["id_evaluacion"])
        .reset_index(drop=True)
    )
    return df_p, df_e


# 2. Lectura en caché de la base de datos
df_pacientes, df_eval = cargar_datos(RUTA_EXCEL)

# 3. Menú lateral de navegación
st.sidebar.title("🧬 LexCorpus")
st.sidebar.caption("Control de Composición Corporal")
st.sidebar.divider()

vista_actual = st.sidebar.radio(
    "Navegación:",
    options=["Inicio", "Pacientes", "Nueva Evaluación", "Evolución"]
)
st.sidebar.divider()

# 4. Barra superior con título y buscador predictivo
col_titulo, col_buscador = st.columns([3, 2])

with col_titulo:
    st.title("Control de Composición Corporal")

# Protección si la base de datos inicia vacía (0 pacientes)
if df_pacientes.empty:
    with col_buscador:
        st.info("👋 Base de datos vacía. Registra el primer paciente para comenzar.")
    st.divider()
    if vista_actual != "Pacientes":
        st.warning("👈 Selecciona **Pacientes** en el menú lateral para registrar tu primer paciente.")
        st.stop()
    pacientes.mostrar(df_pacientes, df_eval, None, df_eval, RUTA_EXCEL)
    st.stop()

# Sincroniza el paciente activo en sesión para conservarlo al cambiar de vista o crear uno nuevo
ids_validos = df_pacientes["id_paciente"].astype(int).tolist()
if "paciente_activo_id" not in st.session_state or st.session_state["paciente_activo_id"] not in ids_validos:
    st.session_state["paciente_activo_id"] = ids_validos[0]

idx_por_defecto = ids_validos.index(st.session_state["paciente_activo_id"])

with col_buscador:
    indice = st.selectbox(
        "Paciente activo (escribe nombre, documento o deporte):",
        options=df_pacientes.index,
        index=idx_por_defecto,
        format_func=lambda i: (
            f"{df_pacientes.loc[i, 'nombre_completo']} — "
            f"Doc: {str(df_pacientes.loc[i, 'documento']).replace('.0', '')} "
            f"({df_pacientes.loc[i, 'disciplina_deportiva']})"
        )
    )

# 5. Datos filtrados del paciente activo
paciente = df_pacientes.loc[indice]
st.session_state["paciente_activo_id"] = int(paciente["id_paciente"])
eval_paciente = df_eval[df_eval["id_paciente"] == paciente["id_paciente"]]

st.sidebar.markdown(
    f"""
    <div class="ficha-sidebar">
        <div style="color:#94a3b8; font-size:11px; text-transform:uppercase; letter-spacing:0.5px;">Paciente Activo</div>
        <div style="color:#f8fafc; font-weight:700; font-size:15px; margin-bottom:4px;">{paciente['nombre_completo']}</div>
        <div>🏅 {paciente['disciplina_deportiva']}</div>
        <div>📋 {len(eval_paciente)} evaluaciones</div>
    </div>
    """,
    unsafe_allow_html=True
)

st.divider()

# 6. Enrutamiento a la vista seleccionada
if vista_actual == "Inicio":
    inicio.mostrar(df_pacientes, df_eval, paciente, eval_paciente, RUTA_EXCEL)
elif vista_actual == "Pacientes":
    pacientes.mostrar(df_pacientes, df_eval, paciente, eval_paciente, RUTA_EXCEL)
elif vista_actual == "Nueva Evaluación":
    nueva_evaluacion.mostrar(df_pacientes, df_eval, paciente, eval_paciente, RUTA_EXCEL)
elif vista_actual == "Evolución":
    evolucion.mostrar(df_pacientes, df_eval, paciente, eval_paciente, RUTA_EXCEL)