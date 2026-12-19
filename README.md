# Gestor de Tareas (CLI + API)

Aplicación de gestión de tareas construida con **Python + FastAPI**, usando
**Programación Orientada a Objetos** y una **arquitectura en capas ligera**.
La interfaz de consola (CLI) y la API REST comparten exactamente la misma
lógica de negocio y la misma persistencia.

## Estructura del proyecto

```text
todo_app/
├── domain/
│   └── tarea.py          # Entidad Tarea, validaciones y excepciones de dominio
├── repositories/
│   └── archivo_repo.py   # Lee/escribe JSON en data/tareas.txt
├── services/
│   └── gestor_tareas.py  # Lógica de negocio (agregar, eliminar, completar, etc.)
├── interfaces/
│   ├── cli.py            # Menú interactivo de consola
│   └── api.py            # Endpoints FastAPI + esquemas Pydantic
├── data/
│   └── tareas.txt        # Persistencia (se crea automáticamente)
├── tests/
│   └── test_gestor.py    # Pruebas unitarias del gestor
├── main.py               # Punto de entrada (CLI o API + párrafo de diseño)
├── requirements.txt      # Dependencias
└── README.md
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

## Uso de la consola (CLI)

```bash
python main.py cli
```

Menú disponible:

- `1` Añadir tarea (ID autoincremental, estado pendiente).
- `2` Eliminar tarea por ID (mensaje amigable si no existe).
- `3` Marcar tarea como completada por ID.
- `4` Listar únicamente las tareas pendientes.
- `0` Salir.

Las tareas se guardan en `data/tareas.txt` tras cada cambio y se cargan al
iniciar, así que sobreviven entre ejecuciones.

## Uso de la API REST

Levantar el servidor:

```bash
python main.py api
# o directamente:
uvicorn interfaces.api:app --reload
```

La documentación interactiva (Swagger UI) queda disponible en:

- `http://127.0.0.1:8000/docs`

### Endpoints

| Método | Ruta            | Descripción                         | Respuesta |
|--------|-----------------|-------------------------------------|-----------|
| POST   | `/tareas`       | Añadir una tarea nueva              | 201       |
| DELETE | `/tareas/{id}`  | Eliminar una tarea                  | 200 / 404 |
| PUT    | `/tareas/{id}`  | Marcar una tarea como completada    | 200 / 404 |
| GET    | `/tareas`       | Listar solo tareas pendientes       | 200       |
| GET    | `/tareas/{id}`  | Obtener los detalles de una tarea   | 200 / 404 |

Cuerpo para `POST /tareas`:

```json
{ "titulo": "Comprar leche" }
```

Ejemplo de respuesta:

```json
{ "id": 1, "titulo": "Comprar leche", "completada": false }
```

### Prueba rápida con curl (PowerShell)

```powershell
# 1) Crear
curl -X POST http://127.0.0.1:8000/tareas -H "Content-Type: application/json" -d '{"titulo":"Comprar leche"}'

# 2) Listar pendientes
curl http://127.0.0.1:8000/tareas

# 3) Ver detalle (id=1)
curl http://127.0.0.1:8000/tareas/1

# 4) Completar (id=1)
curl -X PUT http://127.0.0.1:8000/tareas/1

# 5) Eliminar (id=1)
curl -X DELETE http://127.0.0.1:8000/tareas/1
```

También puedes probar los 5 endpoints desde `/docs`: entrar a
`http://127.0.0.1:8000/docs`, abrir cada operación, pulsar **Try it out** y
completar el cuerpo o el ID.

## Pruebas unitarias

```bash
python -m unittest discover -s tests
```

Las pruebas usan un archivo temporal, así que no modifican `data/tareas.txt`.

## Decisiones de diseño

- **Arquitectura en capas ligera:** `domain` (entidad y excepciones),
  `repositories` (persistencia), `services` (lógica de negocio) e `interfaces`
  (CLI y API). CLI y API delegan en `GestorTareas`; no contienen reglas de
  negocio ni leen/escriben archivos directamente.
- **Dict por ID:** `dict[int, Tarea]` dentro del gestor para búsquedas,
  eliminaciones y actualizaciones en O(1), frente a O(n) de una lista.
- **IDs autoincrementales y no reutilizables:** los genera el gestor y se
  guarda `siguiente_id` en el archivo, así sobreviven entre ejecuciones aunque
  se elimine la última tarea.
- **Persistencia segura:** JSON legible (`indent=2`, `ensure_ascii=False`) en
  un `.txt`; la carpeta y el archivo se crean automáticamente y un contenido
  vacío o corrupto se trata como estado inicial sin romper la aplicación.
- **Errores:** excepciones de dominio (`TituloInvalidoError`,
  `TareaNoEncontradaError`) que la CLI muestra como mensajes amigables y la
  API traduce a 400/404. Pydantic devuelve además 422 en entradas mal formadas.

El párrafo completo de diseño está al final de `main.py`.

## Lista de commits (pasos 0 a 12)

Un commit por paso, en este orden. Los comandos `git add` se ejecutan desde la
carpeta `todo_app/`:

| Paso | Commit | Archivos |
|------|--------|----------|
| 0 | `chore: estructura base del proyecto gestor de tareas` | `todo_app/` (estructura, `.gitignore`, `requirements.txt`, `README.md`, `main.py`, `interfaces/cli.py`, `data/.gitkeep`) |
| 1 | `feat: agregar entidad Tarea y excepciones de dominio` | `domain/tarea.py` |
| 2 | `feat: agregar gestor de tareas y alta de tareas en CLI` | `services/gestor_tareas.py`, `interfaces/cli.py` |
| 3 | `feat: eliminar tareas por id con manejo de inexistentes` | `services/gestor_tareas.py`, `interfaces/cli.py` |
| 4 | `feat: marcar tareas como completadas por id` | `services/gestor_tareas.py`, `interfaces/cli.py` |
| 5 | `feat: listar tareas pendientes en la CLI` | `services/gestor_tareas.py`, `interfaces/cli.py` |
| 6 | `feat: persistir tareas y contador de ids en archivo txt` | `repositories/archivo_repo.py`, `services/gestor_tareas.py` |
| 7 | `feat: agregar API FastAPI con endpoint POST /tareas` | `interfaces/api.py` |
| 8 | `feat: agregar endpoint DELETE /tareas/{id}` | `interfaces/api.py` |
| 9 | `feat: agregar endpoint PUT /tareas/{id} para completar` | `interfaces/api.py` |
| 10 | `feat: agregar endpoint GET /tareas de pendientes` | `interfaces/api.py` |
| 11 | `feat: agregar endpoint GET /tareas/{id}` | `services/gestor_tareas.py`, `interfaces/api.py` |
| 12 | `docs: tests, párrafo de diseño y README completo` | `tests/test_gestor.py`, `main.py`, `README.md` |

Ejemplo para un commit (paso 12):

```bash
git add tests/test_gestor.py main.py README.md
git commit -m "docs: tests, párrafo de diseño y README completo"
```

## Posibles preguntas de entrevista (con respuestas cortas)

1. **¿Por qué usaste un dict y no una lista para las tareas?**
   Porque buscar, actualizar o eliminar por ID es O(1) en promedio con un dict;
   con una lista habría que recorrerla (O(n)).

2. **¿Cómo evitas que se reutilicen los IDs eliminados?**
   El gestor guarda `siguiente_id` en `tareas.txt` y nunca lo decrementa; al
   cargar, lo ajusta si está por detrás del mayor ID existente.

3. **¿Quién genera los IDs?**
   El `GestorTareas`, nunca el usuario ni la CLI/API. La entidad `Tarea` solo
   recibe el ID ya asignado.

4. **¿Por qué inyectar el repositorio en el gestor?**
   Para desacoplar la lógica del almacenamiento y poder reutilizar el mismo
   gestor desde CLI y API (y sustituir el repo en pruebas).

5. **¿Dónde se valida el título y por qué?**
   En la entidad `Tarea` (dominio), así ninguna interfaz puede crear una tarea
   inválida. Pydantic además valida el cuerpo de la API y devuelve 422.

6. **¿Cómo se traducen los errores de dominio en la API?**
   `TareaNoEncontradaError` → 404; `TituloInvalidoError` → 400; errores de
   validación de Pydantic → 422. En la CLI se muestran como mensajes claros.

7. **¿Por qué guardar JSON dentro de un archivo `.txt`?**
   Porque el enunciado pide un archivo de texto; JSON con `indent=2` y
   `ensure_ascii=False` es legible y fácil de inspeccionar/depurar.

8. **¿Qué pasa si el archivo de persistencia está corrupto?**
   El repositorio detecta JSON inválido y devuelve un estado inicial vacío,
   para que la aplicación siga funcionando sin romperse.

9. **¿Por qué `GET /tareas` solo devuelve pendientes?**
   Porque el enunciado lo pide; el filtro vive en `GestorTareas.listar_pendientes()`
   para que CLI y API apliquen exactamente la misma regla.

10. **¿Cómo garantizas que CLI y API no dupliquen lógica?**
    Ambas son capas delgadas que solo delegan en `GestorTareas`; no acceden al
    archivo ni manipulan directamente el estado de las tareas.
