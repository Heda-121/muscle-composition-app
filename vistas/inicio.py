import streamlit as st


def clasificar_imc(imc):  # Clasifica el IMC según estándares clínicos de la OMS
    if imc < 18.5:
        return "Bajo peso", "🟡"
    elif imc < 25.0:
        return "Normopeso", "🟢"
    elif imc < 30.0:
        return "Sobrepeso", "🟡"
    return "Obesidad", "🔴"


def clasificar_grasa(porcentaje, sexo):  # Evalúa el % de grasa según rangos deportivos por sexo biológico
    if sexo == "M":
        if porcentaje <= 13.0:
            return "Rango Atlético", "🟢"
        elif porcentaje <= 17.0:
            return "Fitness", "🟢"
        elif porcentaje <= 24.0:
            return "Aceptable", "🟡"
        return "Elevado", "🔴"
    else:
        if porcentaje <= 20.0:
            return "Rango Atlético", "🟢"
        elif porcentaje <= 24.0:
            return "Fitness", "🟢"
        elif porcentaje <= 31.0:
            return "Aceptable", "🟡"
        return "Elevado", "🔴"


def construir_mapa_svg(ultima_eval):
    colores = {
        "Optimo": "#10B981",     # Verde esmeralda
        "Atencion": "#F59E0B",   # Ámbar
        "Alerta": "#EF4444",     # Rojo coral
        "Retencion": "#3B82F6"   # Azul clínico
    }

    est_tronco = ultima_eval["estado_tronco"]
    est_b_der = ultima_eval["estado_brazo_der"]
    est_b_izq = ultima_eval["estado_brazo_izq"]
    est_p_der = ultima_eval["estado_pierna_der"]
    est_p_izq = ultima_eval["estado_pierna_izq"]

    c_tronco = colores.get(est_tronco, "#64748B")
    c_b_der = colores.get(est_b_der, "#64748B")
    c_b_izq = colores.get(est_b_izq, "#64748B")
    c_p_der = colores.get(est_p_der, "#64748B")
    c_p_izq = colores.get(est_p_izq, "#64748B")

    return f"""
    <div style="display:flex; flex-direction:column; align-items:center; background:#131C31; padding:22px 16px; border-radius:14px; border:1px solid #1E293B; box-shadow: 0 4px 12px rgba(0,0,0,0.25);">
        <svg width="240" height="350" viewBox="0 0 240 350">
            <defs>
                <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
                    <feGaussianBlur stdDeviation="3" result="blur" />
                    <feComposite in="SourceGraphic" in2="blur" operator="over" />
                </filter>
            </defs>

            <!-- Cabeza y cuello -->
            <ellipse cx="120" cy="32" rx="18" ry="22" fill="#334155" stroke="#475569" stroke-width="1.5" />
            <path d="M 110 52 L 130 52 L 134 66 L 106 66 Z" fill="#334155" />

            <!-- Brazo Derecho (izquierda visual) -->
            <g style="cursor:pointer;" filter="url(#glow)">
                <title>Brazo Derecho: {est_b_der}</title>
                <path d="M 73 72 C 56 75, 50 92, 46 125 L 40 172 C 39 179, 49 181, 52 174 L 62 132 L 70 98 Z"
                      fill="{c_b_der}" stroke="#0B1120" stroke-width="2" />
            </g>

            <!-- Tronco anatómico (pecho, abdomen y cadera) -->
            <g style="cursor:pointer;" filter="url(#glow)">
                <title>Tronco: {est_tronco}</title>
                <path d="M 75 70 Q 120 62 165 70 L 158 122 L 152 176 Q 120 186 88 176 L 82 122 Z"
                      fill="{c_tronco}" stroke="#0B1120" stroke-width="2" />
                <!-- Líneas guía sutiles de pectoral y línea alba -->
                <path d="M 88 102 Q 104 108 118 102 M 122 102 Q 136 108 152 102 M 120 105 L 120 168"
                      stroke="#0B1120" stroke-width="1.2" stroke-opacity="0.35" fill="none" />
            </g>

            <!-- Brazo Izquierdo (derecha visual) -->
            <g style="cursor:pointer;" filter="url(#glow)">
                <title>Brazo Izquierdo: {est_b_izq}</title>
                <path d="M 167 72 C 184 75, 190 92, 194 125 L 200 172 C 201 179, 191 181, 188 174 L 178 132 L 170 98 Z"
                      fill="{c_b_izq}" stroke="#0B1120" stroke-width="2" />
            </g>

            <!-- Pierna Derecha -->
            <g style="cursor:pointer;" filter="url(#glow)">
                <title>Pierna Derecha: {est_p_der}</title>
                <path d="M 88 182 L 117 185 L 113 252 L 108 318 C 107 325, 93 325, 92 318 L 86 252 Z"
                      fill="{c_p_der}" stroke="#0B1120" stroke-width="2" />
            </g>

            <!-- Pierna Izquierda -->
            <g style="cursor:pointer;" filter="url(#glow)">
                <title>Pierna Izquierda: {est_p_izq}</title>
                <path d="M 123 185 L 152 182 L 154 252 L 148 318 C 147 325, 133 325, 132 318 L 127 252 Z"
                      fill="{c_p_izq}" stroke="#0B1120" stroke-width="2" />
            </g>

            <text x="45" y="198" fill="#64748B" font-size="11" font-weight="700" text-anchor="middle">DER</text>
            <text x="195" y="198" fill="#64748B" font-size="11" font-weight="700" text-anchor="middle">IZQ</text>
        </svg>

        <div style="display:flex; gap:12px; flex-wrap:wrap; justify-content:center; margin-top:8px; font-size:12px; color:#CBD5E1;">
            <span>🟢 Óptimo</span>
            <span>🟡 Atención</span>
            <span>🔴 Alerta</span>
            <span>🔵 Retención</span>
        </div>
    </div>
    """


def mostrar(df_pacientes, df_eval, paciente, eval_paciente, ruta_excel):
    st.subheader("📊 Inicio — Resumen Clínico y Mapa Segmental")

    if eval_paciente.empty:
        st.warning(f"⚠️ {paciente['nombre_completo']} aún no tiene evaluaciones registradas.")
        return

    eval_ordenadas = eval_paciente.sort_values("fecha_evaluacion")
    ultima = eval_ordenadas.iloc[-1]
    hay_previa = len(eval_ordenadas) >= 2
    anterior = eval_ordenadas.iloc[-2] if hay_previa else ultima

    # --- CÁLCULOS BIOMÉDICOS Y COMPOSICIÓN ---
    estatura_m = float(paciente["estatura_cm"]) / 100.0
    peso_actual = float(ultima["peso_kg"])
    peso_previo = float(anterior["peso_kg"])

    imc_actual = peso_actual / (estatura_m ** 2)
    imc_previo = peso_previo / (estatura_m ** 2)
    cat_imc, ico_imc = clasificar_imc(imc_actual)

    grasa_actual = float(ultima["porcentaje_grasa"])
    grasa_previa = float(anterior["porcentaje_grasa"])
    cat_grasa, ico_grasa = clasificar_grasa(grasa_actual, paciente["sexo"])

    musculo_actual = float(ultima["masa_muscular_kg"])
    musculo_previo = float(anterior["masa_muscular_kg"])

    # Desglose en kilogramos de los 3 compartimentos corporales
    masa_grasa_kg = round(peso_actual * (grasa_actual / 100.0), 1)
    masa_residual_kg = round(max(0.0, peso_actual - musculo_actual - masa_grasa_kg), 1)

    # Historiales para las mini-gráficas (sparklines) dentro de cada tarjeta
    hist_peso = eval_ordenadas["peso_kg"].astype(float).tolist()
    hist_imc = [round(p / (estatura_m ** 2), 1) for p in hist_peso]
    hist_grasa = eval_ordenadas["porcentaje_grasa"].astype(float).tolist()
    hist_musculo = eval_ordenadas["masa_muscular_kg"].astype(float).tolist()

    # --- FILA 1: TARJETAS KPI CON SPARKLINES ---
    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        label="Peso Corporal",
        value=f"{peso_actual:.1f} kg",
        delta=f"{peso_actual - peso_previo:+.1f} kg" if hay_previa else "Primera medición",
        delta_color="off",
        chart_data=hist_peso,  # Dibuja la línea de tendencia histórica dentro de la tarjeta
        chart_type="line"
    )

    c2.metric(
        label=f"IMC ({ico_imc} {cat_imc})",  # Muestra la clasificación clínica OMS en el título
        value=f"{imc_actual:.1f} kg/m²",
        delta=f"{imc_actual - imc_previo:+.1f}" if hay_previa else "Sin previa",
        delta_color="off",
        chart_data=hist_imc,
        chart_type="line"
    )

    c3.metric(
        label=f"Grasa ({ico_grasa} {cat_grasa})",  # Muestra el rango según sexo en el título
        value=f"{grasa_actual:.1f} % ({masa_grasa_kg} kg)",
        delta=f"{grasa_actual - grasa_previa:+.1f} %" if hay_previa else "Sin previa",
        delta_color="inverse",
        chart_data=hist_grasa,
        chart_type="line"
    )

    c4.metric(
        label="Masa Muscular",
        value=f"{musculo_actual:.1f} kg ({(musculo_actual / peso_actual) * 100:.0f}%)",
        delta=f"{musculo_actual - musculo_previo:+.1f} kg" if hay_previa else "Sin previa",
        delta_color="normal",
        chart_data=hist_musculo,
        chart_type="line"
    )

    st.divider()

    # --- FILA 2: MAPA CORPORAL + FICHA CLÍNICA Y REPORTE ---
    col_mapa, col_diag = st.columns([4, 6])

    with col_mapa:
        st.markdown("**Mapa de Bioimpedancia Segmental**")
        st.markdown(construir_mapa_svg(ultima), unsafe_allow_html=True)

    with col_diag:
        with st.container(border=True):
            st.markdown(f"### 🩺 Ficha Clínica: {paciente['nombre_completo']}")
            st.write(
                f"**Sexo:** {paciente['sexo']}  |  "
                f"**Edad:** {int(paciente['edad'])} años  |  "
                f"**Estatura:** {paciente['estatura_cm']} cm  |  "
                f"**Disciplina:** {paciente['disciplina_deportiva']}"
            )
            st.write(
                f"**Última evaluación:** {ultima['fecha_evaluacion']}  |  "
                f"**Agua corporal:** {ultima['agua_corporal_pct']}%  |  "
                f"**Grasa visceral:** Nivel {int(ultima['grasa_visceral'])}"
            )

            # Barra proporcional visual de los 3 compartimentos (Músculo / Grasa / Óseo-Residual)
            pct_musc = round((musculo_actual / peso_actual) * 100, 1)
            pct_res = round(max(0.0, 100.0 - pct_musc - grasa_actual), 1)
            st.markdown(
                f"""
                <div style="margin-top:8px;">
                    <div style="font-size:12px; color:#cbd5e1; margin-bottom:4px;">
                        <b>Distribución de Masa Total ({peso_actual:.1f} kg):</b>
                        🟩 Músculo {musculo_actual} kg ({pct_musc}%) ·
                        🟨 Grasa {masa_grasa_kg} kg ({grasa_actual}%) ·
                        ⬜ Óseo/Residual {masa_residual_kg} kg ({pct_res}%)
                    </div>
                    <div style="display:flex; height:12px; border-radius:6px; overflow:hidden; background:#1e293b;">
                        <div style="width:{pct_musc}%; background:#22c55e;"></div>
                        <div style="width:{grasa_actual}%; background:#eab308;"></div>
                        <div style="width:{pct_res}%; background:#64748b;"></div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

        segmentos = {
            "Tronco": ultima["estado_tronco"],
            "Brazo derecho": ultima["estado_brazo_der"],
            "Brazo izquierdo": ultima["estado_brazo_izq"],
            "Pierna derecha": ultima["estado_pierna_der"],
            "Pierna izquierda": ultima["estado_pierna_izq"],
        }
        alterados = [f"**{nombre}** ({estado})" for nombre, estado in segmentos.items() if estado != "Optimo"]

        if not alterados:
            st.success("✅ **Balance segmental óptimo:** Todos los segmentos presentan buena simetría e hidratación.")
        else:
            st.warning("⚠️ **Hallazgos segmentales detectados:** " + ", ".join(alterados) + ".")

        st.info(f"📝 **Observación clínica:** {ultima['observaciones']}")

        # Botón para descargar un informe clínico rápido en texto plano
        resumen_txt = (
            f"REPORTE CLÍNICO BIOTRACK\n"
            f"Paciente: {paciente['nombre_completo']} (Doc: {str(paciente['documento']).replace('.0', '')})\n"
            f"Disciplina: {paciente['disciplina_deportiva']} | Sexo: {paciente['sexo']} | Edad: {int(paciente['edad'])} años | Estatura: {paciente['estatura_cm']} cm\n"
            f"Fecha de evaluación: {ultima['fecha_evaluacion']}\n"
            f"--------------------------------------------------\n"
            f"Peso: {peso_actual:.1f} kg | IMC: {imc_actual:.1f} kg/m² ({cat_imc})\n"
            f"Grasa Corporal: {grasa_actual:.1f}% ({masa_grasa_kg} kg - {cat_grasa})\n"
            f"Masa Muscular: {musculo_actual:.1f} kg ({pct_musc}%)\n"
            f"Agua Corporal: {ultima['agua_corporal_pct']}% | Grasa Visceral: Nivel {int(ultima['grasa_visceral'])}\n"
            f"Estado Segmental: Tronco={ultima['estado_tronco']}, Brazo Der={ultima['estado_brazo_der']}, "
            f"Brazo Izq={ultima['estado_brazo_izq']}, Pierna Der={ultima['estado_pierna_der']}, Pierna Izq={ultima['estado_pierna_izq']}\n"
            f"Observaciones: {ultima['observaciones']}\n"
        )
        st.download_button(
            label="📄 Descargar Informe Clínico (.txt)",
            data=resumen_txt,
            file_name=f"reporte_{paciente['nombre_completo'].replace(' ', '_')}_{ultima['fecha_evaluacion']}.txt",
            mime="text/plain"
        )