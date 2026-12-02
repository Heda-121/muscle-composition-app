import openpyxl  # Importa openpyxl para editar el archivo Excel sin dañar su estructura
import streamlit as st  # Importa Streamlit para construir la interfaz web


def mostrar(df_pacientes, df_eval, paciente, eval_paciente, ruta_excel):  # Función principal de la vista Pacientes
    st.subheader("👥 Gestión y Directorio de Pacientes")  # Título principal del módulo

    if not df_pacientes.empty:  # Muestra indicadores resumen solo si hay pacientes en la base
        m1, m2, m3 = st.columns(3)  # Crea 3 columnas para métricas generales
        m1.metric("Total Pacientes", f"{len(df_pacientes)} registrados")  # Total de pacientes
        m2.metric("Edad Promedio", f"{df_pacientes['edad'].mean():.1f} años")  # Promedio de edad
        deporte_top = df_pacientes["disciplina_deportiva"].mode()[0]  # Disciplina más frecuente
        m3.metric("Disciplina Principal", deporte_top)  # Muestra disciplina principal

    with st.expander("➕ Registrar nuevo paciente", expanded=df_pacientes.empty):  # Desplegable para agregar pacientes
        with st.form("form_nuevo_paciente", clear_on_submit=True):  # Formulario de registro
            col1, col2, col3 = st.columns(3)  # Primera fila de campos
            nuevo_nombre = col1.text_input("Nombre completo:", placeholder="Ej. Camila Torres")  # Nombre completo
            nuevo_doc = col2.text_input("Documento de identidad:", placeholder="Ej. 1053889900")  # Documento
            nueva_disp = col3.text_input("Disciplina deportiva:", value="General")  # Disciplina deportiva

            col4, col5, col6 = st.columns(3)  # Segunda fila de campos
            nuevo_sexo = col4.selectbox("Sexo biológico:", options=["F", "M"])  # Sexo biológico
            nueva_edad = col5.number_input("Edad (años):", min_value=10, max_value=95, value=22, step=1)  # Edad
            nueva_estatura = col6.number_input("Estatura (cm):", min_value=100.0, max_value=230.0, value=170.0, step=0.5)  # Estatura

            boton_guardar = st.form_submit_button("💾 Guardar Paciente", type="primary")  # Botón de guardar nuevo paciente

        if boton_guardar:  # Valida y guarda el nuevo registro
            docs_existentes = (  # Documentos ya existentes para evitar duplicados
                df_pacientes["documento"].astype(str).str.replace(".0", "", regex=False).str.strip().tolist()
                if not df_pacientes.empty else []
            )

            if not nuevo_nombre.strip() or not nuevo_doc.strip():  # Obliga a llenar nombre y documento
                st.error("⚠️ El nombre completo y el documento son obligatorios.")
            elif nuevo_doc.strip() in docs_existentes:  # Bloquea documentos repetidos
                st.warning("⚠️ Ya existe un paciente registrado con ese número de documento.")
            else:
                try:  # Guarda el paciente en la hoja 'Pacientes'
                    nuevo_id = int(df_pacientes["id_paciente"].max()) + 1 if not df_pacientes.empty else 1  # Calcula siguiente ID
                    libro = openpyxl.load_workbook(ruta_excel)  # Abre el libro de Excel
                    hoja = libro["Pacientes"]  # Selecciona la hoja 'Pacientes'
                    doc_limpio_nuevo = int(nuevo_doc.strip()) if nuevo_doc.strip().isdigit() else nuevo_doc.strip()  # Normaliza tipo
                    hoja.append([  # Añade la fila al final de la hoja
                        nuevo_id,
                        nuevo_nombre.strip(),
                        doc_limpio_nuevo,
                        nuevo_sexo,
                        int(nueva_edad),
                        round(float(nueva_estatura), 1),
                        nueva_disp.strip() or "General"
                    ])
                    libro.save(ruta_excel)  # Guarda el Excel
                    st.session_state["paciente_activo_id"] = nuevo_id  # Deja activo al paciente recién creado
                    st.toast(f"✅ {nuevo_nombre.strip()} registrado y activo.", icon="🎉")  # Aviso emergente
                    st.cache_data.clear()  # Limpia caché de lectura
                    st.rerun()  # Recarga la app
                except PermissionError:  # Avisa si Excel está abierto
                    st.error("❌ Cierra el archivo Excel antes de guardar un paciente nuevo.")

    if df_pacientes.empty:  # Si no hay pacientes, termina aquí
        return

    st.divider()  # Separador visual

    # --- BUSCADOR Y TABLA INTERACTIVA ---  # Filtro y tabla seleccionable
    filtro = st.text_input(  # Barra de búsqueda
        "🔍 Filtrar directorio por nombre, documento o deporte:",
        placeholder="Escribe para filtrar..."
    )

    df_mostrar = df_pacientes.copy().reset_index(drop=True)  # Copia el DataFrame para mostrar
    df_mostrar["documento"] = df_mostrar["documento"].astype(str).str.replace(".0", "", regex=False)  # Limpia '.0'

    if filtro.strip():  # Filtra si hay texto en el buscador
        texto = filtro.strip()
        condicion = (
            df_mostrar["nombre_completo"].str.contains(texto, case=False, na=False) |
            df_mostrar["documento"].str.contains(texto, case=False, na=False) |
            df_mostrar["disciplina_deportiva"].str.contains(texto, case=False, na=False)
        )
        df_mostrar = df_mostrar[condicion].reset_index(drop=True)

    st.dataframe(  # Tabla con directorio de pacientes
        df_mostrar,
        key="tabla_pacientes_editable",
        use_container_width=True,
        hide_index=True,
        column_config={  # Formatos de columnas en la tabla
            "id_paciente": st.column_config.NumberColumn("ID", width="small"),
            "nombre_completo": st.column_config.TextColumn("Nombre Completo", width="medium"),
            "documento": st.column_config.TextColumn("Documento"),
            "sexo": st.column_config.TextColumn("Sexo", width="small"),
            "edad": st.column_config.NumberColumn("Edad", format="%d años"),
            "estatura_cm": st.column_config.NumberColumn("Estatura", format="%.1f cm"),
            "disciplina_deportiva": st.column_config.TextColumn("Disciplina Deportiva"),
        }
    )