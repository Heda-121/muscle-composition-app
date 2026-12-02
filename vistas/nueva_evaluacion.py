from datetime import date  # Importa date para asignar por defecto la fecha actual
import openpyxl  # Importa openpyxl para escribir en el archivo Excel sin perder formato
import pandas as pd  # Importa Pandas para leer y procesar los datos de evaluaciones
import streamlit as st  # Importa Streamlit para construir la interfaz web

OPCIONES_ESTADO = ["Optimo", "Atencion", "Retencion", "Alerta"]  # Estados permitidos en bioimpedancia segmental


def _generar_nuevo_id(df_eval: pd.DataFrame) -> int:  # Calcula el siguiente ID numérico consecutivo
    """Genera el siguiente ID numérico entero consecutivo según la columna id_evaluacion."""
    if df_eval.empty or "id_evaluacion" not in df_eval.columns:  # Si no hay registros previos, inicia en 1
        return 1

    ids_numericos = pd.to_numeric(df_eval["id_evaluacion"], errors="coerce").dropna()  # Filtra IDs numéricos válidos
    if ids_numericos.empty:  # Si no se encuentran números válidos, inicia en 1
        return 1

    return int(ids_numericos.max()) + 1  # Retorna el ID más alto más uno


def _guardar_en_excel(ruta_excel: str, nombre_hoja: str, nueva_fila: dict, fila_encabezado: int = 4) -> None:  # Guarda la fila en Excel
    """Inserta una nueva evaluación en la primera fila vacía bajo el encabezado de la hoja."""
    wb = openpyxl.load_workbook(ruta_excel)  # Abre el libro de Excel
    ws = wb[nombre_hoja]  # Selecciona la hoja 'Evaluaciones'

    encabezados = {  # Mapea cada nombre de columna con su índice de columna en la fila de encabezado
        str(ws.cell(row=fila_encabezado, column=col).value).strip(): col
        for col in range(1, ws.max_column + 1)
        if ws.cell(row=fila_encabezado, column=col).value is not None
    }

    fila_destino = fila_encabezado + 1  # Comienza a buscar justo debajo de los encabezados
    while ws.cell(row=fila_destino, column=1).value not in (None, ""):  # Avanza hasta encontrar una fila vacía
        fila_destino += 1

    for campo, valor in nueva_fila.items():  # Escribe cada campo en su columna correspondiente
        if campo in encabezados:
            ws.cell(row=fila_destino, column=encabezados[campo], value=valor)

    wb.save(ruta_excel)  # Guarda los cambios en el archivo Excel


def mostrar(  # Función principal llamada desde app.py para la vista Nueva Evaluación
    df_pacientes: pd.DataFrame,
    df_eval: pd.DataFrame,
    paciente: pd.Series,
    eval_paciente: pd.DataFrame,
    ruta_excel: str,
) -> None:
    st.subheader("📝 Nueva Evaluación de Composición Corporal")  # Título de la vista

    c1, c2, c3, c4 = st.columns(4)  # Crea 4 columnas para el resumen del paciente activo
    c1.metric("Paciente", paciente.get("nombre_completo", "—"))  # Muestra nombre completo
    c2.metric("Disciplina", paciente.get("disciplina_deportiva", "—"))  # Muestra disciplina deportiva
    c3.metric("Estatura", f"{paciente.get('estatura_cm', '—')} cm")  # Muestra estatura en cm
    c4.metric("Evaluaciones previas", len(eval_paciente))  # Muestra cantidad de evaluaciones del paciente

    st.divider()  # Separador visual

    id_automatico = _generar_nuevo_id(df_eval)  # Calcula el ID sugerido para mostrar en pantalla

    with st.form("form_nueva_evaluacion", clear_on_submit=False):  # Inicia el formulario de captura
        st.markdown("#### 1. Datos generales y composición")  # Subtítulo de datos generales
        col1, col2, col3, col4 = st.columns(4)  # Fila de 4 campos numéricos/fecha
        with col1:
            st.number_input(  # Campo bloqueado para que el ID sea automático y no editable
                "ID Evaluación (automático)",
                value=id_automatico,
                step=1,
                disabled=True,
                help="ID numérico asignado automáticamente de forma consecutiva."
            )
        with col2:
            fecha_eval = st.date_input("Fecha de evaluación", value=date.today())  # Selector de fecha
        with col3:
            peso_kg = st.number_input("Peso corporal (kg)", min_value=20.0, max_value=250.0, value=70.0, step=0.1, format="%.1f")  # Peso en kg
        with col4:
            porcentaje_grasa = st.number_input("Porcentaje grasa (%)", min_value=1.0, max_value=70.0, value=18.0, step=0.1, format="%.1f")  # Grasa corporal %

        col5, col6, col7 = st.columns(3)  # Segunda fila de composición corporal
        with col5:
            masa_muscular_kg = st.number_input("Masa muscular (kg)", min_value=5.0, max_value=150.0, value=35.0, step=0.1, format="%.1f")  # Masa muscular en kg
        with col6:
            agua_corporal_pct = st.number_input("Agua corporal (%)", min_value=20.0, max_value=85.0, value=58.0, step=0.1, format="%.1f")  # Agua corporal %
        with col7:
            grasa_visceral = st.number_input("Grasa visceral", min_value=1, max_value=60, value=4, step=1)  # Nivel de grasa visceral

        st.markdown("#### 2. Bioimpedancia segmental (estado)")  # Subtítulo de estados segmentales
        s1, s2, s3, s4, s5 = st.columns(5)  # 5 columnas para cada segmento corporal
        with s1:
            estado_tronco = st.selectbox("Tronco", OPCIONES_ESTADO, index=0)  # Estado del tronco
        with s2:
            estado_brazo_izq = st.selectbox("Brazo izq.", OPCIONES_ESTADO, index=0)  # Estado del brazo izquierdo
        with s3:
            estado_brazo_der = st.selectbox("Brazo der.", OPCIONES_ESTADO, index=0)  # Estado del brazo derecho
        with s4:
            estado_pierna_izq = st.selectbox("Pierna izq.", OPCIONES_ESTADO, index=0)  # Estado de la pierna izquierda
        with s5:
            estado_pierna_der = st.selectbox("Pierna der.", OPCIONES_ESTADO, index=0)  # Estado de la pierna derecha

        observaciones = st.text_area(  # Campo de texto libre para observaciones
            "Observaciones",
            placeholder="Ej. Incremento sostenido de masa muscular esquelética..."
        )

        submitted = st.form_submit_button("Guardar evaluación", type="primary")  # Botón de envío del formulario

    if submitted:  # Se ejecuta al presionar 'Guardar evaluación'
        df_eval_actual = pd.read_excel(ruta_excel, sheet_name="Evaluaciones", header=3).dropna(subset=["id_evaluacion"])  # Lee estado actual del Excel
        id_final = _generar_nuevo_id(df_eval_actual)  # Calcula el ID definitivo al momento de guardar

        nueva_fila = {  # Diccionario con los valores listos para insertar en la hoja Evaluaciones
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

        try:  # Intenta guardar y refrescar la app para mostrar el nuevo registro
            _guardar_en_excel(ruta_excel, "Evaluaciones", nueva_fila, fila_encabezado=4)
            st.success(f"Evaluación **#{id_final}** guardada para **{paciente['nombre_completo']}**.")
            st.rerun()
        except Exception as e:  # Muestra error si el archivo está bloqueado o falla la escritura
            st.error(f"Error al guardar en Excel: {e}")

    if not eval_paciente.empty:  # Muestra las últimas evaluaciones del paciente si existen
        st.divider()
        st.markdown("#### Historial reciente del paciente")
        st.dataframe(eval_paciente.sort_values("fecha_evaluacion", ascending=False).head(5), use_container_width=True, hide_index=True)