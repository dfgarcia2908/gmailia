import re

from html import unescape

from html.parser import HTMLParser



import streamlit as st



from config import get_gmail

from cuentas import listar_cuentas, migrar_cuentas, sincronizar_emails

from gmail_utils import obtener_correos_no_leidos

from ia import generar_respuesta



migrar_cuentas()
sincronizar_emails()





class _HTMLTextExtractor(HTMLParser):

    def __init__(self):

        super().__init__()

        self.parts = []

        self._skip = False



    def handle_starttag(self, tag, attrs):

        if tag in ("script", "style"):

            self._skip = True

        elif tag == "br":

            self.parts.append("\n")



    def handle_endtag(self, tag):

        if tag in ("script", "style"):

            self._skip = False

        elif tag in ("p", "div", "tr", "li", "h1", "h2", "h3", "table"):

            self.parts.append("\n")



    def handle_data(self, data):

        if not self._skip:

            self.parts.append(data)





def html_a_texto(html):

    parser = _HTMLTextExtractor()

    parser.feed(html)

    texto = unescape("".join(parser.parts))

    texto = re.sub(r"[ \t]+", " ", texto)

    lineas = [linea.strip() for linea in texto.splitlines()]

    return "\n".join(linea for linea in lineas if linea)





def cuerpo_correo(correo):

    if correo.plain:

        return correo.plain.strip()

    if correo.html:

        return html_a_texto(correo.html)

    if correo.snippet:

        return correo.snippet.strip()

    return "(sin contenido)"





def etiqueta_correo(correo):

    asunto = (correo.subject or "(sin asunto)").strip()

    remitente = (correo.sender or "desconocido").strip()

    fecha = (correo.date or "").strip()

    return f"{asunto} — {remitente} ({fecha})"





def etiqueta_cuenta(cuenta):

    nombre = cuenta.get("nombre") or cuenta["id"]

    email = cuenta.get("email") or ""

    return f"{nombre} ({email})" if email else nombre





@st.cache_resource

def gmail_client(cuenta_id: str):

    return get_gmail(cuenta_id)





st.set_page_config(page_title="Gmail IA", layout="wide")

st.title("📧 Gmail IA")



cuentas = listar_cuentas(solo_activas=True)

if not cuentas:

    st.error("No hay cuentas configuradas. Ejecuta **Agregar cuenta.bat**.")

    st.stop()



with st.sidebar:

    st.subheader("Cuenta")

    cuenta_id = st.selectbox(

        "Gmail",

        options=[c["id"] for c in cuentas],

        format_func=lambda cid: etiqueta_cuenta(next(c for c in cuentas if c["id"] == cid)),

        label_visibility="collapsed",

    )

    st.caption("Para otra cuenta: **Agregar cuenta.bat**")

    if st.button("🔄 Actualizar bandeja"):

        st.rerun()



cuenta = next(c for c in cuentas if c["id"] == cuenta_id)

gmail = gmail_client(cuenta_id)



if "respuesta_ia" not in st.session_state:

    st.session_state.respuesta_ia = ""



if st.session_state.get("cuenta_id_prev") != cuenta_id:

    st.session_state.respuesta_ia = ""

    st.session_state.correo_id_prev = None



messages = obtener_correos_no_leidos(gmail, limite=10, attachments="reference")



if not messages:

    st.info(f"No hay correos sin leer en **{etiqueta_cuenta(cuenta)}**.")

    st.stop()



opciones = {correo.id: etiqueta_correo(correo) for correo in messages}



correo_id = st.selectbox(

    "Selecciona un correo",

    options=list(opciones.keys()),

    format_func=lambda mid: opciones[mid],

)



correo = next(m for m in messages if m.id == correo_id)



if st.session_state.get("correo_id_prev") != correo_id:

    st.session_state.respuesta_ia = ""

    st.session_state.correo_id_prev = correo_id



st.subheader("📄 Contenido")



contenido = f"""Remitente:

{correo.sender}



Asunto:

{correo.subject}



Mensaje:

{cuerpo_correo(correo)}

"""



st.text_area("Correo", contenido, height=300, disabled=True)



if st.button("🤖 Generar respuesta IA"):

    with st.spinner("Generando respuesta..."):

        try:

            st.session_state.respuesta_ia = generar_respuesta(contenido)

        except Exception as e:

            st.session_state.respuesta_ia = f"ERROR IA: {e}"



if st.session_state.respuesta_ia:

    st.subheader("✍️ Respuesta IA")



    respuesta_editada = st.text_area(

        "Editar respuesta",

        value=st.session_state.respuesta_ia,

        height=250,

        key="respuesta_editada",

    )



    if st.button("📨 Enviar respuesta"):

        try:

            correo.reply(sender="me", msg_html=respuesta_editada)

            st.success("Respuesta enviada")

            st.session_state.respuesta_ia = ""

        except Exception as e:

            st.error(f"Error enviando: {e}")


