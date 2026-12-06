# Sistema de Control de Inventario —  DevSecOps

## 1. Arquitectura y Funcionamiento
Aplicación monolítica en **Python (Flask)** que gestiona inventario de activos TI, ejecutada en infraestructura local mediante un orquestador propio (`orquestador.py`) con balanceo de carga y tolerancia a fallos
[Cliente / Navegador]
         │
         ▼
[Balanceador de Carga Local :8080] (Round-Robin + Healthcheck)
    ├──► [Instancia-1 :5001] ──► Logs (app.log -> Filebeat/ELK)
    └──► [Instancia-2 :5002] ──► Métricas (/metrics -> Prometheus/Grafana)

## 2. Despliegue Local
1. Instalar dependencias: `py -m pip install -r requirements.txt`
2. Iniciar entorno completo: `py orquestador.py`
3. Acceder a:
   - Aplicación Web: `http://localhost:8080`
   - Métricas Prometheus: `http://localhost:8080/metrics`
   - Healthcheck: `http://localhost:8080/health`

## 3. Observabilidad (Logs, Métricas y Trazas)
- **Logs (ELK):** Registro estructurado en app.log con configuración de ingesta en filebeat.yml.
- **Métricas y Alertas:** Contador app_requests_total expuesto en /metrics, configurado en prometheus.yml con regla crítica InstanciaCaida en alert_rules.yml.
- **Trazas:** Identificador único `UUIDv4` (`trace_id`) por cada solicitud HTTP.

## 4. Seguridad DevSecOps y Producción
- **Gestión de Secretos:** Variables cargadas desde .env local (excluido del repositorio mediante .gitignore).
- **CI/CD con Bloqueo de Vulnerabilidades:** Workflows en .github/workflows/devsecops.yml y .gitlab-ci.yml ejecutando pip-audit --strict para detener el despliegue ante vulnerabilidades.
- **Hardening y Alta Disponibilidad:** Enlace estricto a 127.0.0.1, balanceo entre 2 instancias y reinicio automático ante caídas.
- **Evidencias:** Capturas y disponibles en la carpeta `/evidencias`.
