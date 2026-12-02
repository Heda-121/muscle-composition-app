import streamlit as st


def aplicar_estilos():
    st.markdown(
        """
        <style>
        /* 1. Reduce el espacio vacío gigante en la parte superior y hace transparente la barra de arriba */
        header[data-testid="stHeader"] {
            background: transparent;
        }
        .block-container {
            padding-top: 1.8rem;
            padding-bottom: 2rem;
        }

        /* 2. Estilo de tarjeta clínica con borde y sombra para cada st.metric */
        div[data-testid="stMetric"] {
            background-color: #131C31;
            border: 1px solid #1E293B;
            border-radius: 12px;
            padding: 16px 20px;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.25);
            transition: transform 0.15s ease, border-color 0.15s ease;
        }
        div[data-testid="stMetric"]:hover {
            transform: translateY(-2px);
            border-color: #10B981;
        }

        /* 3. Convierte los radio buttons del menú lateral en botones de navegación modernos */
        section[data-testid="stSidebar"] div[role="radiogroup"] label > div:first-child {
            display: none;  /* Oculta el círculo del radio button */
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label {
            width: 100%;
            padding: 10px 14px;
            margin-bottom: 6px;
            border-radius: 8px;
            border: 1px solid transparent;
            background-color: transparent;
            transition: all 0.15s ease;
            cursor: pointer;
        }
        section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
            background-color: #1E293B;
        }
        /* Resalta con borde verde y fondo activo la pestaña seleccionada */
        section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {
            background-color: rgba(16, 185, 129, 0.14);
            border: 1px solid #10B981;
            font-weight: 600;
        }

        /* 4. Tarjeta de perfil del paciente en la barra lateral */
        .ficha-sidebar {
            background-color: #0B1120;
            border: 1px solid #1E293B;
            border-left: 4px solid #10B981;
            border-radius: 8px;
            padding: 12px 14px;
            margin-top: 8px;
            font-size: 13px;
            line-height: 1.6;
        }
        </style>
        """,
        unsafe_allow_html=True
    )