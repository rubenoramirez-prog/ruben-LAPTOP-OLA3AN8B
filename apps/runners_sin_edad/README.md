# Runners Sin Edad — Documentación Oficial del Sistema

> **Sistema Integral de Coaching y Seguimiento de Running ("A Tu Marca")**  
> Diseñado para atletas adultos (35+), principiantes y corredores de 5K/10K bajo la metodología de periodización del Coach Ruben Ramírez.

---

## 🏗️ 1. Arquitectura y Estructura del Proyecto

El sistema está desarrollado bajo **Arquitectura Hexagonal** estricta, garantizando la separación total entre la lógica de negocio, las reglas de dominio, los adaptadores de persistencia y la interfaz de usuario.

```text
apps/runners_sin_edad/
├── domain/
│   └── models.py            # Entidades de dominio, Value Objects y reglas de negocio
├── application/
│   └── services.py          # Casos de uso y servicios de aplicación
├── infrastructure/
│   └── repository.py        # Adaptadores de persistencia (SQLite con soporte serverless)
├── tests/
│   ├── test_runners.py      # Pruebas unitarias de dominio y servicios
│   └── test_server.py       # Pruebas de integración de la API FastAPI
├── coach.html               # Panel de administración para el Coach (Importador Markdown)
├── dashboard.html           # Dashboard interactivo del atleta (Móvil PWA & Métricas RPE)
├── main.py                  # Servidor FastAPI y enrutamiento principal
├── manifest.json            # PWA Web App Manifest
├── sw.js                    # Service Worker para capacidades offline
└── requirements.txt         # Dependencias Python (FastAPI, Uvicorn, Pydantic, Pytest)
```

---

## 🚀 2. Componentes y Módulos Principales

### A. Panel de Coach (`/coach.html`)
- **Importador Inteligente de Markdown:** Permite cargar y parsear planes de entrenamiento estructurados en texto y asignarlos automáticamente a los atletas.
- **Gestión de Atletas:** Listado general, creación de perfiles, asignación de bloques metodológicos (Base, Fuerza, Velocidad, Taper).
- **Módulos de Guía Metodológica:** Visualización de los 8 puntos clave de la metodología "A Tu Marca".

### B. Dashboard del Atleta (`/dashboard.html?id=<atleta-id>`)
- **Optimización Móvil (PWA iOS / Android):**
  - Barra de navegación inferior flotante con soporte para `safe-area` en dispositivos móviles modernos.
  - Diseño responsivo adaptado en Modo Pista (Azul marino/carbón, ámbar para fuerza, verde azulado para carrera).
- **Seguimiento de Entrenamientos y RPE:**
  - Registro diario de esfuerzo percibido (RPE 1-10), notas de entrenamiento y cumplimiento.
  - Visualización gráfica de bloques de entrenamiento y progresos.
- **Persistencia y Sincronización:** Almacenamiento local optimizado y comunicación con la API REST de FastAPI.

---

## ⚙️ 3. Ejecución Local y Pruebas

### Requisitos Previos
- Python 3.10+
- Entorno virtual activado

### Levantar el Servidor Local
```bash
python apps/run_main.py
```
El servidor se iniciará en `http://127.0.0.1:8000`.

### Ejecutar la Suite de Pruebas (Pytest)
```bash
python -m pytest -q apps/runners_sin_edad/tests/
```

---

## ☁️ 4. Despliegue en Producción (Vercel)

El proyecto está configurado para despliegue automático en **Vercel** como aplicación serverless Python:
- **Auto-seeding:** El servidor inicializa automáticamente los atletas de demostración (ej. `luis-arturo-gutiérrez`) en el arranque si la base de datos en `/tmp` o local no está inicializada.
- **URL de Producción:** Integrado con el flujo de CI/CD mediante `git push origin main`.
