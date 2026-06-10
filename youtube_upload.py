# youtube_upload.py
# - 업로드를 위한 간단한 유틸. OAuth2 installed app flow 사용.
# - 필요: client_secrets.json (Google Cloud에서 발급)
import os
import json
import httplib2
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube"]

def get_authenticated_service(client_secrets_file='client_secrets.json', credentials_file='youtube_credentials.json'):
    creds = None
    if os.path.exists(credentials_file):
        creds = Credentials.from_authorized_user_file(credentials_file, SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(client_secrets_file, SCOPES)
            creds = flow.run_local_server(port=0)
        with open(credentials_file, 'w') as f:
            f.write(creds.to_json())
    return build('youtube', 'v3', credentials=creds)

def upload_shorts(youtube, video_file, title="Short", description="", tags=None, privacyStatus="private"):
    body = {
        "snippet": {
            "title": title,
            "description": description,
            "tags": tags or [],
            "categoryId": "22"
        },
        "status": {
            "privacyStatus": privacyStatus,
            "selfDeclaredMadeForKids": False
        }
    }
    media = MediaFileUpload(video_file, chunksize=-1, resumable=True, mimetype='video/*')
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Upload progress: {int(status.progress() * 100)}%")
    print("Upload complete. Video id:", response.get("id"))
    return response.get("id")
