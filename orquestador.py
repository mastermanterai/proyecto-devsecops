import subprocess
import time
import threading
import urllib.request
from flask import Flask, Response

app_lb = Flask(__name__)

# Configuración de instancias locales (Escalabilidad)
INSTANCIAS = [
    {"nombre": "Instancia-1", "puerto": 5001, "proceso": None},
    {"nombre": "Instancia-2", "puerto": 5002, "proceso": None}
]
indice_actual = 0

def iniciar_instancia(inst):
    env = {"PORT": str(inst["puerto"]), "INSTANCE_NAME": inst["nombre"], "SYSTEMROOT": "C:\\Windows"}
    inst["proceso"] = subprocess.Popen(["py", "app.py"], env=env)
    print(f"[ORQUESTADOR] Iniciada {inst['nombre']} en puerto {inst['puerto']}")

# Mecanismo de recuperación ante fallos (Healthcheck + Reinicio automático)
def vigilante_salud():
    while True:
        time.sleep(5)
        for inst in INSTANCIAS:
            url = f"http://127.0.0.1:{inst['puerto']}/health"
            try:
                with urllib.request.urlopen(url, timeout=2) as resp:
                    if resp.status != 200:
                        raise Exception("Estado no saludable")
            except Exception:
                print(f"[ALERTA] {inst['nombre']} cayó. Reiniciando automáticamente...")
                if inst["proceso"]:
                    inst["proceso"].kill()
                iniciar_instancia(inst)

# Balanceador de carga local (Round-Robin en puerto 8080)
@app_lb.route('/', defaults={'path': ''})
@app_lb.route('/<path:path>')
def balanceador(path):
    global indice_actual
    inst = INSTANCIAS[indice_actual % len(INSTANCIAS)]
    indice_actual += 1
    url_destino = f"http://127.0.0.1:{inst['puerto']}/{path}"
    try:
        with urllib.request.urlopen(url_destino, timeout=3) as resp:
            contenido = resp.read()
            return Response(contenido, status=resp.status, content_type=resp.headers.get('Content-Type'))
    except Exception as e:
        return {"error": f"Fallo al conectar con {inst['nombre']}", "detalle": str(e)}, 502

if __name__ == '__main__':
    for inst in INSTANCIAS:
        iniciar_instancia(inst)
    time.sleep(2)
    hilo_vigilante = threading.Thread(target=vigilante_salud, daemon=True)
    hilo_vigilante.start()
    print("[BALANCEADOR] Escuchando en http://127.0.0.1:8080")
    app_lb.run(host='127.0.0.1', port=8080)
