import streamlit as st
import datetime
import requests
import gspread
from google.oauth2.service_account import Credentials

# --- Conectar con Google Sheets ---
scopes = [
    "https://www.googleapis.com/auth/spreadsheets",
    "https://www.googleapis.com/auth/drive",
]
credenciales = Credentials.from_service_account_file("credenciales_google.json", scopes=scopes)
cliente = gspread.authorize(credenciales)

hoja = cliente.open("Registro Salida Vehiculos").sheet1

# --- Configuración de WhatsApp (Meta Cloud API) ---
WHATSAPP_TOKEN = "EAAjZBYyDiqcABSMGp7iJrjppPDrf4ljY492HmRFgeLhLgFu0shr5EF3nd4QaF9App3nAVe2QLr0rzAZClcmO27hQPNNRNHCEaggye91BXGEWrZAk1O403ioOOAgBVvVbDjd2K5ULQBFJzAwZBUhQb8Kg88unSro9bb6Da1dbKh0uChIt9WXGvZAcZCJdjdYuhdn2tVuJCOu56NinkCCFq1USzEAUYJBSniqAlOpNNnZBrNEnUvCpj1poNPd3CXpkQGlkr9adT1dJZAZC3vV0GuMsFhJuQ"
PHONE_NUMBER_ID = "1336931189493975"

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
    respuesta = requests.post(url, headers=headers, json=datos)
    return respuesta.json()

# --- Interfaz del formulario ---

st.image("Logo Empresa.png", width=250)

st.title("Formulario de Salida de Vehículo")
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

conductor = st.selectbox("Nombre del conductor", lista_conductores)
placa = st.selectbox("Placa del vehículo", lista_placas)
lugar_inicio = st.selectbox("Lugar de inicio", lista_lugares)
destino = st.selectbox("Destino", lista_lugares)
contenedor = st.text_input("N° de contenedor o plataforma")
observaciones = st.text_area("Observaciones")

st.write("---")
st.write("**Fecha y horas**")

fecha = st.date_input("Fecha", datetime.date.today())
hora_inicio = st.time_input("Hora de inicio", datetime.datetime.now().time())
hora_llegada_estimada = st.time_input("Hora estimada de llegada")

st.write("---")

if st.button("Enviar"):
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

    lideres = ["573123179839"]  # números de tus líderes, SIN '+' ni espacios

    for numero in lideres:
        resultado = enviar_whatsapp(numero, placa, conductor, str(hora_inicio), destino, str(hora_llegada_estimada))
        st.write(resultado)  # temporal, para ver si se envió bien

    st.success("✅ Registro guardado y líderes notificados")