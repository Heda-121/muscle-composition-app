import openpyxl
import streamlit as st


def mostrar(df_pacientes, df_eval, paciente, eval_paciente, ruta_excel):
    st.subheader("👥 Gestión y Directorio de Pacientes")

    if not df_pacientes.empty:
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Pacientes", f"{len(df_pacientes)} registrados")
        m2.metric("Edad Promedio", f"{df_pacientes['edad'].mean():.1f} años")
        deporte_top = df_pacientes["disciplina_deportiva"].mode()[0]
        m3.metric("Disciplina Principal", deporte_top)

    # Si la base de datos está vacía, el formulario abre desplegado automáticamente
    with st.expander("➕ Registrar nuevo paciente", expanded=df_pacientes.empty):
        with st.form("form_nuevo_paciente", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            nuevo_nombre = col1.text_input("Nombre completo:", placeholder="Ej. Camila Torres")
            nuevo_doc = col2.text_input("Documento de identidad:", placeholder="Ej. 1053889900")
            nueva_disp = col3.text_input("Disciplina deportiva:", value="General")

            col4, col5, col6 = st.columns(3)
            nuevo_sexo = col4.selectbox("Sexo biológico:", options=["F", "M"])
            nueva_edad = col5.number_input("Edad (años):", min_value=10, max_value=95, value=22, step=1)
            nueva_estatura = col6.number_input("Estatura (cm):", min_value=100.0, max_value=230.0, value=170.0, step=0.5)

            boton_guardar = st.form_submit_button("💾 Guardar Paciente", type="primary")

        if boton_guardar:
            docs_existentes = (
                df_pacientes["documento"].astype(str).str.replace(".0", "", regex=False).str.strip().tolist()
                if not df_pacientes.empty else []
            )

            if not nuevo_nombre.strip() or not nuevo_doc.strip():
                st.error("⚠️ El nombre completo y el documento son obligatorios.")
            elif nuevo_doc.strip() in docs_existentes:
                st.warning("⚠️ Ya existe un paciente registrado con ese número de documento.")
            else:
                try:
                    nuevo_id = int(df_pacientes["id_paciente"].max()) + 1 if not df_pacientes.empty else 1
                    libro = openpyxl.load_workbook(ruta_excel)
                    hoja = libro["Pacientes"]
                    hoja.append([
                        nuevo_id,
                        nuevo_nombre.strip(),
                        nuevo_doc.strip(),
                        nuevo_sexo,
                        int(nueva_edad),
                        round(float(nueva_estatura), 1),
                        nueva_disp.strip() or "General"
                    ])
                    libro.save(ruta_excel)
                    st.session_state["paciente_activo_id"] = nuevo_id
                    st.toast(f"✅ {nuevo_nombre.strip()} registrado y activo.", icon="🎉")
                    st.cache_data.clear()
                    st.rerun()
                except PermissionError:
                    st.error("❌ Cierra el archivo Excel antes de guardar un paciente nuevo.")

    if df_pacientes.empty:
        return

    st.divider()

    # --- BUSCADOR Y TABLA INTERACTIVA ---
    filtro = st.text_input(
        "🔍 Filtrar directorio por nombre, documento o deporte:",
        placeholder="Escribe para filtrar..."
    )

    df_mostrar = df_pacientes.copy().reset_index(drop=True)
    df_mostrar["documento"] = df_mostrar["documento"].astype(str).str.replace(".0", "", regex=False)

    if filtro.strip():
        texto = filtro.strip()
        condicion = (
            df_mostrar["nombre_completo"].str.contains(texto, case=False, na=False) |
            df_mostrar["documento"].str.contains(texto, case=False, na=False) |
            df_mostrar["disciplina_deportiva"].str.contains(texto, case=False, na=False)
        )
        df_mostrar = df_mostrar[condicion].reset_index(drop=True)

    st.caption("💡 Haz clic en el cuadro izquierdo de cualquier fila para editar los datos de ese paciente.")

    evento = st.dataframe(
        df_mostrar,
        use_container_width=True,
        hide_index=True,
        on_select="rerun",
        selection_mode="single-row",
        column_config={
            "id_paciente": st.column_config.NumberColumn("ID", width="small"),
            "nombre_completo": st.column_config.TextColumn("Nombre Completo", width="medium"),
            "documento": st.column_config.TextColumn("Documento"),
            "sexo": st.column_config.TextColumn("Sexo", width="small"),
            "edad": st.column_config.NumberColumn("Edad", format="%d años"),
            "estatura_cm": st.column_config.NumberColumn("Estatura", format="%.1f cm"),
            "disciplina_deportiva": st.column_config.TextColumn("Disciplina Deportiva"),
        }
    )

    # --- PANEL DE EDICIÓN ---
    filas_seleccionadas = evento.selection.rows
    if filas_seleccionadas:
        fila_sel = df_mostrar.iloc[filas_seleccionadas[0]]
        id_editar = int(fila_sel["id_paciente"])

        with st.container(border=True):
            st.markdown(f"### ✏️ Editando a: **{fila_sel['nombre_completo']}** (ID #{id_editar})")
            with st.form("form_editar_paciente"):
                e1, e2, e3 = st.columns(3)
                ed_nombre = e1.text_input("Nombre completo:", value=str(fila_sel["nombre_completo"]))
                ed_doc = e2.text_input("Documento:", value=str(fila_sel["documento"]))
                ed_disp = e3.text_input("Disciplina:", value=str(fila_sel["disciplina_deportiva"]))

                e4, e5, e6 = st.columns(3)
                idx_sexo = 0 if fila_sel["sexo"] == "F" else 1
                ed_sexo = e4.selectbox("Sexo:", options=["F", "M"], index=idx_sexo)
                ed_edad = e5.number_input("Edad (años):", min_value=10, max_value=95, value=int(fila_sel["edad"]), step=1)
                ed_est = e6.number_input("Estatura (cm):", min_value=100.0, max_value=230.0, value=float(fila_sel["estatura_cm"]), step=0.5)

                guardar_edicion = st.form_submit_button("🔄 Actualizar Datos en Excel", type="primary")

            if guardar_edicion:
                otros_docs = (
                    df_pacientes[df_pacientes["id_paciente"] != id_editar]["documento"]
                    .astype(str).str.replace(".0", "", regex=False).str.strip().tolist()
                )
                if not ed_nombre.strip() or not ed_doc.strip():
                    st.error("⚠️ El nombre y el documento no pueden quedar vacíos.")
                elif ed_doc.strip() in otros_docs:
                    st.warning("⚠️ Ese número de documento ya pertenece a otro paciente.")
                else:
                    try:
                        libro = openpyxl.load_workbook(ruta_excel)
                        hoja = libro["Pacientes"]
                        for num_fila in range(5, hoja.max_row + 1):
                            val_celda = hoja.cell(row=num_fila, column=1).value
                            if val_celda is not None and int(val_celda) == id_editar:
                                hoja.cell(row=num_fila, column=2, value=ed_nombre.strip())
                                hoja.cell(row=num_fila, column=3, value=ed_doc.strip())
                                hoja.cell(row=num_fila, column=4, value=ed_sexo)
                                hoja.cell(row=num_fila, column=5, value=int(ed_edad))
                                hoja.cell(row=num_fila, column=6, value=round(float(ed_est), 1))
                                hoja.cell(row=num_fila, column=7, value=ed_disp.strip() or "General")
                                break
                        libro.save(ruta_excel)
                        st.toast(f"🔄 Datos de {ed_nombre.strip()} actualizados.", icon="✅")
                        st.cache_data.clear()
                        st.rerun()
                    except PermissionError:
                        st.error("❌ Cierra el archivo Excel antes de actualizar los datos.")