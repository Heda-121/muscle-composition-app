import openpyxl  # Importa openpyxl para leer y modificar el archivo Excel sin perder formato
import streamlit as st  # Importa Streamlit para construir la interfaz de usuarios


def mostrar(df_pacientes, df_eval, paciente, eval_paciente, ruta_excel):  # Función principal de la vista Pacientes
    st.subheader("👥 Gestión y Directorio de Pacientes")  # Encabezado principal del módulo

    if not df_pacientes.empty:  # Muestra métricas generales solo si existen pacientes registrados
        m1, m2, m3 = st.columns(3)  # Crea 3 columnas para indicadores resumen
        m1.metric("Total Pacientes", f"{len(df_pacientes)} registrados")  # Cantidad total de pacientes
        m2.metric("Edad Promedio", f"{df_pacientes['edad'].mean():.1f} años")  # Promedio de edad
        deporte_top = df_pacientes["disciplina_deportiva"].mode()[0]  # Disciplina más frecuente
        m3.metric("Disciplina Principal", deporte_top)  # Muestra disciplina principal

    # Si la base de datos está vacía, el formulario abre desplegado automáticamente  # Comportamiento inicial del expander
    with st.expander("➕ Registrar nuevo paciente", expanded=df_pacientes.empty):  # Contenedor desplegable de alta
        with st.form("form_nuevo_paciente", clear_on_submit=True):  # Formulario para crear un paciente
            col1, col2, col3 = st.columns(3)  # Primera fila de campos
            nuevo_nombre = col1.text_input("Nombre completo:", placeholder="Ej. Camila Torres")  # Nombre del paciente
            nuevo_doc = col2.text_input("Documento de identidad:", placeholder="Ej. 1053889900")  # Documento de identidad
            nueva_disp = col3.text_input("Disciplina deportiva:", value="General")  # Disciplina deportiva

            col4, col5, col6 = st.columns(3)  # Segunda fila de campos
            nuevo_sexo = col4.selectbox("Sexo biológico:", options=["F", "M"])  # Selector de sexo
            nueva_edad = col5.number_input("Edad (años):", min_value=10, max_value=95, value=22, step=1)  # Edad numérica
            nueva_estatura = col6.number_input("Estatura (cm):", min_value=100.0, max_value=230.0, value=170.0, step=0.5)  # Estatura en cm

            boton_guardar = st.form_submit_button("💾 Guardar Paciente", type="primary")  # Botón para registrar

        if boton_guardar:  # Valida y guarda el nuevo paciente al enviar el formulario
            docs_existentes = (  # Lista normalizada de documentos ya registrados
                df_pacientes["documento"].astype(str).str.replace(".0", "", regex=False).str.strip().tolist()
                if not df_pacientes.empty else []
            )

            if not nuevo_nombre.strip() or not nuevo_doc.strip():  # Obliga a llenar nombre y documento
                st.error("⚠️ El nombre completo y el documento son obligatorios.")
            elif nuevo_doc.strip() in docs_existentes:  # Evita documentos duplicados
                st.warning("⚠️ Ya existe un paciente registrado con ese número de documento.")
            else:
                try:  # Guarda el nuevo registro en la hoja 'Pacientes'
                    nuevo_id = int(df_pacientes["id_paciente"].max()) + 1 if not df_pacientes.empty else 1  # Calcula siguiente ID
                    libro = openpyxl.load_workbook(ruta_excel)  # Abre el libro de Excel
                    hoja = libro["Pacientes"]  # Selecciona la hoja de pacientes
                    doc_limpio_nuevo = int(nuevo_doc.strip()) if nuevo_doc.strip().isdigit() else nuevo_doc.strip()  # Mantiene tipo limpio
                    hoja.append([  # Agrega la nueva fila al final de la tabla
                        nuevo_id,
                        nuevo_nombre.strip(),
                        doc_limpio_nuevo,
                        nuevo_sexo,
                        int(nueva_edad),
                        round(float(nueva_estatura), 1),
                        nueva_disp.strip() or "General"
                    ])
                    libro.save(ruta_excel)  # Guarda cambios en disco
                    st.session_state["paciente_activo_id"] = nuevo_id  # Activa automáticamente al nuevo paciente
                    st.toast(f"✅ {nuevo_nombre.strip()} registrado y activo.", icon="🎉")  # Notificación flotante
                    st.cache_data.clear()  # Limpia caché para reflejar cambios al recargar
                    st.rerun()  # Refresca la interfaz
                except PermissionError:  # Avisa si el archivo Excel está abierto
                    st.error("❌ Cierra el archivo Excel antes de guardar un paciente nuevo.")

    if df_pacientes.empty:  # Detiene la vista si aún no hay pacientes
        return

    st.divider()  # Separador visual

    # --- BUSCADOR Y TABLA INTERACTIVA ---  # Filtro y selección desde el directorio
    filtro = st.text_input(  # Campo de búsqueda rápida
        "🔍 Filtrar directorio por nombre, documento o deporte:",
        placeholder="Escribe para filtrar..."
    )

    df_mostrar = df_pacientes.copy().reset_index(drop=True)  # Copia el DataFrame para filtrar y mostrar
    df_mostrar["documento"] = df_mostrar["documento"].astype(str).str.replace(".0", "", regex=False)  # Limpia '.0' visual

    if filtro.strip():  # Filtra filas si el usuario escribió algún texto
        texto = filtro.strip()
        condicion = (
            df_mostrar["nombre_completo"].str.contains(texto, case=False, na=False) |
            df_mostrar["documento"].str.contains(texto, case=False, na=False) |
            df_mostrar["disciplina_deportiva"].str.contains(texto, case=False, na=False)
        )
        df_mostrar = df_mostrar[condicion].reset_index(drop=True)

    st.caption("💡 Haz clic en el cuadro izquierdo de cualquier fila para editar los datos de ese paciente.")  # Instrucción de selección

    evento = st.dataframe(  # Tabla interactiva con selección de una sola fila
        df_mostrar,
        use_container_width=True,
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        column_config={  # Formatos y anchos amigables por columna
            "id_paciente": st.column_config.NumberColumn("ID", width="small"),
            "nombre_completo": st.column_config.TextColumn("Nombre Completo", width="medium"),
            "documento": st.column_config.TextColumn("Documento"),
            "sexo": st.column_config.TextColumn("Sexo", width="small"),
            "edad": st.column_config.NumberColumn("Edad", format="%d años"),
            "estatura_cm": st.column_config.NumberColumn("Estatura", format="%.1f cm"),
            "disciplina_deportiva": st.column_config.TextColumn("Disciplina Deportiva"),
        }
    )

    # --- PANEL DE EDICIÓN ---  # Formulario para modificar al paciente seleccionado en la tabla
    filas_seleccionadas = evento.selection.rows  # Índices de filas seleccionadas en df_mostrar
    if filas_seleccionadas:  # Muestra el editor solo cuando hay una fila elegida
        fila_sel = df_mostrar.iloc[filas_seleccionadas[0]]  # Datos actuales de la fila seleccionada
        id_editar = int(fila_sel["id_paciente"])  # ID único del paciente a editar

        with st.container(border=True):  # Recuadro visual del editor
            st.markdown(f"### ✏️ Editando a: **{fila_sel['nombre_completo']}** (ID #{id_editar})")  # Título del editor
            with st.form(f"form_editar_paciente_{id_editar}"):  # Key única por paciente para refrescar valores al cambiar fila
                e1, e2, e3 = st.columns(3)  # Primera fila de campos editables
                ed_nombre = e1.text_input("Nombre completo:", value=str(fila_sel["nombre_completo"]))  # Nuevo nombre
                ed_doc = e2.text_input("Documento:", value=str(fila_sel["documento"]))  # Nuevo documento
                ed_disp = e3.text_input("Disciplina:", value=str(fila_sel["disciplina_deportiva"]))  # Nueva disciplina

                e4, e5, e6 = st.columns(3)  # Segunda fila de campos editables
                idx_sexo = 0 if str(fila_sel["sexo"]).strip() == "F" else 1  # Posición inicial del selector de sexo
                ed_sexo = e4.selectbox("Sexo:", options=["F", "M"], index=idx_sexo)  # Nuevo sexo
                ed_edad = e5.number_input("Edad (años):", min_value=10, max_value=95, value=int(fila_sel["edad"]), step=1)  # Nueva edad
                ed_est = e6.number_input("Estatura (cm):", min_value=100.0, max_value=230.0, value=float(fila_sel["estatura_cm"]), step=0.5)  # Nueva estatura

                guardar_edicion = st.form_submit_button("🔄 Actualizar Datos en Excel", type="primary")  # Botón para guardar cambios

            if guardar_edicion:  # Procesa la actualización cuando se pulsa el botón
                otros_docs = (  # Documentos de los demás pacientes para evitar duplicados
                    df_pacientes[df_pacientes["id_paciente"] != id_editar]["documento"]
                    .astype(str).str.replace(".0", "", regex=False).str.strip().tolist()
                )
                doc_limpio_ed = ed_doc.strip()  # Documento sin espacios extra

                if not ed_nombre.strip() or not doc_limpio_ed:  # Impide dejar nombre o documento vacíos
                    st.error("⚠️ El nombre y el documento no pueden quedar vacíos.")
                elif doc_limpio_ed in otros_docs:  # Impide asignar un documento que ya usa otro paciente
                    st.warning("⚠️ Ese número de documento ya pertenece a otro paciente.")
                else:
                    try:  # Localiza la fila en la hoja 'Pacientes' (encabezado en fila 4) y actualiza celdas
                        libro = openpyxl.load_workbook(ruta_excel)  # Abre el archivo Excel
                        hoja = libro["Pacientes"]  # Selecciona la hoja 'Pacientes'
                        fila_encabezado = 4  # Fila donde están los nombres de columna

                        encabezados = {  # Mapea nombre de columna a su índice numérico en Excel
                            str(hoja.cell(row=fila_encabezado, column=col).value).strip(): col
                            for col in range(1, hoja.max_column + 1)
                            if hoja.cell(row=fila_encabezado, column=col).value is not None
                        }

                        col_id = encabezados.get("id_paciente", 1)  # Columna clave para ubicar al paciente
                        fila_encontrada = None  # Guardará la fila exacta del paciente
                        for num_fila in range(fila_encabezado + 1, hoja.max_row + 1):  # Recorre filas de datos
                            val_celda = hoja.cell(row=num_fila, column=col_id).value
                            if val_celda is not None and int(float(val_celda)) == id_editar:  # Coincidencia por ID
                                fila_encontrada = num_fila
                                break

                        if fila_encontrada is None:  # Verifica que el registro exista en el libro
                            st.error("❌ No se encontró el paciente en la hoja 'Pacientes'.")
                            return

                        valores_actualizar = {  # Diccionario con los nuevos valores por nombre de columna
                            "nombre_completo": ed_nombre.strip(),
                            "documento": int(doc_limpio_ed) if doc_limpio_ed.isdigit() else doc_limpio_ed,
                            "sexo": ed_sexo,
                            "edad": int(ed_edad),
                            "estatura_cm": round(float(ed_est), 1),
                            "disciplina_deportiva": ed_disp.strip() or "General",
                        }

                        for campo, valor in valores_actualizar.items():  # Escribe cada campo en su columna correspondiente
                            if campo in encabezados:
                                hoja.cell(row=fila_encontrada, column=encabezados[campo], value=valor)

                        libro.save(ruta_excel)  # Guarda el libro actualizado
                        st.toast(f"🔄 Datos de {ed_nombre.strip()} actualizados.", icon="✅")  # Aviso de éxito
                        st.cache_data.clear()  # Limpia caché de datos
                        st.rerun()  # Recarga la vista con los datos actualizados
                    except PermissionError:  # Avisa si el archivo Excel está bloqueado por otro programa
                        st.error("❌ Cierra el archivo Excel antes de actualizar los datos.")