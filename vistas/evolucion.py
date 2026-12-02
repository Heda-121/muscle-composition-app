import math
import matplotlib.pyplot as plt
import openpyxl
import pandas as pd
import streamlit as st

SEGMENTOS = [
    ("estado_tronco", "Tronco"),
    ("estado_brazo_izq", "Brazo izq."),
    ("estado_brazo_der", "Brazo der."),
    ("estado_pierna_izq", "Pierna izq."),
    ("estado_pierna_der", "Pierna der."),
]

METRICAS = [
    ("Peso (kg)", "peso_kg", 1, " kg", "off"),
    ("% Grasa", "porcentaje_grasa", 1, "%", "inverse"),
    ("Masa muscular (kg)", "masa_muscular_kg", 1, " kg", "normal"),
    ("Agua corporal (%)", "agua_corporal_pct", 1, "%", "off"),
    ("Grasa visceral", "grasa_visceral", 0, "", "inverse"),
]

COLORES_LINEA = {
    "Peso (kg)": "#38BDF8",
    "% Grasa": "#F59E0B",
    "Masa muscular (kg)": "#10B981",
    "Agua corporal (%)": "#60A5FA",
    "Grasa visceral": "#F43F5E",
}

BADGES_ESTADO = {
    "Optimo": ("#10B981", "rgba(16, 185, 129, 0.14)", "🟢 Óptimo"),
    "Atencion": ("#F59E0B", "rgba(245, 158, 11, 0.14)", "🟡 Atención"),
    "Alerta": ("#EF4444", "rgba(239, 68, 68, 0.14)", "🔴 Alerta"),
    "Retencion": ("#3B82F6", "rgba(59, 130, 246, 0.14)", "🔵 Retención"),
}


def _delta(actual, anterior, dec: int, unidad: str):
    if pd.isna(actual) or pd.isna(anterior):
        return None
    return f"{float(actual) - float(anterior):+.{dec}f}{unidad}"


def mostrar(
    df_pacientes: pd.DataFrame,
    df_eval: pd.DataFrame,
    paciente: pd.Series,
    eval_paciente: pd.DataFrame,
    ruta_excel: str,
) -> None:
    st.subheader(f"📈 Evolución — {paciente.get('nombre_completo', 'Paciente')}")
    st.caption(
        f"Disciplina: {paciente.get('disciplina_deportiva', '—')} | "
        f"Edad: {paciente.get('edad', '—')} años | "
        f"Estatura: {paciente.get('estatura_cm', '—')} cm"
    )

    if eval_paciente.empty:
        st.info("Este paciente aún no tiene evaluaciones. Registra una en **Nueva Evaluación**.")
        return

    df_hist = eval_paciente.copy()
    df_hist["fecha_dt"] = pd.to_datetime(df_hist["fecha_evaluacion"], errors="coerce")
    df_hist = df_hist.sort_values(["fecha_dt", "id_evaluacion"]).reset_index(drop=True)

    ultima = df_hist.iloc[-1]
    anterior = df_hist.iloc[-2] if len(df_hist) >= 2 else None

    st.markdown("#### Resumen de última evaluación")
    for col_st, (etq, campo, dec, uni, d_color) in zip(st.columns(len(METRICAS)), METRICAS):
        val = ultima.get(campo)
        val_ant = anterior.get(campo) if anterior is not None else None
        texto_val = "—" if pd.isna(val) else (f"{int(val)}" if dec == 0 else f"{float(val):.{dec}f}{uni}")
        col_st.metric(etq, texto_val, _delta(val, val_ant, dec, uni), delta_color=d_color)

    st.divider()
    st.markdown("#### Tendencia longitudinal")
    opciones_graf = {etq: campo for etq, campo, _, _, _ in METRICAS}
    seleccion = st.multiselect(
        "Variables a graficar:",
        options=list(opciones_graf.keys()),
        default=["Peso (kg)", "Masa muscular (kg)", "% Grasa"],
    )

    if seleccion:
        n_cols = min(len(seleccion), 3)
        n_rows = math.ceil(len(seleccion) / n_cols)
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(5.2 * n_cols, 3.8 * n_rows), squeeze=False)
        fig.patch.set_facecolor("#131C31")

        eje_x = df_hist["fecha_dt"].dt.strftime("%Y-%m-%d")

        for idx, etq in enumerate(seleccion):
            fila_ax, col_ax = divmod(idx, n_cols)
            ax = axes[fila_ax][col_ax]
            ax.set_facecolor("#0B1120")

            campo = opciones_graf[etq]
            color_curva = COLORES_LINEA.get(etq, "#10B981")

            if campo in df_hist.columns:
                serie = pd.to_numeric(df_hist[campo], errors="coerce")
                ax.plot(eje_x, serie, marker="o", markersize=6, linewidth=2.4, color=color_curva)
                ax.fill_between(eje_x, serie, serie.min(), color=color_curva, alpha=0.10)

                for x_val, y_val in zip(eje_x, serie):
                    if pd.notna(y_val):
                        ax.annotate(
                            f"{y_val:.1f}",
                            (x_val, y_val),
                            textcoords="offset points",
                            xytext=(0, 8),
                            ha="center",
                            fontsize=8.5,
                            fontweight="bold",
                            color="#F8FAFC"
                        )

                if serie.notna().any():
                    margen = max((serie.max() - serie.min()) * 0.25, 0.4)
                    ax.set_ylim(serie.min() - margen, serie.max() + margen * 1.3)

            ax.set_title(etq, color="#F8FAFC", fontsize=11, fontweight="bold", pad=10)
            ax.tick_params(axis="x", colors="#94A3B8", rotation=25, labelsize=8.5)
            ax.tick_params(axis="y", colors="#94A3B8", labelsize=8.5)
            ax.grid(True, linestyle="--", alpha=0.25, color="#475569")
            for spine in ["top", "right"]:
                ax.spines[spine].set_visible(False)
            for spine in ["bottom", "left"]:
                ax.spines[spine].set_color("#334155")

        for idx_vacio in range(len(seleccion), n_rows * n_cols):
            fila_ax, col_ax = divmod(idx_vacio, n_cols)
            axes[fila_ax][col_ax].set_visible(False)

        fig.suptitle(
            f"Evolución Clínica — {paciente.get('nombre_completo', 'Paciente')}",
            color="#F8FAFC",
            fontsize=13,
            fontweight="bold"
        )
        fig.tight_layout()
        st.pyplot(fig)
        plt.close(fig)

    st.divider()
    st.markdown("#### Bioimpedancia segmental (última medición)")
    for col_st, (campo_seg, etq_seg) in zip(st.columns(len(SEGMENTOS)), SEGMENTOS):
        estado = str(ultima.get(campo_seg, "—"))
        borde, fondo, texto_badge = BADGES_ESTADO.get(estado, ("#64748B", "#131C31", estado))
        col_st.markdown(
            f"""
            <div style="background:{fondo}; border:1px solid {borde}; border-radius:10px; padding:12px; text-align:center;">
                <div style="font-size:12px; color:#CBD5E1; margin-bottom:4px;">{etq_seg}</div>
                <div style="font-size:14px; font-weight:700; color:#F8FAFC;">{texto_badge}</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.divider()
    st.markdown("#### Historial completo")
    cols_base = ["id_evaluacion", "fecha_evaluacion"] + [m[1] for m in METRICAS] + [s[0] for s in SEGMENTOS] + ["observaciones"]
    cols_finales = [c for c in cols_base if c in df_hist.columns]
    df_tabla = df_hist[cols_finales].sort_values("fecha_evaluacion", ascending=False).copy()
    df_tabla["fecha_evaluacion"] = pd.to_datetime(df_tabla["fecha_evaluacion"], errors="coerce").dt.strftime("%Y-%m-%d")

    st.dataframe(
        df_tabla,
        use_container_width=True,
        hide_index=True,
        column_config={
            "id_evaluacion": st.column_config.NumberColumn("ID", width="small"),
            "fecha_evaluacion": st.column_config.TextColumn("Fecha"),
            "peso_kg": st.column_config.NumberColumn("Peso", format="%.1f kg"),
            "porcentaje_grasa": st.column_config.NumberColumn("Grasa", format="%.1f %%"),
            "masa_muscular_kg": st.column_config.NumberColumn("Músculo", format="%.1f kg"),
            "agua_corporal_pct": st.column_config.NumberColumn("Agua", format="%.1f %%"),
            "grasa_visceral": st.column_config.NumberColumn("Visceral"),
            "estado_tronco": st.column_config.TextColumn("Tronco"),
            "estado_brazo_izq": st.column_config.TextColumn("Brazo Izq."),
            "estado_brazo_der": st.column_config.TextColumn("Brazo Der."),
            "estado_pierna_izq": st.column_config.TextColumn("Pierna Izq."),
            "estado_pierna_der": st.column_config.TextColumn("Pierna Der."),
            "observaciones": st.column_config.TextColumn("Observaciones"),
        }
    )

    with st.expander("🗑️ Eliminar una evaluación errónea", expanded=False):
        opciones_borrar = df_tabla.to_dict("records")
        sel_borrar = st.selectbox(
            "Selecciona la evaluación a eliminar:",
            options=opciones_borrar,
            format_func=lambda r: f"ID #{int(r['id_evaluacion'])} — Fecha: {r['fecha_evaluacion']} (Peso: {r['peso_kg']} kg)"
        )
        confirmar = st.checkbox("Confirmo que deseo eliminar permanentemente este registro.")
        if st.button("Eliminar evaluación", disabled=not confirmar):
            try:
                wb = openpyxl.load_workbook(ruta_excel)
                ws = wb["Evaluaciones"]
                id_objetivo = int(sel_borrar["id_evaluacion"])
                for fila in range(5, ws.max_row + 1):
                    val_celda = ws.cell(row=fila, column=1).value
                    if val_celda is not None and int(val_celda) == id_objetivo:
                        ws.delete_rows(fila, 1)
                        break
                wb.save(ruta_excel)
                st.toast(f"🗑️ Evaluación #{id_objetivo} eliminada.", icon="✅")
                st.cache_data.clear()
                st.rerun()
            except PermissionError:
                st.error("❌ Cierra el archivo Excel antes de eliminar el registro.")