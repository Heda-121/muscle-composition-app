# Muscle-composition-app
LexCorpus — Control de Composición Corporal
LexCorpus es una aplicación web desarrollada en Python con Streamlit para gestionar pacientes y registrar evaluaciones de composición corporal de forma ágil y estructurada. Está pensada para mantener el contexto del paciente activo en toda la navegación y facilitar tanto el control diario como el seguimiento histórico.

Características principales
Navegación centralizada (app.py): Menú lateral, selector del paciente activo persistente en sesión, protección cuando la base está vacía y enrutamiento hacia las vistas principales.

Gestión de pacientes (vistas/pacientes.py): Indicadores generales, registro de nuevos pacientes con validación de documentos duplicados, buscador en tiempo real y edición de datos para cualquier paciente registrado.

Nueva evaluación (vistas/nueva_evaluacion.py): Precarga automática desde la última medición del paciente, captura de composición corporal y estados segmentales (Optimo, Atencion, Retencion, Alerta), validación de coherencia entre masa grasa, masa muscular y peso total, e historial reciente.

Evolución: Módulo dedicado al análisis y seguimiento del progreso del paciente a lo largo del tiempo.
La aplicación utiliza base_datos_composicion_corporal.xlsx con las hojas Pacientes y Evaluaciones, ubicando los encabezados en la fila 4. Las lecturas se optimizan con @st.cache_data en Pandas, mientras que las inserciones y actualizaciones se realizan directamente con openpyxl buscando columnas por encabezado para preservar la estructura del libro y controlar errores como archivos abiertos o valores inconsistentes.
