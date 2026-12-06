# Guía de Uso y Verificación: Sistema de Control de Inventario TI (DevSecOps)

Este repositorio contiene una aplicación monolítica en Python (Flask) con arquitectura de alta disponibilidad, observabilidad local (Logs, Métricas y Trazas) y controles automáticos de seguridad CI/CD.

## Guía de Uso (Despliegue Local Paso a Paso)

### 1. Requisitos previos
- **Python 3.13+** instalado en el equipo.
- **Git** instalado para clonar el repositorio.

### 2. Instalación
Abre una terminal (PowerShell o Git Bash) y ejecuta los siguientes comandos:
```bash
git clone https://github.com
cd proyecto-devsecops
py -m pip install -r requirements.txt
```

### 3. Ejecución del sistema completo
Inicia el orquestador local (levanta el balanceador de carga, 2 instancias de la aplicación y el monitor de salud):
```bash
py orquestador.py
```
## Guía de Verificación (Cómo comprobar cada componente)

Una vez ejecutado `py orquestador.py`, verifica cada módulo siguiendo estos pasos:

1. **Verificar la Aplicación Web y Balanceo de Carga:**
   - Abre tu navegador en `http://localhost:8080`.
   - Verás el panel de **Sistema de Inventario** y el campo **Atendido por: Instancia-1**.
   - Haz clic en **"Descontar 1 unidad"** en cualquier producto y observa cómo disminuye el stock y alterna entre `Instancia-1` e `Instancia-2` lo cual se   verifica en el Trace_Id.

2. **Verificar Trazabilidad (Traces):**
   - En cada recarga de `http://localhost:8080`, verifica que el identificador único **Trace ID** cambie dinámicamente.

3. **Verificar Logs Centralizados (ELK / Filebeat):**
   - Abre el archivo `app.log` generado en la raíz del proyecto.
   - Comprueba que cada movimiento de inventario quedó registrado con fecha, hora y el mismo `Trace ID` mostrado en pantalla.

4. **Verificar Métricas (Prometheus):**
   - Ingresa en el navegador a `http://localhost:8080/metrics`.
   - Busca la línea `app_requests_total` para comprobar el conteo en tiempo real de las peticiones recibidas.

5. **Verificar Tolerancia a Fallos (Self-Healing):**
   - Ingresa a `http://localhost:8080/health` (debe responder `{"status": "healthy"}`).
   - El orquestador verifica este punto cada 5 segundos y reinicia automáticamente cualquier instancia que deje de responder.

6. **Verificar Seguridad y Pipeline CI/CD:**
   - Ejecuta localmente `py -m pip-audit` para comprobar que las dependencias están libres de vulnerabilidades conocidas.
   - Ve a la pestaña **Actions** en este repositorio de GitHub para verificar que el pipeline automático (`DevSecOps Local Pipeline`) pasó todas las pruebas en verde.

---

## Documentación Técnica Completa
Para revisar el diagrama de arquitectura detallado, configuración de alertas, prácticas de hardening y capturas de ejecución, consulta el archivo **[DOCUMENTACION_TECNICA.md](DOCUMENTACION_TECNICA.md)** y la carpeta **[evidencias/](evidencias/)**.

