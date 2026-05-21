import requests
import urllib.parse

route_url = "https://graphhopper.com/api/1/route?"

key = "b3669c8e-90d7-4deb-a80e-cd7863b5c3da"

CONSUMO_LITROS_POR_100KM = 8.0

def geocoding(location, key):
    
    while location == "":
        location = input("Ingresa la ubicación nuevamente: ")

    geocode_url = "https://graphhopper.com/api/1/geocode?"
    url = geocode_url + urllib.parse.urlencode({"q": location, "limit": "1", "key": key})

    replydata = requests.get(url)
    json_data = replydata.json()
    json_status = replydata.status_code

    if json_status == 200 and len(json_data["hits"]) != 0:
        json_data = requests.get(url).json()
        lat = json_data["hits"][0]["point"]["lat"]
        lng = json_data["hits"][0]["point"]["lng"]
        name = json_data["hits"][0]["name"]
        value = json_data["hits"][0]["osm_value"]

        country = json_data["hits"][0]["country"] if "country" in json_data["hits"][0] else ""
        state = json_data["hits"][0]["state"] if "state" in json_data["hits"][0] else ""

        if len(state) != 0 and len(country) != 0:
            new_loc = name + ", " + state + ", " + country
        elif len(country) != 0:
            new_loc = name + ", " + country
        else:
            new_loc = name

        print("API Geocoding para " + new_loc + " (Tipo: " + value + ")\n" + url)
    else:
        lat = "null"
        lng = "null"
        new_loc = location
        if json_status != 200:
            print("Estado Geocoding API: " + str(json_status) +
                  "\nMensaje de error: " + json_data["message"])

    return json_status, lat, lng, new_loc



while True:
    
    print("     Graphhopper - Calculadora de Rutas      ")
    

    
    loc1 = input("Ciudad de Origen: (q para salir): ")
    if loc1.lower() in ("q", "quit"):
        print("Saliendo del programa.")
        break

    orig = geocoding(loc1, key)

    
    loc2 = input("Ciudad de Destino (q para salir): ")
    if loc2.lower() in ("q", "quit"):
        print("Saliendo del programa.")
        break

    dest = geocoding(loc2, key)

    print("=================================================")

    if orig[0] == 200 and dest[0] == 200:
        
        op = "&point=" + str(orig[1]) + "%2C" + str(orig[2])
        dp = "&point=" + str(dest[1]) + "%2C" + str(dest[2])
        paths_url = route_url + urllib.parse.urlencode({"key": key, "vehicle": "car"}) + op + dp

        paths_status = requests.get(paths_url).status_code
        paths_data = requests.get(paths_url).json()

        print("Estado Routing API: " + str(paths_status))
        print("URL Routing API:\n" + paths_url)
        print("=================================================")
        print("Direcciones desde " + orig[3] + " hasta " + dest[3] + " (en auto)")
        print("=================================================")

        if paths_status == 200:
            
            distancia_km = paths_data["paths"][0]["distance"] / 1000
            distancia_millas = distancia_km / 1.61

            
            tiempo_ms = paths_data["paths"][0]["time"]
            seg = int(tiempo_ms / 1000 % 60)
            min_ = int(tiempo_ms / 1000 / 60 % 60)
            hr = int(tiempo_ms / 1000 / 60 / 60)

        
            combustible_litros = (distancia_km / 100) * CONSUMO_LITROS_POR_100KM

            print("Distancia del viaje : {:.2f} km / {:.2f} millas".format(
                distancia_km, distancia_millas))
            print("Duración del viaje  : {:02d}:{:02d}:{:02d} (hh:mm:ss)".format(hr, min_, seg))
            print("Combustible estimado: {:.2f} litros (consumo base: {} L/100km)".format(
                combustible_litros, CONSUMO_LITROS_POR_100KM))
            print("=================================================")

            
            print("RUTA DEL VIAJE:")
            print("=================================================")
            for i in range(len(paths_data["paths"][0]["instructions"])):
                texto = paths_data["paths"][0]["instructions"][i]["text"]
                dist_tramo = paths_data["paths"][0]["instructions"][i]["distance"]
                print("{} ( {:.2f} km / {:.2f} millas )".format(
                    texto, dist_tramo / 1000, dist_tramo / 1000 / 1.61))

            print("=================================================")

        else:
            print("Mensaje de error: " + paths_data["message"])
            
    else:
        print("No se pudo obtener la geocodificación de una o ambas ciudades.")
        