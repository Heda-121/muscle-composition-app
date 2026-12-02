from datetime import date
import openpyxl
import pandas as pd
import streamlit as st

OPCIONES_ESTADO = ["Optimo", "Atencion", "Retencion", "Alerta"]


def _generar_nuevo_id(df_eval: pd.DataFrame) -> int:
    if df_eval.empty or "id_evaluacion" not in df_eval.columns:
        return 1
    ids_numericos = pd.to_numeric(df_eval["id_evaluacion"], errors="coerce").dropna()
    return int(ids_numericos.max()) + 1 if not ids_numericos.empty else 1


def _guardar_en_excel(ruta_excel: str, nombre_hoja: str, nueva_fila: dict, fila_encabezado: int = 4) -> None:
    wb = openpyxl.load_workbook(ruta_excel)
    ws = wb[nombre_hoja]

    encabezados = {
        str(ws.cell(row=fila_encabezado, column=col).value).strip(): col
        for col in range(1, ws.max_column + 1)
        if ws.cell(row=fila_encabezado, column=col).value is not None
    }

    fila_destino = fila_encabezado + 1
    while ws.cell(row=fila_destino, column=1).value not in (None, ""):
        fila_destino += 1

    for campo, valor in nueva_fila.items():
        if campo in encabezados:
            ws.cell(row=fila_destino, column=encabezados[campo], value=valor)

    wb.save(ruta_excel)


def mostrar(
    df_pacientes: pd.DataFrame,
    df_eval: pd.DataFrame,
    paciente: pd.Series,
    eval_paciente: pd.DataFrame,
    ruta_excel: str,
) -> None:
    st.subheader("📝 Nueva Evaluación de Composición Corporal")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Paciente", paciente.get("nombre_completo", "—"))
    c2.metric("Disciplina", paciente.get("disciplina_deportiva", "—"))
    c3.metric("Estatura", f"{paciente.get('estatura_cm', '—')} cm")
    c4.metric("Evaluaciones previas", len(eval_paciente))

    st.divider()

    # Precarga automática con la última medición del paciente si existe historial
    if not eval_paciente.empty:
        ultima = eval_paciente.sort_values("fecha_evaluacion").iloc[-1]
        def_peso = min(max(float(ultima["peso_kg"]), 20.0), 250.0)
        def_grasa = min(max(float(ultima["porcentaje_grasa"]), 1.0), 70.0)
        def_musculo = min(max(float(ultima["masa_muscular_kg"]), 5.0), 150.0)
        def_agua = min(max(float(ultima["agua_corporal_pct"]), 20.0), 85.0)
        def_visceral = min(max(int(ultima["grasa_visceral"]), 1), 60)
    else:
        def_peso, def_grasa, def_musculo, def_agua, def_visceral = 70.0, 18.0, 35.0, 58.0, 4

    id_automatico = _generar_nuevo_id(df_eval)

    with st.form(f"form_nueva_evaluacion_{int(paciente['id_paciente'])}", clear_on_submit=False):
        st.markdown("#### 1. Datos generales y composición")
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.number_input(
                "ID Evaluación (automático)",
                value=id_automatico,
                step=1,
                disabled=True,
                help="ID numérico asignado automáticamente de forma consecutiva."
            )
        with col2:
            fecha_eval = st.date_input(
                "Fecha de evaluación",
                value=date.today(),
                max_value=date.today(),
                format="DD/MM/YYYY"
            )
        with col3:
            peso_kg = st.number_input("Peso corporal (kg)", min_value=20.0, max_value=250.0, value=def_peso, step=0.1, format="%.1f")
        with col4:
            porcentaje_grasa = st.number_input("Porcentaje grasa (%)", min_value=1.0, max_value=70.0, value=def_grasa, step=0.1, format="%.1f")

        col5, col6, col7 = st.columns(3)
        with col5:
            masa_muscular_kg = st.number_input("Masa muscular (kg)", min_value=5.0, max_value=150.0, value=def_musculo, step=0.1, format="%.1f")
        with col6:
            agua_corporal_pct = st.number_input("Agua corporal (%)", min_value=20.0, max_value=85.0, value=def_agua, step=0.1, format="%.1f")
        with col7:
            grasa_visceral = st.number_input("Grasa visceral", min_value=1, max_value=60, value=def_visceral, step=1)

        st.markdown("#### 2. Bioimpedancia segmental (estado)")
        s1, s2, s3, s4, s5 = st.columns(5)
        with s1:
            estado_tronco = st.selectbox("Tronco", OPCIONES_ESTADO, index=0)
        with s2:
            estado_brazo_izq = st.selectbox("Brazo izq.", OPCIONES_ESTADO, index=0)
        with s3:
            estado_brazo_der = st.selectbox("Brazo der.", OPCIONES_ESTADO, index=0)
        with s4:
            estado_pierna_izq = st.selectbox("Pierna izq.", OPCIONES_ESTADO, index=0)
        with s5:
            estado_pierna_der = st.selectbox("Pierna der.", OPCIONES_ESTADO, index=0)

        observaciones = st.text_area(
            "Observaciones",
            placeholder="Ej. Incremento sostenido de masa muscular esquelética..."
        )

        submitted = st.form_submit_button("💾 Guardar evaluación", type="primary")

    if submitted:
        masa_grasa_kg = float(peso_kg) * (float(porcentaje_grasa) / 100.0)
        if (masa_grasa_kg + float(masa_muscular_kg)) >= float(peso_kg):
            st.error(
                f"⚠️ **Inconsistencia fisiológica:** La suma de masa grasa ({masa_grasa_kg:.1f} kg) "
                f"y masa muscular ({masa_muscular_kg:.1f} kg) iguala o supera el peso total ({peso_kg:.1f} kg)."
            )
            return

        df_eval_actual = pd.read_excel(ruta_excel, sheet_name="Evaluaciones", header=3).dropna(subset=["id_evaluacion"])
        id_final = _generar_nuevo_id(df_eval_actual)

        nueva_fila = {
            "id_evaluacion": id_final,
            "id_paciente": int(paciente["id_paciente"]),
            "fecha_evaluacion": fecha_eval.isoformat(),
            "peso_kg": float(peso_kg),
            "porcentaje_grasa": float(porcentaje_grasa),
            "masa_muscular_kg": float(masa_muscular_kg),
            "agua_corporal_pct": float(agua_corporal_pct),
            "grasa_visceral": int(grasa_visceral),
            "estado_tronco": estado_tronco,
            "estado_brazo_izq": estado_brazo_izq,
            "estado_brazo_der": estado_brazo_der,
            "estado_pierna_izq": estado_pierna_izq,
            "estado_pierna_der": estado_pierna_der,
            "observaciones": observaciones.strip() if observaciones.strip() else "Evaluación de control registrada.",
        }

        try:
            _guardar_en_excel(ruta_excel, "Evaluaciones", nueva_fila, fila_encabezado=4)
            st.toast(f"✅ Evaluación #{id_final} guardada para {paciente['nombre_completo']}.", icon="💾")
            st.cache_data.clear()
            st.rerun()
        except PermissionError:
            st.error("❌ Cierra el archivo Excel antes de guardar la evaluación.")
        except Exception as e:
            st.error(f"Error al guardar en Excel: {e}")

    if not eval_paciente.empty:
        st.divider()
        st.markdown("#### Historial reciente del paciente")
        df_rec = eval_paciente.sort_values("fecha_evaluacion", ascending=False).head(5).copy()
        df_rec["fecha_evaluacion"] = pd.to_datetime(df_rec["fecha_evaluacion"], errors="coerce").dt.strftime("%Y-%m-%d")
        st.dataframe(
            df_rec[["fecha_evaluacion", "peso_kg", "porcentaje_grasa", "masa_muscular_kg", "agua_corporal_pct", "grasa_visceral", "observaciones"]],
            use_container_width=True,
            hide_index=True,
            column_config={
                "fecha_evaluacion": st.column_config.TextColumn("Fecha"),
                "peso_kg": st.column_config.NumberColumn("Peso", format="%.1f kg"),
                "porcentaje_grasa": st.column_config.NumberColumn("Grasa", format="%.1f %%"),
                "masa_muscular_kg": st.column_config.NumberColumn("Músculo", format="%.1f kg"),
                "agua_corporal_pct": st.column_config.NumberColumn("Agua", format="%.1f %%"),
                "grasa_visceral": st.column_config.NumberColumn("Visceral"),
                "observaciones": st.column_config.TextColumn("Observaciones"),
            }
        )
        