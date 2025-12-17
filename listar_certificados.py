from googleapiclient.discovery import build
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
import pickle
import os

SCOPES = ['https://www.googleapis.com/auth/drive.readonly']

# ---------------- AUTENTICACIÓN ----------------
creds = None
if os.path.exists('token.pickle'):
    with open('token.pickle', 'rb') as token:
        creds = pickle.load(token)

if not creds or not creds.valid:
    if creds and creds.expired and creds.refresh_token:
        creds.refresh(Request())
    else:
        flow = InstalledAppFlow.from_client_secrets_file(
            'client_secret.json', SCOPES)
        creds = flow.run_local_server(port=0)

    with open('token.pickle', 'wb') as token:
        pickle.dump(creds, token)

service = build('drive', 'v3', credentials=creds)

# ---------------- BUSCAR CARPETA ----------------
folder_name = "Certificados"

folder_results = service.files().list(
    q=f"mimeType='application/vnd.google-apps.folder' and name='{folder_name}'",
    fields="files(id, name)"
).execute()

folders = folder_results.get('files', [])

if not folders:
    print("❌ No se encontró la carpeta 'Certificados'")
    exit()

folder_id = folders[0]['id']

# ---------------- LISTAR ARCHIVOS ----------------
files_results = service.files().list(
    q=f"'{folder_id}' in parents",
    fields="files(name, modifiedTime)"
).execute()

files = files_results.get('files', [])

# ---------------- GUARDAR RESULTADO ----------------
with open("certificados.txt", "w", encoding="utf-8") as f:
    f.write("📜 CERTIFICADOS\n\n")
    for file in files:
        f.write(f"- {file['name']}\n")

print("✔ Certificados actualizados correctamente")
