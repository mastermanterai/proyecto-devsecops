import os
import uuid
import logging
from flask import Flask, request, jsonify, render_template_string
from prometheus_client import Counter, generate_latest, CONTENT_TYPE_LATEST

app = Flask(__name__)

# Logs locales para ELK/Filebeat
logging.basicConfig(
    filename='app.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - [TraceID: %(message)s]'
)

# Métricas para Prometheus
REQUEST_COUNT = Counter('app_requests_total', 'Total de peticiones HTTP', ['endpoint'])

# Secreto cargado desde entorno local
API_SECRET = os.getenv("APP_SECRET_KEY", "clave_local_segura")

# Base de datos simulada en memoria (Sistema de Inventario)
INVENTARIO = [
    {"id": 1, "producto": "Servidor Local Dell", "stock": 5},
    {"id": 2, "producto": "Switch Gigabit 24P", "stock": 12},
    {"id": 3, "producto": "Firewall Hardware", "stock": 3}
]

HTML_UI = """
<!DOCTYPE html>
<html>
<head><title>Sistema de Inventario DevSecOps</title></head>
<body style="font-family: Arial; margin: 40px; background: #f4f6f9;">
    <h2>Sistema de Inventario (Entorno Local)</h2>
    <p><b>Atendido por:</b> {{ instancia }} | <b>Trace ID:</b> <code>{{ trace_id }}</code></p>
    <table border="1" cellpadding="8" style="background: white; border-collapse: collapse;">
        <tr><th>ID</th><th>Producto</th><th>Stock</th><th>Acción</th></tr>
        {% for item in productos %}
        <tr>
            <td>{{ item.id }}</td><td>{{ item.producto }}</td><td>{{ item.stock }}</td>
            <td><a href="/vender/{{ item.id }}">Descontar 1 unidad</a></td>
        </tr>
        {% endfor %}
    </table>
    <br>
    <a href="/api/inventario">Ver JSON API</a> | <a href="/metrics">Ver Métricas Prometheus</a> | <a href="/health">Healthcheck</a>
</body>
</html>
"""

@app.route('/')
def home():
    trace_id = str(uuid.uuid4())
    instancia = os.getenv("INSTANCE_NAME", "Instancia-1")
    REQUEST_COUNT.labels(endpoint='/').inc()
    app.logger.info(f"{trace_id} - Consulta de inventario en {instancia} desde {request.remote_addr}")
    return render_template_string(HTML_UI, productos=INVENTARIO, instancia=instancia, trace_id=trace_id)

@app.route('/vender/<int:item_id>')
def vender(item_id):
    trace_id = str(uuid.uuid4())
    REQUEST_COUNT.labels(endpoint='/vender').inc()
    for item in INVENTARIO:
        if item["id"] == item_id and item["stock"] > 0:
            item["stock"] -= 1
            app.logger.info(f"{trace_id} - Venta registrada: {item['producto']} (Stock restante: {item['stock']})")
    return home()

@app.route('/api/inventario')
def api_inventario():
    trace_id = str(uuid.uuid4())
    REQUEST_COUNT.labels(endpoint='/api/inventario').inc()
    return jsonify({
        "sistema": "Control de Inventario TI",
        "instancia": os.getenv("INSTANCE_NAME", "Instancia-1"),
        "trace_id": trace_id,
        "datos": INVENTARIO
    })

@app.route('/health')
def health():
    return jsonify({"status": "healthy"}), 200

@app.route('/metrics')
def metrics():
    return generate_latest(), 200, {'Content-Type': CONTENT_TYPE_LATEST}

if __name__ == '__main__':
    puerto = int(os.getenv("PORT", 5000))
    app.run(host='127.0.0.1', port=puerto)
