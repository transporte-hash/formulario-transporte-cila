import streamlit as st
import datetime
import requests
import gspread
from google.oauth2.service_account import Credentials

# --- 1. CONFIGURACIÓN DE LA PÁGINA ---
st.set_page_config(
    page_title="Formulario Salida Vehículos - CILA FOODS",
    page_icon="🚚",
    layout="centered"
)

# --- 2. CONEXIÓN CON GOOGLE SHEETS (VÍA SECRETS) ---
scopes = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]

@st.cache_resource
def conectar_google_sheets():
    # Se leen las credenciales guardadas en la sección "Secrets" de Streamlit Cloud
    credenciales = Credentials.from_service_account_info(
        st.secrets["gcp_service_account"], 
        scopes=scopes
    )
    cliente = gspread.authorize(credenciales)
    return cliente.open("Registro Salida Vehiculos").sheet1

try:
    hoja = conectar_google_sheets()
except Exception as e:
    st.error(f"Error al conectar con la base de datos de Google Sheets: {e}")

# --- 3. CONFIGURACIÓN DE WHATSAPP (Meta Cloud API) ---
WHATSAPP_TOKEN = "EAAjZBYyDiqcABSMGp7iJrjppPDrf4ljY492HmRFgeLhLgFu0shr5EF3nd4QaF9App3nAVe2QLr0rzAZClcmO27hQPNNRNHCEaggye91BXGEWrZAk1O403ioOOAgBVvVbDjd2K5ULQBFJzAwZBUhQb8Kg88unSro9bb6Da1dbKh0uChIt9WXGvZAcZCJdjdYuhdn2tVuJCOu56NinkCCFq1USzEAUYJBSniqAlOpNNnZBrNEnUvCpj1poNPd3CXpkQGlkr9adT1dJZAZC3vV0GuMsFhJuQ"
PHONE_NUMBER_ID = "1336931189493975"

# Números de los líderes a notificar (formato internacional sin '+' ni espacios)
LIDERES_WHATSAPP = ["573123179839"]

def enviar_whatsapp(numero_destino, placa, conductor, hora_salida, destino, hora_llegada):
    url = f"https://graph.facebook.com/v21.0/{PHONE_NUMBER_ID}/messages"
    headers = {
        "Authorization": f"Bearer {WHATSAPP_TOKEN}",
        "Content-Type": "application/json",
    }
    datos = {
        "messaging_product": "whatsapp",
        "to": numero_destino,
        "type": "template",
        "template": {
            "name": "salida_vehiculo",
            "language": {"code": "es_CO"},
            "components": [
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": placa},
                        {"type": "text", "text": conductor},
                        {"type": "text", "text": hora_salida},
                        {"type": "text", "text": destino},
                        {"type": "text", "text": hora_llegada},
                    ],
                }
            ],
        },
    }
    try:
        respuesta = requests.post(url, headers=headers, json=datos)
        return respuesta.status_code == 200
    except Exception as e:
        return False

# --- 4. INTERFAZ GRÁFICA PARA CONDUCTORES ---

# Logotipo corporativo
try:
    st.image("Logo Empresa.png", use_container_width=True)
except Exception:
    st.title("CILA FOODS")

st.title("🚚 Salida de Vehículo")
st.write("Diligencia la información antes de iniciar la ruta.")

lista_conductores = [
    "Fredy Hernán Muñoz Zambrano",
    "Edwin Javier Díaz Torres",
    "Rafael Armando Melo",
    "Fabio Giovany Guevara Nuñez",
    "Miguel Sichaca",
    "Jose Santiago Cajamarca Salgado",
    "Luis Fernando Riaño Garzon",
]
lista_placas = ["LLL722", "NOK499", "NTQ334", "LPY856", "LPY855", "NOK498"]
lista_lugares = ["CILA", "GRANJAS", "SEDE 2", "TALLER"]

# Formulario para evitar recargas continuas en el celular
with st.form(key="form_salida_conductor", clear_on_submit=True):
    conductor = st.selectbox("Nombre del Conductor *", lista_conductores)
    placa = st.selectbox("Placa del Vehículo *", lista_placas)
    
    col1, col2 = st.columns(2)
    with col1:
        lugar_inicio = st.selectbox("Lugar de Inicio *", lista_lugares)
    with col2:
        destino = st.selectbox("Destino *", lista_lugares)

    contenedor = st.text_input("N° de Contenedor o Plataforma")
    observaciones = st.text_area("Observaciones")

    st.write("---")
    st.write("**Fecha y Tiempos de Ruta**")

    fecha = st.date_input("Fecha", datetime.date.today())
    
    col3, col4 = st.columns(2)
    with col3:
        hora_inicio = st.time_input("Hora de Inicio", datetime.datetime.now().time())
    with col4:
        hora_llegada_estimada = st.time_input("Hora Estimada de Llegada")

    boton_enviar = st.form_submit_button("🚀 Enviar y Notificar Líderes")

# --- 5. LÓGICA DE ENVÍO Y REGISTRO ---
if boton_enviar:
    with st.spinner("Guardando información y enviando WhatsApp..."):
        # 1. Registrar fila en Google Sheets
        try:
            hoja.append_row([
                str(fecha),
                str(hora_inicio),
                str(hora_llegada_estimada),
                conductor,
                placa,
                lugar_inicio,
                destino,
                contenedor,
                observaciones,
            ])
            sheets_ok = True
        except Exception as e:
            sheets_ok = False
            st.error(f"Error al registrar en Google Sheets: {e}")

        # 2. Notificar por WhatsApp
        wa_ok = True
        for numero in LIDERES_WHATSAPP:
            exito = enviar_whatsapp(
                numero, 
                placa, 
                conductor, 
                str(hora_inicio), 
                destino, 
                str(hora_llegada_estimada)
            )
            if not exito:
                wa_ok = False

        # 3. Confirmación en pantalla
        if sheets_ok:
            st.success("✅ ¡Registro guardado exitosamente!")
            if wa_ok:
                st.info("📲 Se ha notificado a los líderes por WhatsApp.")
            else:
                st.warning("⚠️ Registro guardado, pero hubo un detalle al enviar el mensaje de WhatsApp.")

