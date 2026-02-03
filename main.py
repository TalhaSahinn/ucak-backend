from fastapi import FastAPI
import math
import requests
import urllib3

# 1. FastAPI nesnesini oluşturuyoruz
app = FastAPI()

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Konum Bilgileri
ISTANBUL_BOUNDS = {
    'lamin': 40.8,
    'lamax': 41.3,
    'lomin': 28.5,
    'lomax': 29.5
}
BENIM_KONUMUM = (41.0428, 29.0075)

def mesafeHesapla(lat1, lon1, lat2, lon2):
    R = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2)**2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

# 2. Flutter'ın istek atacağı adresi tanımlıyoruz
@app.get("/yakindaki-ucaklar")
def yakindaki_ucaklari_getir():
    url = "https://opensky-network.org/api/states/all"
    params = {
        'lamin': ISTANBUL_BOUNDS['lamin'],
        'lamax': ISTANBUL_BOUNDS['lamax'],
        'lomin': ISTANBUL_BOUNDS['lomin'],
        'lomax': ISTANBUL_BOUNDS['lomax']
    }

    try:
        response = requests.get(url, params=params, verify=False, timeout=10)
        data = response.json()

        ucak_listesi = []
        if data and 'states' in data and data['states']:
            for flight in data['states']:
                u_lat, u_lon = flight[6], flight[5]
                if u_lat and u_lon:
                    mesafe = mesafeHesapla(BENIM_KONUMUM[0], BENIM_KONUMUM[1], u_lat, u_lon)
                    ucak_listesi.append({
                        'kod': flight[1].strip() or "Bilinmiyor",
                        'mesafe_km': round(mesafe, 2),
                        'irtifa_m': flight[7],
                        'hiz_kmh': int(flight[9] * 3.6) if flight[9] else 0
                    })
            
            # Mesafeye göre sırala
            ucak_listesi.sort(key=lambda x: x['mesafe_km'])
            return {"durum": "basarili", "ucaklar": ucak_listesi}
        
        return {"durum": "basarili", "ucaklar": []}

    except Exception as e:
        return {"durum": "hata", "mesaj": str(e)}

# Not: ankarauçak() fonksiyonunu sildik çünkü artık API üzerinden çalışacağız.