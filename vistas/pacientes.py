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

    # --- BUSCADOR Y TABLA DEL DIRECTORIO ---  # Filtro y listado general
    filtro = st.text_input(  # Barra de búsqueda rápida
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

    st.dataframe(  # Tabla con directorio filtrado de pacientes
        df_mostrar,
        key="tabla_pacientes_directorio",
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

    st.divider()  # Separador visual

    # --- SELECTOR Y PANEL DE EDICIÓN (FUNCIONA PARA TODOS LOS PACIENTES) ---  # Edición confiable sin depender de selección en tabla
    st.markdown("###  Editar datos de un paciente")  # Título de la sección de edición

    if df_mostrar.empty:  # Avisa si el filtro no arrojó coincidencias
        st.info("No hay pacientes que coincidan con el filtro para editar.")
        return

    opciones_editar = {  # Crea etiquetas legibles: "ID #1 — Sofía Henao (1054992817)"
        int(fila["id_paciente"]): f"ID #{int(fila['id_paciente'])} — {fila['nombre_completo']} ({fila['documento']})"
        for _, fila in df_mostrar.iterrows()
    }

    id_editar = st.selectbox(  # Desplegable para elegir cualquiera de los pacientes filtrados
        "Selecciona el paciente a modificar:",
        options=list(opciones_editar.keys()),
        format_func=lambda x: opciones_editar[x],
        key="selector_paciente_editar",
    )

    fila_sel = df_mostrar[df_mostrar["id_paciente"] == id_editar].iloc[0]  # Obtiene la fila del paciente elegido

    with st.container(border=True):  # Recuadro visual del formulario de edición
        with st.form(f"form_editar_paciente_{id_editar}"):  # Formulario con key única por paciente
            e1, e2, e3 = st.columns(3)  # Primera fila de campos editables
            ed_nombre = e1.text_input("Nombre completo:", value=str(fila_sel["nombre_completo"]))  # Nombre
            ed_doc = e2.text_input("Documento:", value=str(fila_sel["documento"]))  # Documento
            ed_disp = e3.text_input("Disciplina:", value=str(fila_sel["disciplina_deportiva"]))  # Disciplina

            e4, e5, e6 = st.columns(3)  # Segunda fila de campos editables
            idx_sexo = 0 if str(fila_sel["sexo"]).strip() == "F" else 1  # Posición inicial del selector de sexo
            ed_sexo = e4.selectbox("Sexo:", options=["F", "M"], index=idx_sexo)  # Sexo
            ed_edad = e5.number_input("Edad (años):", min_value=10, max_value=95, value=int(fila_sel["edad"]), step=1)  # Edad
            ed_est = e6.number_input("Estatura (cm):", min_value=100.0, max_value=230.0, value=float(fila_sel["estatura_cm"]), step=0.5)  # Estatura

            guardar_edicion = st.form_submit_button("🔄 Actualizar Datos en Excel", type="primary")  # Botón de actualización

        if guardar_edicion:  # Procesa el guardado cuando se presiona el botón
            otros_docs = (  # Documentos de los demás pacientes para evitar duplicados
                df_pacientes[df_pacientes["id_paciente"] != id_editar]["documento"]
                .astype(str).str.replace(".0", "", regex=False).str.strip().tolist()
            )
            doc_limpio_ed = ed_doc.strip()  # Documento limpio sin espacios

            if not ed_nombre.strip() or not doc_limpio_ed:  # Impide campos obligatorios vacíos
                st.error("⚠️ El nombre y el documento no pueden quedar vacíos.")
            elif doc_limpio_ed in otros_docs:  # Impide documentos duplicados
                st.warning("⚠️ Ese número de documento ya pertenece a otro paciente.")
            else:
                try:  # Abre Excel, busca la fila por id_paciente y actualiza sus celdas
                    libro = openpyxl.load_workbook(ruta_excel)  # Carga libro Excel
                    hoja = libro["Pacientes"]  # Hoja 'Pacientes'
                    fila_encabezado = 4  # Encabezados en la fila 4

                    encabezados = {  # Mapea nombre de columna -> índice en Excel
                        str(hoja.cell(row=fila_encabezado, column=col).value).strip(): col
                        for col in range(1, hoja.max_column + 1)
                        if hoja.cell(row=fila_encabezado, column=col).value is not None
                    }

                    col_id = encabezados.get("id_paciente", 1)  # Columna id_paciente
                    fila_encontrada = None  # Guardará la fila exacta del paciente
                    for num_fila in range(fila_encabezado + 1, hoja.max_row + 1):  # Busca coincidencia de ID
                        val_celda = hoja.cell(row=num_fila, column=col_id).value
                        if val_celda is not None and int(float(val_celda)) == id_editar:
                            fila_encontrada = num_fila
                            break

                    if fila_encontrada is None:  # Valida que exista el ID en la hoja
                        st.error("❌ No se encontró el paciente en la hoja 'Pacientes'.")
                    else:
                        valores_actualizar = {  # Valores nuevos por columna
                            "nombre_completo": ed_nombre.strip(),
                            "documento": int(doc_limpio_ed) if doc_limpio_ed.isdigit() else doc_limpio_ed,
                            "sexo": ed_sexo,
                            "edad": int(ed_edad),
                            "estatura_cm": round(float(ed_est), 1),
                            "disciplina_deportiva": ed_disp.strip() or "General",
                        }

                        for campo, valor in valores_actualizar.items():  # Escribe cada campo en su columna
                            if campo in encabezados:
                                hoja.cell(row=fila_encontrada, column=encabezados[campo], value=valor)

                        libro.save(ruta_excel)  # Guarda cambios en el archivo
                        st.toast(f"🔄 Datos de {ed_nombre.strip()} actualizados.", icon="✅")  # Confirma guardado
                        st.cache_data.clear()  # Limpia caché
                        st.rerun()  # Refresca la vista
                except PermissionError:  # Avisa si el archivo Excel está abierto
                    st.error("❌ Cierra el archivo Excel antes de actualizar los datos.")