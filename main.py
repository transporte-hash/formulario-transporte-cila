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

# --- 3. CONFIGURACIÓN DE WHATSAPP (VÍA SECRETS) ---
WHATSAPP_TOKEN = st.secrets["WHATSAPP_TOKEN"]
PHONE_NUMBER_ID = st.secrets.get("PHONE_NUMBER_ID", "1336931189493975")

# URL de la imagen para el encabezado del mensaje de WhatsApp (puedes cambiarla por la URL pública de tu logo)
URL_IMAGEN_ENCABEZADO = "https://images.unsplash.com/photo-1586528116311-ad8dd3c8310d?w=800&q=80"

# Lista de números telefónicos de los líderes a notificar
LIDERES_WHATSAPP = ["573123179839"]

def enviar_whatsapp(numero_destino, placa, conductor, lugar_inicio, destino, hora_salida, hora_llegada, info_extra):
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
                    "type": "header",
                    "parameters": [
                        {
                            "type": "image",
                            "image": {
                                "link": URL_IMAGEN_ENCABEZADO
                            }
                        }
                    ]
                },
                {
                    "type": "body",
                    "parameters": [
                        {"type": "text", "text": str(placa)},                          # {{1}}
                        {"type": "text", "text": str(conductor)},                      # {{2}}
                        {"type": "text", "text": str(lugar_inicio)},                   # {{3}}
                        {"type": "text", "text": str(destino)},                        # {{4}}
                        {"type": "text", "text": str(hora_salida)},                    # {{5}}
                        {"type": "text", "text": str(hora_llegada)},                   # {{6}}
                        {"type": "text", "text": str(info_extra or "Sin observaciones")}# {{7}}
                    ],
                }
            ],
        },
    }
    try:
        respuesta = requests.post(url, headers=headers, json=datos)
        return respuesta.status_code, respuesta.json()
    except Exception as e:
        return 500, {"error": str(e)}

# --- 4. INTERFAZ GRÁFICA PARA CONDUCTORES ---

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

# --- 5. LÓGICA DE ENVÍO Y DIAGNÓSTICO ---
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
            st.success("✅ ¡Registro guardado exitosamente en Google Sheets!")
        except Exception as e:
            st.error(f"Error al registrar en Google Sheets: {e}")

        # 2. Notificar por WhatsApp
        detalles_lista = []
        if contenedor:
            detalles_lista.append(f"Contenedor: {contenedor}")
        if observaciones:
            detalles_lista.append(f"Obs: {observaciones}")
        
        info_adicional = " | ".join(detalles_lista) if detalles_lista else "Sin observaciones"

        for numero in LIDERES_WHATSAPP:
            status_code, res_json = enviar_whatsapp(
                numero, 
                placa, 
                conductor, 
                lugar_inicio,
                destino,
                str(hora_inicio), 
                str(hora_llegada_estimada),
                info_adicional
            )
            
            if status_code == 200:
                st.info(f"📲 Notificación enviada con éxito a WhatsApp ({numero}).")
            else:
                st.error(f"⚠️ Error al enviar mensaje a {numero} (Código HTTP {status_code}):")
                st.json(res_json)

