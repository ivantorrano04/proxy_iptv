from flask import Flask, request, Response
import requests
import urllib3

# Desactivamos los avisos de SSL para que no ensucien la consola
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

@app.route('/stream')
def proxy_stream():
    # Capturamos la URL completa DESPUÉS del ?url=
    # Esto evita que los '&' del token original rompan la petición
    url_real = request.url.split('url=')[1]
    
    # Cabeceras EXACTAS a las que pusiste en VLC
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://cdnlivetv.tv/",
        "Accept": "*/*",
        "Connection": "keep-alive"
    }

    print(f"\n--- NUEVA PETICIÓN ---")
    print(f"URL: {url_real[:80]}...")

    try:
        # Usamos una sesión para mantener la conexión abierta como hace VLC
        with requests.Session() as s:
            resp = s.get(url_real, headers=headers, stream=True, verify=False, timeout=10)
            
            print(f"Respuesta del servidor: {resp.status_code}")
            
            if resp.status_code != 200:
                return f"Error {resp.status_code} desde el origen", resp.status_code

            # Transmitimos los datos en trozos pequeños
            def generate():
                for chunk in resp.iter_content(chunk_size=128*1024):
                    yield chunk

            return Response(generate(), content_type=resp.headers.get('Content-Type'))

    except Exception as e:
        print(f"Error: {e}")
        return "Error en el túnel", 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, threaded=True)