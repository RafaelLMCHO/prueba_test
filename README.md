# Gestor de Tareas (CLI + API)

Aplicación de gestión de tareas construida con **Python + FastAPI**, usando
**Programación Orientada a Objetos** y una **arquitectura en capas ligera**.
La interfaz de consola (CLI) y la API REST comparten la misma lógica de negocio
y la misma persistencia.

## Estructura del proyecto

```text
todo_app/
├── domain/          # Entidad Tarea y excepciones de dominio
├── repositories/    # Persistencia en archivo de texto (JSON en .txt)
├── services/        # Lógica de negocio (GestorTareas)
├── interfaces/      # CLI y API (FastAPI)
├── data/            # Archivo de persistencia (tareas.txt)
├── tests/           # Pruebas básicas del gestor
├── main.py          # Punto de entrada (CLI o API)
└── requirements.txt # Dependencias
```

## Requisitos

- Python 3.10 o superior.

## Instalación (entorno virtual)

Se recomienda usar un entorno virtual para aislar las dependencias del proyecto.
Los comandos siguientes se ejecutan desde la carpeta `todo_app/`.

1. Crear el entorno virtual:

```bash
python -m venv .venv
```

2. Activar el entorno virtual:

```powershell
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

```bash
# Linux / macOS
source .venv/bin/activate
```

3. Instalar dependencias dentro del entorno activo:

```bash
pip install -r requirements.txt
```

> Nota: la carpeta `.venv/` no se versiona (ya está incluida en `.gitignore`).
> Para ejecutar el proyecto sin activar el entorno, también puedes usar
> directamente `.\.venv\Scripts\python.exe` en Windows.

## Uso

### Consola (CLI)

```bash
python main.py cli
```

### API (FastAPI + uvicorn)

```bash
python main.py api
# o directamente:
uvicorn interfaces.api:app --reload
```

La documentación interactiva queda disponible en `http://127.0.0.1:8000/docs`.

## Estado del proyecto

Paso 0 completado: base del proyecto (estructura, dependencias y punto de entrada).
Los siguientes pasos agregarán dominio, CLI, persistencia, API y pruebas de forma
incremental.
