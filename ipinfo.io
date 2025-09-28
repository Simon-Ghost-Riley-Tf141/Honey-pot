import requests
def get_geo(ip):
    try:
        response = requests.get(f"https://ipinfo.io/{ip}/json")
        return response.json().get("city", "Unknown") + ", " + response.json().get("country", "Unknown")
    except:
        return "Unknown"
