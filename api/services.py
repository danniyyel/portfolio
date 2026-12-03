import requests
from django.conf import settings

def consultar_google_maps_ubicacion(direccion: str) -> dict:
    """
    Integración externa con Google Maps Geocoding API.
    Requiere EXTERNAL_API_KEY configurada en variables de entorno.
    """
    api_key = settings.EXTERNAL_API_KEY
    if not api_key:
        return {
            'provider': 'Google Maps Geocoding API',
            'status': 'MISSING_API_KEY',
            'query': direccion,
            'message': 'Configura EXTERNAL_API_KEY en Render o entorno local para obtener coordenadas reales.'
        }

    url = 'https://maps.googleapis.com/maps/api/geocode/json'
    params = {'address': direccion, 'key': api_key}
    response = requests.get(url, params=params, timeout=10)
    response.raise_for_status()
    data = response.json()

    results = data.get('results', [])
    if not results:
        return {'provider': 'Google Maps Geocoding API', 'status': data.get('status'), 'results': []}

    top = results[0]
    return {
        'provider': 'Google Maps Geocoding API',
        'status': data.get('status'),
        'formatted_address': top.get('formatted_address'),
        'location': top.get('geometry', {}).get('location'),
        'place_id': top.get('place_id'),
    }
