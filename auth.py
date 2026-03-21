import os.path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

# If modifying these scopes, delete the file token.json.
SCOPES = ['https://www.googleapis.com/auth/drive.metadata.readonly', 'https://www.googleapis.com/auth/drive.file']

def get_drive_service():
    """Shows basic usage of the Drive v3 API.
    Lists the names and ids of the first 10 files the user has access to.
    """
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first
    # time.
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            # Try to get credentials from environment variables
            client_id = os.environ.get("GOOGLE_CLIENT_ID")
            project_id = os.environ.get("GOOGLE_PROJECT_ID")
            client_secret = os.environ.get("GOOGLE_CLIENT_SECRET")

            if not (client_id and project_id and client_secret):
                print("Error: Missing environment variables for Google Drive API. Please set GOOGLE_CLIENT_ID, GOOGLE_PROJECT_ID, and GOOGLE_CLIENT_SECRET in your .env file.")
                return None

            port = int(os.environ.get("PORT", 8080))
            redirect_uri = f"http://127.0.0.1:{port}/"
            
            print(f"\n--- OAuth Setup ---")
            print(f"Using Redirect URI: {redirect_uri}")
            print(f"Ensure this EXACT URI is added to 'Authorized redirect URIs' in your Google Cloud Console.")
            print(f"-------------------\n")

            client_config = {
                "installed": {
                    "client_id": client_id,
                    "project_id": project_id,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "auth_provider_x509_cert_url": "https://www.googleapis.com/oauth2/v1/certs",
                    "client_secret": client_secret,
                    "redirect_uris": [
                        redirect_uri
                    ]
                }
            }

            flow = InstalledAppFlow.from_client_config(
                client_config, SCOPES)
            creds = flow.run_local_server(host='127.0.0.1', port=port)
        # Save the credentials for the next run
        with open('token.json', 'w') as token:
            token.write(creds.to_json())

    return build('drive', 'v3', credentials=creds)

if __name__ == '__main__':
    service = get_drive_service()
    if service:
        print("Successfully authenticated and connected to Google Drive API.")
