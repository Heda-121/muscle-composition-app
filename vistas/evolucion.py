import matplotlib.pyplot as plt  # Importa Matplotlib para graficar tendencias longitudinales
import pandas as pd  # Importa Pandas para ordenar y manipular fechas y series
import streamlit as st  # Importa Streamlit para los componentes visuales de la vista

SEGMENTOS = [  # Columnas y etiquetas de bioimpedancia segmental de la hoja Evaluaciones
    ("estado_tronco", "Tronco"),
    ("estado_brazo_izq", "Brazo izq."),
    ("estado_brazo_der", "Brazo der."),
    ("estado_pierna_izq", "Pierna izq."),
    ("estado_pierna_der", "Pierna der."),
]

METRICAS = [  # Configuración: (etiqueta, columna_excel, decimales, unidad, delta_color)
    ("Peso (kg)", "peso_kg", 1, " kg", "off"),
    ("% Grasa", "porcentaje_grasa", 1, "%", "inverse"),
    ("Masa muscular (kg)", "masa_muscular_kg", 1, " kg", "normal"),
    ("Agua corporal (%)", "agua_corporal_pct", 1, "%", "off"),
    ("Grasa visceral", "grasa_visceral", 0, "", "inverse"),
]


def _delta(actual, anterior, dec: int, unidad: str):  # Calcula la variación respecto a la evaluación previa
    if pd.isna(actual) or pd.isna(anterior):  # Si falta alguna medición, no muestra delta
        return None
    return f"{float(actual) - float(anterior):+.{dec}f}{unidad}"  # Formatea con signo (+ o -) y decimales


def mostrar(  # Función principal invocada desde app.py para la vista Evolución
    df_pacientes: pd.DataFrame,
    df_eval: pd.DataFrame,
    paciente: pd.Series,
    eval_paciente: pd.DataFrame,
    ruta_excel: str,
) -> None:
    st.subheader(f"📈 Evolución — {paciente.get('nombre_completo', 'Paciente')}")  # Encabezado con nombre del paciente
    st.caption(  # Datos básicos del paciente activo
        f"Disciplina: {paciente.get('disciplina_deportiva', '—')} | "
        f"Edad: {paciente.get('edad', '—')} años | "
        f"Estatura: {paciente.get('estatura_cm', '—')} cm"
    )

    if eval_paciente.empty:  # Valida si el paciente aún no tiene registros en Evaluaciones
        st.info("Este paciente aún no tiene evaluaciones. Registra una en **Nueva Evaluación**.")
        return

    df_hist = eval_paciente.copy()  # Copia el historial para no mutar el DataFrame original
    df_hist["fecha_dt"] = pd.to_datetime(df_hist["fecha_evaluacion"], errors="coerce")  # Convierte fechas a datetime
    df_hist = df_hist.sort_values(["fecha_dt", "id_evaluacion"]).reset_index(drop=True)  # Ordena cronológicamente

    ultima = df_hist.iloc[-1]  # Última evaluación registrada
    anterior = df_hist.iloc[-2] if len(df_hist) >= 2 else None  # Evaluación anterior para comparar cambios

    st.markdown("#### Resumen de última evaluación")  # Tarjetas superiores con métricas y variación
    for col_st, (etq, campo, dec, uni, d_color) in zip(st.columns(len(METRICAS)), METRICAS):
        val = ultima.get(campo)  # Valor actual de la métrica
        val_ant = anterior.get(campo) if anterior is not None else None  # Valor previo si existe
        texto_val = "—" if pd.isna(val) else (f"{int(val)}" if dec == 0 else f"{float(val):.{dec}f}{uni}")
        col_st.metric(etq, texto_val, _delta(val, val_ant, dec, uni), delta_color=d_color)

    st.divider()  # Separador visual
    st.markdown("#### Tendencia longitudinal")  # Sección de gráficas históricas
    opciones_graf = {etq: campo for etq, campo, _, _, _ in METRICAS}  # Diccionario etiqueta -> columna
    seleccion = st.multiselect(  # Permite elegir qué variables graficar
        "Variables a graficar:",
        options=list(opciones_graf.keys()),
        default=["Peso (kg)", "Masa muscular (kg)", "% Grasa"],
    )

    if seleccion:  # Dibuja un subgráfico por variable para no aplastar escalas distintas
        fig, axes = plt.subplots(1, len(seleccion), figsize=(5 * len(seleccion), 4), squeeze=False)  # Crea paneles horizontales
        eje_x = df_hist["fecha_dt"].dt.strftime("%Y-%m-%d")  # Etiquetas de fecha en el eje horizontal

        for idx, etq in enumerate(seleccion):  # Recorre cada variable seleccionada
            ax = axes[0][idx]  # Selecciona el subgráfico correspondiente
            campo = opciones_graf[etq]  # Obtiene el nombre de columna en el DataFrame
            if campo in df_hist.columns:  # Verifica que la columna exista
                serie = pd.to_numeric(df_hist[campo], errors="coerce")  # Convierte valores a numérico
                ax.plot(eje_x, serie, marker="o", linewidth=2.2, label=etq)  # Traza la curva con marcadores
                for x_val, y_val in zip(eje_x, serie):  # Agrega el valor numérico sobre cada punto
                    if pd.notna(y_val):
                        ax.annotate(f"{y_val:.1f}", (x_val, y_val), textcoords="offset points", xytext=(0, 7), ha="center", fontsize=8)

                if serie.notna().any():  # Ajusta el zoom del eje Y al rango real de la variable
                    margen = max((serie.max() - serie.min()) * 0.2, 0.3)
                    ax.set_ylim(serie.min() - margen, serie.max() + margen)

            ax.set_title(etq)  # Título del subgráfico
            ax.set_xlabel("Fecha")  # Etiqueta eje X
            ax.grid(True, linestyle="--", alpha=0.4)  # Cuadrícula suave de apoyo
            ax.tick_params(axis="x", rotation=25)  # Rota las fechas para evitar choques

        fig.suptitle(f"Evolución — {paciente.get('nombre_completo', 'Paciente')}")  # Título general de la figura
        fig.tight_layout()  # Ajusta márgenes y separación entre gráficos
        st.pyplot(fig)  # Renderiza la figura en Streamlit
        plt.close(fig)  # Libera memoria de la figura

    st.divider()  # Separador visual
    st.markdown("#### Bioimpedancia segmental (última medición)")  # Estados por segmento corporal
    for col_st, (campo_seg, etq_seg) in zip(st.columns(len(SEGMENTOS)), SEGMENTOS):
        estado = ultima.get(campo_seg)  # Estado más reciente (ej. Optimo, Atencion, Retencion, Alerta)
        col_st.metric(etq_seg, estado if pd.notna(estado) else "—")

    st.divider()  # Separador visual
    st.markdown("#### Historial completo")  # Tabla con todas las evaluaciones del paciente
    cols_base = ["id_evaluacion", "fecha_evaluacion"] + [m[1] for m in METRICAS] + [s[0] for s in SEGMENTOS] + ["observaciones"]
    cols_finales = [c for c in cols_base if c in df_hist.columns]  # Filtra columnas presentes en el Excel
    st.dataframe(  # Muestra las evaluaciones de la más reciente a la más antigua
        df_hist[cols_finales].sort_values("fecha_evaluacion", ascending=False),
        use_container_width=True,
        hide_index=True,
    )