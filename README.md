# CS2 Price Comparator

Script en Python para comparar precios de skins de Counter-Strike 2 entre **CSFloat** y **Steam**, calcular la ganancia neta estimada aplicando comisiones y guardar los resultados en un caché local (`cache_precios.json`) para evitar bloqueos por exceso de peticiones.

## Qué hace

- Consulta precios de una lista de skins (`market_hash_name`) en **CSFloat** y en una API externa de precios de Steam (**SteamAnalyst**, tier gratuito).
- Calcula la ganancia neta estimada en ambos sentidos aplicando comisiones:
  - **Steam:** `precio * 0.85` (15% de comisión).
  - **CSFloat:** `precio * 0.98` (2% de comisión).
- Guarda los datos en `cache_precios.json` junto con `ultima_actualizacion` (`time.time()`) y reutiliza las entradas vigentes dentro de `tiempo_maximo`.
- Corta el bucle (`break`) si detecta un error `429` (rate limit) para no seguir enviando peticiones a ciegas y conservar el progreso obtenido en la sesión.

## Por qué se usa una API externa para precios de Steam

Al principio intenté consultar directamente el endpoint público de Steam (`/market/priceoverview/`), pero aparecieron varios inconvenientes:

1. **Bloqueos `429` (Too Many Requests):** Steam aplica límites estrictos por IP y corta o bloquea rápido cuando se encadenan consultas, incluso agregando pausas (`time.sleep`) o probando con pocas skins.
2. **Sin API key oficial para ese endpoint:** La clave estándar de Steam Web API no habilita consultas masivas de precios de mercado a través de ese endpoint público.
3. **Pruebas con otras APIs:** Probé otras opciones donde el plan gratuito devolvía `402` en los endpoints de precios, hasta integrar **SteamAnalyst** (`GET /v1/prices` en su tier gratuito), que responde con precios de referencia en USD y límites claros por minuto y por día.
4. **JSON anidado:** La respuesta de SteamAnalyst devuelve el precio dentro de `data.price`, por lo que hubo que adaptar el parseo para leer el valor numérico correctamente.

Como el plan gratuito de SteamAnalyst tiene un cupo diario limitado, el caché local en `cache_precios.json` es fundamental para no gastar peticiones de más.

## Cómo usarlo

### Requisitos
- **Python 3**
- API key de CSFloat: página principal -> perfil -> desarrollador -> nueva clave.
- API key de SteamAnalyst: página principal -> general API key.
- **Librería `requests`:**

```bash
pip install requests