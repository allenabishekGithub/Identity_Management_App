import requests
import urllib3
from requests.auth import HTTPBasicAuth

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

def get_self_description():
    url = "https://localhost:8090/api/selfDescription/" #8090 is for IDS provider, 8091 is for IDS connector
    username = "apiUser" #default for container: apiUser
    password = "passwordApiUser" #default for container: passwordApiUser

    try:
        response = requests.get(
            url,
            auth=HTTPBasicAuth(username, password),
            verify=False   # Disable SSL cert verify for local testing
        )
        response.raise_for_status()
        print("Status:", response.status_code)
        print("Response:")
        print(response.text)

    except requests.exceptions.RequestException as e:
        print("Error:", e)

if __name__ == "__main__":
    get_self_description()
