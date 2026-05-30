import streamlit as st
import re
from gmail_utils import obtener_correos_no_leidos, enviar_respuesta_texto_plano
from ia import llamar_ollama

# 1. MEJORA DE ACCESIBILIDAD: Configuración de la página y botones grandes con CSS
st.set_page_config(page_title="Mi Correo con IA", layout="wide")

st.markdown("""
    <style>
    /* Agranda los textos principales de la pantalla */
    .stApp {
        font-size: 20px;
    }
    /* Hace los botones grandes, llamativos y fáciles de presionar */
    div.stButton > button:first-child {
        font-size: 24px !important;
        height: 60px !important;
        width: 100% !important;
        background-color: #0078D4 !important;
        color: white !important;
        font-weight: bold !important;
        border-radius: 10px !important;
        border: 2px solid #005A9E !important;
    }
    /* Cambia el color del botón cuando pasas el ratón por encima */
    div.stButton > button:first-child:hover {
        background-color: #005A9E !important;
        border-color: #004578 !important;
    }
    </style>
""", unsafe_allow_html=True)

st.title("✉️ Mi Asistente de Gmail Gratuito")

# 2. MEJORA DE CUOTA (Rate Limiting): Guardar la conexión en la memoria de Streamlit
@st.cache_resource
def iniciar_conexion_gmail():
    from config import get_gmail
    return get_gmail("principal")

try:
    gmail = iniciar_conexion_gmail()
    st.success("✅ Conectado a Gmail correctamente")
except Exception as e:
    st.error(f"❌ Error al conectar con Gmail: {e}")
    st.stop()

# 3. MEJORA DE ACCESIBILIDAD: Control deslizable para ajustar el tamaño de la letra
tamaño_letra = st.slider("Ajustar tamaño de la letra para leer correos:", 16, 32, 22)

st.write("---")

# Inicializar estado de sesión
if "correos" not in st.session_state:
    st.session_state.correos = []

# Botón grande para buscar correos
if st.button("🔄 BUSCAR NUEVOS CORREOS SIN LEER"):
    with st.spinner("Buscando correos..."):
        try:
            st.session_state.correos = obtener_correos_no_leidos(gmail, limite=5)
            if st.session_state.correos:
                st.success(f"✅ Se encontraron {len(st.session_state.correos)} correos sin leer")
            else:
                st.info("ℹ️ No hay correos sin leer")
        except Exception as e:
            st.error(f"❌ Error al obtener correos: {e}")

if st.session_state.correos:
    st.subheader(f"📬 {len(st.session_state.correos)} Correo(s) sin leer")
    
    for idx, correo in enumerate(st.session_state.correos):
        with st.container():
            # Mostrar información del correo
            st.markdown(f"<p style='font-size:{tamaño_letra}px;'><strong>De:</strong> {correo.sender}</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='font-size:{tamaño_letra}px;'><strong>Asunto:</strong> {correo.subject}</p>", unsafe_allow_html=True)
            st.markdown(f"<p style='font-size:{tamaño_letra}px;'><strong>Mensaje:</strong> {correo.snippet}</p>", unsafe_allow_html=True)
            
            clave_respuesta = f"resp_{idx}"
            clave_ia = f"ia_generada_{idx}"
            
            # Inicializar claves de sesión si no existen
            if clave_respuesta not in st.session_state:
                st.session_state[clave_respuesta] = ""
            if clave_ia not in st.session_state:
                st.session_state[clave_ia] = False
            
            # Botón para generar respuesta con IA
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button(f"🤖 BORRADOR AUTOMÁTICO CON IA", key=f"btn_ia_{idx}"):
                    with st.spinner("La IA está redactando una respuesta..."):
                        try:
                            instruccion = f"""Escribe una respuesta amable, profesional y concisa para este correo:

De: {correo.sender}
Asunto: {correo.subject}
Mensaje: {correo.snippet}

Responde en español de manera profesional."""
                            
                            borrador = llamar_ollama(instruccion, num_predict=500)
                            st.session_state[clave_respuesta] = borrador
                            st.session_state[clave_ia] = True
                            st.rerun()
                        except Exception as e:
                            st.error(f"❌ Error generando respuesta: {e}")
            
            # Mostrar área de texto para editar la respuesta
            respuesta_final = st.text_area(
                "Puedes modificar la respuesta aquí antes de enviarla:", 
                value=st.session_state[clave_respuesta], 
                key=f"text_{idx}",
                height=200
            )
            
            # Actualizar el estado cuando el usuario edita
            st.session_state[clave_respuesta] = respuesta_final
            
            # Botón para enviar la respuesta
            with col2:
                if st.button(f"🚀 ENVIAR ESTA RESPUESTA", key=f"btn_envio_{idx}"):
                    if not respuesta_final.strip():
                        st.warning("⚠️ El texto de la respuesta está vacío. Escribe algo antes de enviar.")
                    else:
                        with st.spinner("Enviando correo..."):
                            exito = enviar_respuesta_texto_plano(correo, respuesta_final)
                            if exito:
                                st.success("🎉 ¡Correo enviado con éxito!")
                                st.session_state[clave_respuesta] = ""
                                st.session_state[clave_ia] = False
                                st.balloons()
                            else:
                                st.error("❌ No se pudo enviar el correo. Intenta de nuevo.")
            
            st.write("---")
else:
    st.info("ℹ️ No hay correos nuevos sin leer. Presiona el botón 'BUSCAR NUEVOS CORREOS SIN LEER' para actualizar la bandeja.")
