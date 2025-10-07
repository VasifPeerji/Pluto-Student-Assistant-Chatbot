import requests
import json
from google.auth.transport.requests import Request
from google.oauth2.id_token import fetch_id_token
from google.auth.exceptions import DefaultCredentialsError
from user_operations import store_user_data
from dotenv import load_dotenv
import os

load_dotenv()
FIREBASE_WEB_API_KEY = os.getenv("FIREBASE_WEB_API_KEY")

def google_sign_in():
    try:
        auth_req = Request()
        id_token = fetch_id_token(auth_req, "https://identitytoolkit.googleapis.com/google.identity")

        url = f"https://identitytoolkit.googleapis.com/v1/accounts:signInWithIdp?key={FIREBASE_WEB_API_KEY}"
        payload = {
            "postBody": f"id_token={id_token}&providerId=google.com",
            "requestUri": "http://localhost",
            "returnSecureToken": True
        }
        headers = {"Content-Type": "application/json"}
        response = requests.post(url, data=json.dumps(payload), headers=headers)
        user_data = response.json()

        if "idToken" in user_data:
            print("Successfully signed in!", user_data)
            store_user_data(user_data)
            return user_data
        else:
            print("Authentication failed:", user_data)
            return None
    except DefaultCredentialsError:
        print("Could not fetch credentials. Make sure you are logged into Google.")
        return None
