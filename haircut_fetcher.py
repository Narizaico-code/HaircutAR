import requests

BARBER_API_URL = "http://localhost:3006/HaircutFiveFriends/api/v1/haircuts"

def fetch_haircut_image(haircut_id):
    """
    Obtiene la URL de la imagen de un corte desde el API y la descarga si es necesario.
    """
    try:
        response = requests.get(f"{BARBER_API_URL}/{haircut_id}")
        if response.status_code == 200:
            data = response.json()
            return data.get('imageUrl') or data.get('image')
        return None
    except Exception as exc:
        print(f"Error al obtener imagen: {exc}")
        return None

def get_all_haircuts():
    """
    Obtiene la lista completa de cortes para que el usuario elija.
    """
    try:
        response = requests.get(BARBER_API_URL)
        if response.status_code == 200:
            return response.json()
        return []
    except Exception as e:
        print(f"Error al listar cortes: {e}")
        return []
