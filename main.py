import time
import requests
import json
import os

skins = ["Desert Eagle | Blaze (Factory New)","AK-47 | Fire Serpent (Minimal Wear)","AWP | Asiimov (Field-Tested)","USP-S | Kill Confirmed (Factory New)","AK-47 | Bloodsport (Factory New)","M4A1-S | Printstream (Factory New)","AK-47 | The Empress (Factory New)","AWP | Lightning Strike (Factory New)","Glock-18 | Fade (Factory New)"]
cache_previo = []
if os.path.exists("cache_precios.json") and os.path.getsize("cache_precios.json") > 0:
    try:
        with open("cache_precios.json", "r", encoding="utf-8") as archivo:
            cache_previo = json.load(archivo)
    except json.JSONDecodeError:
        cache_previo = []

def obtener_datos_skin(skin, api_key):
    #Steam------------------------------------------------------------------------------------------
    # precio_steam = None
    # url_steam = "https://steamcommunity.com/market/priceoverview/"
    # parametros_steam = {
    #     "appid": 730,
    #     "currency": 1,
    #     "market_hash_name": skin,
    # }
    # respuesta_steam = requests.get(url=url_steam, params=parametros_steam)

    # print("Steam status:", respuesta_steam.status_code)
    # if respuesta_steam.status_code == 429:
    #     print("Rate limit (429) de Steam alcanzado. Cortando consulta.")
    #     return {"error": "rate_limit"}

    # if respuesta_steam.status_code == 200:
    #     diccionario = respuesta_steam.json()
    #     precio_texto = diccionario.get("lowest_price")
    #     if precio_texto:
    #         precio_steam = float(
    #             precio_texto.replace("$", "").replace(",", "").strip()
    #         )
    #         print("Precio Steam:", precio_steam)
    # else:
    #     print(respuesta_steam.text)
    # SteamAnalyst (plan Free)
    precio_steam = None
    url_steam = "https://api.steamanalyst.com/v1/prices"
    parametros_steam = {
        "market_name": skin,
        "key": steam_api_key,
    }
    respuesta_steam = requests.get(url=url_steam, params=parametros_steam)
    print("SteamAnalyst status:", respuesta_steam.status_code)

    if respuesta_steam.status_code == 200:
      datos_steam = respuesta_steam.json()
      if isinstance(datos_steam, dict) and datos_steam.get("success"):
        datos_item = datos_steam.get("data") or {}
        valor = datos_item.get("price")
        if isinstance(valor, (int, float)):
          precio_steam = float(valor)
          print("Precio SteamAnalyst:", precio_steam)
    else:
      print(respuesta_steam.text)
    



    #CSFloat------------------------------------------------------------------------------------------


    precio_csfloat = None
    url_csfloat = "https://csfloat.com/api/v1/listings"
    api_key = api_key
    encabezados_csfloat = {"Authorization": api_key}
    parametros_csfloat = {"market_hash_name": skin,"limit": 5,"sort_by": "lowest_price", "type": "buy_now"}
    requests_csfloat = requests.get(url=url_csfloat, params=parametros_csfloat, headers=encabezados_csfloat)

    print("CSFloat status:", requests_csfloat.status_code)
    if requests_csfloat.status_code == 200:
            listados = requests_csfloat.json()["data"]
            if listados:
                precio_csfloat = listados[0]["price"] / 100
                print("Precio CSFloat:", precio_csfloat)
    else:
            print(requests_csfloat.text)



    #formulas------------------------------------------------------------------------------------------
    if precio_steam is not None and precio_csfloat is not None:
        precio_neto_csfloat = precio_csfloat * 0.98
        precio_neto_steam = precio_steam * 0.85
        ganancia_cs_a_steam = (((precio_neto_steam - precio_csfloat)/precio_csfloat)*100)
        ganancia_steam_a_cs = (((precio_neto_csfloat - precio_steam)/precio_steam)*100)
        return {
            "skin": skin,
            "precio_steam": precio_steam,
            "precio_csfloat": precio_csfloat,
            "ganancia_cs_a_steam": round(ganancia_cs_a_steam, 2),
            "ganancia_steam_a_cs": round(ganancia_steam_a_cs, 2),
            "ultima_actualizacion": time.time(),
        }
    return None

#validar key
def validar_api_key(api_key):
    if not api_key:
        return False

    url_csfloat = "https://csfloat.com/api/v1/listings"
    encabezados = {"Authorization": api_key}
    parametros = {"limit": 1}
    respuesta = requests.get(url=url_csfloat, params=parametros, headers=encabezados)
    return respuesta.status_code == 200


#final
api_key = input("Pegá tu API key de CSFloat: ").strip()
steam_api_key = input("Pegá tu API key: ").strip()
resultados = []
tiempo_maximo = 1800  # 30 minutos en segundos

if not validar_api_key(api_key):
    print("API key inválida o sin autorización (403). No se iniciará el recorrido.")
else:
    for s in skins:
        ahora = time.time()
        dato_cacheado = next((item for item in cache_previo if item["skin"] == s), None)

        if dato_cacheado is not None and (ahora - dato_cacheado["ultima_actualizacion"]) < tiempo_maximo:
            resultados.append(dato_cacheado)
            print(f"{s} -> desde caché (${dato_cacheado['precio_csfloat']})")
        else:
            datos = obtener_datos_skin(s, api_key)
            if datos and datos.get("error") == "rate_limit":
                print("Se detuvo el bucle para evitar más bloqueos de Steam.")
                break
            if datos is not None:
                resultados.append(datos)
                print(f"{datos['skin']} -> API CSFloat: ${datos['precio_csfloat']}")
            time.sleep(10)

if len(resultados) > 0:
    with open("cache_precios.json", "w", encoding="utf-8") as archivo:
        json.dump(resultados, archivo, indent=4, ensure_ascii=False)
    print(f"Se guardaron {len(resultados)} skins en cache_precios.json")
else:
    print("No se obtuvieron datos nuevos; no se sobrescribió el caché.")