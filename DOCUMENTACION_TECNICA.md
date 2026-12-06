# Documentación Técnica del Proyecto DevSecOps

## 1. Arquitectura del Sistema
El sistema implementa una arquitectura monolítica modularizada en **Python (Flask)** ejecutada en infraestructura local controlada, diseñada bajo principios de alta disponibilidad y seguridad por defecto:

```text
                       [ Usuario / Navegador Web ]
                                    │
                                    ▼
                 [ Balanceador de Carga (Puerto 8080) ]
                 (Distribución Round-Robin + Vigilante)
                        │                       │
           ┌────────────┴───────────┐           │
           ▼                        ▼           ▼
  [ Instancia-1 :5001 ]    [ Instancia-2 :5002 ]  (Healthcheck cada 5s)
           │                        │
           ├────────────────────────┤
           ▼                        ▼
   [ Archivo app.log ]      [ Endpoint /metrics ]
           │                        │
           ▼                        ▼
 [ Filebeat -> Stack ELK ]  [ Prometheus + Alertas ]
```

### Componentes principales:
- **Capa de Aplicación (`app.py`):** Gestiona el inventario de activos TI, expone vistas web, API REST (`/api/inventario`), salud (`/health`) y métricas (`/metrics`).
- **Capa de Orquestación (`orquestador.py`):** Actúa como proxy inverso local, reparte el tráfico entre dos nodos independientes y ejecuta recuperación automática ante fallos.

---

## 2. Instrucciones de Despliegue y Configuración
1. **Preparación de entorno:** Clonar el repositorio e instalar dependencias declaradas en `requirements.txt` (`flask`, `prometheus-client`, `pip-audit`).
2. **Variables de entorno (`.env`):** Definir `APP_SECRET_KEY`, `INSTANCE_NAME` y `PORT` localmente antes del arranque.
3. **Arranque en producción local:** Ejecutar `py orquestador.py`, lo que levanta automáticamente las instancias en los puertos `5001` y `5002` y abre el punto de entrada único en el puerto `8080`.

---

## 3. Descripción del Monitoreo y Observabilidad
- **Registros (Logs - Stack ELK):** Cada transacción genera una entrada estructurada en `app.log` con marca de tiempo, nivel de severidad, IP de origen y `TraceID`. El archivo `filebeat.yml` define la recolección automática hacia Elasticsearch.
- **Métricas y Alertas (Prometheus):** Se instrumentó el contador `app_requests_total` etiquetado por endpoint. El archivo `prometheus.yml` establece el raspado (*scraping*) cada 15 segundos y `alert_rules.yml` define la regla crítica `InstanciaCaida` cuando `up == 0`.
- **Trazas (Traces):** Cada solicitud genera un identificador único universal (`UUIDv4`) propagado entre la interfaz visual y el archivo de logs para rastrear el ciclo de vida completo de cada operación.

---

## 4. Prácticas de Seguridad Implementadas (DevSecOps)
- **Gestión segura de secretos:** Ninguna contraseña o clave API está escrita en el código fuente. Se cargan dinámicamente desde variables de entorno y el archivo `.env` está bloqueado en `.gitignore`.
- **Escaneo de vulnerabilidades con bloqueo automático:** Tanto GitHub Actions (`.github/workflows/devsecops.yml`) como GitLab CI (`.gitlab-ci.yml`) ejecutan `pip-audit --strict` en cada subida de código; si se detecta una vulnerabilidad crítica, el pipeline falla y bloquea la integración.
- **Endurecimiento (Hardening) local:** Los servicios enlazan sus sockets exclusivamente a la interfaz loopback (`127.0.0.1`), evitando exposición no autorizada en redes externas y deshabilitando el modo de depuración en ejecución.

---

## 5. Evidencias de Pruebas y Mejoras Aplicadas
- **Pruebas ejecutadas:** Se validó el escaneo limpio de dependencias (`pip-audit`), el balanceo de carga alternado entre instancias, el descuento transaccional de stock y la exposición de métricas en tiempo real (evidencias gráficas almacenadas en `/evidencias/Evidencias MSA.docx`).
- **Mejoras aplicadas durante el desarrollo:**
  1. Evolución de una API básica hacia un sistema funcional de inventario con interfaz visual.
  2. Incorporación de un hilo vigilante de salud (`vigilante_salud`) para garantizar reinicio automático sin intervención manual.
  3. Implementación de doble definición de pipeline (GitHub Actions y GitLab CI) para asegurar portabilidad entre plataformas DevOps.
