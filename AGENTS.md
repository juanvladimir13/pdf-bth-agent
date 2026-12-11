# AGENTS.md

Guía de contexto, estructura y convenciones del proyecto `pdf-bth-agent` para agentes de codificación.

## Resumen del proyecto

`pdf-bth-agent` es una utilidad en Python para generar en lote certificados académicos (BTH / Técnico Medio) y reconocimientos sindicales en formato PDF. Cuenta con un motor genérico y parametrizable (`app/models.py` y `app/certificado_pdf.py`) que lee registros desde archivos CSV o iterables de diccionarios y estampa texto sobre plantillas PDF base utilizando **PyMuPDF** (`fitz`) y fuentes de **`pymupdf-fonts`**.

- **Lenguaje**: Python 3 (`3.10+`)
- **Dependencias principales** (`requerimientos.txt`):
  - `PyMuPDF==1.25.0` (importado como `fitz`)
  - `pymupdf-fonts==1.0.5`
- **Licencia**: MIT (`LICENSE`)

## Estructura del proyecto

```text
pdf-bth-agent/
├── main.py                  # Punto de entrada; importa y ejecuta egreso_carrera()
├── app/
│   ├── __init__.py          # Re-exportaciones públicas del paquete app
│   ├── models.py            # Dataclass CampoTexto y alias de tipos
│   ├── certificado_pdf.py   # Motor genérico de lectura CSV y generación de PDFs
│   ├── egreso_carrera.py    # Flujo activo de certificados de egreso (2025/2026)
│   ├── sindical.py          # Flujo de reconocimientos sindicales (2026)
│   └── tecnico_medio.py     # Flujo de certificados Técnico Medio (2024)
├── data/                    # [gitignored] CSVs por carrera/lote y fuentes (.xlsx)
├── templates/               # [gitignored] Plantillas PDF base
├── stating/                 # [gitignored] Zona de preparación (staging) de CSVs
├── outputs/                 # [gitignored] PDFs generados (raíz y subcarpetas)
├── requerimientos.txt       # Dependencias Python (nombre en español, no requirements.txt)
├── .editorconfig            # Reglas de formato y estilo del editor
├── .gitignore               # Exclusiones de Git (data/, docs/, outputs/, templates/, stating/)
├── README.md                # Documentación general (actualmente vacía)
└── LICENSE                  # Licencia MIT
```

### Plantillas existentes en `templates/` *(no versionadas en Git)*

- `certificado-2024.pdf`
- `certificado-2025.pdf`
- `certificado-2026.pdf`
- `certificado-sin-horas.pdf`
- `federacion-sindicato.pdf`
- `federacion-sindicato-2025.pdf`

## Arquitectura y motor genérico

La generación de PDFs está desacoplada en dos módulos base y módulos independientes por flujo:

### Modelos (`app/models.py`)

- `CampoTexto` (`@dataclass(frozen=True)`): define cada texto a estampar sobre una plantilla PDF:
  - `valor`: plantilla `str` evaluada con `format_map(datos)` (admite `{campo}` o texto literal fijo) o `Callable[[Registro], str]`.
  - `posicion`: tupla `(x, y)` fija o `Callable[[Registro, str], tuple[float, float]]`.
  - `tamano_fuente: float = 12`
  - `fuente: str | None = None` (solo se envía `fontname` a PyMuPDF cuando no es `None`).
  - `color: tuple[float, float, float] = (0, 0, 0)`
  - `pagina: int | None = None` (si es `None`, usa `numero_pagina` de la llamada).
- Alias de tipos: `Registro`, `ValorTexto`, `PosicionTexto`, `PatronSalida`.

### Motor de generación (`app/certificado_pdf.py`)

- `generar_pdf(plantilla, ruta_salida, campos, datos=None, numero_pagina=0) -> Path`: abre la plantilla con `with fitz.open(...) as pdf:`, estampa los campos (acepta `CampoTexto` o diccionarios planos), crea directorios padre antes de guardar y retorna el `Path` generado.
- `generar_certificados(plantilla, registros, campos, patron_salida, directorio_salida='./', numero_pagina=0, transformar_registro=None) -> list[Path]`: procesa cualquier iterable de diccionarios, resuelve y valida todas las rutas antes de generar el primer PDF, y renombra duplicados dentro del mismo lote con sufijos ` (2)`, ` (3)`, etc.
- `generar_certificados_csv(ruta_csv, plantilla, campos, patron_salida, columnas=None, directorio_salida='./', tiene_encabezado=False, delimitador=',', codificacion='utf-8-sig', numero_pagina=0, transformar_registro=None) -> list[Path]`: lee registros desde CSV y delega en `generar_certificados(...)`.
- Auxiliares internos con doble guion bajo: `__normalizar_campo`, `__sanitizar_segmento`, `__resolver_ruta_salida`, `__ruta_sin_duplicar` y `__leer_csv`.

### Flujos de generación disponibles (`app/`)

Todos los flujos están re-exportados en `app/__init__.py` y delegan en `generar_certificados_csv(...)`:

| Módulo | Función pública | Entrada CSV (sin encabezado, `utf-8-sig`) | Plantilla PDF | Salida generada | Notas |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `app/egreso_carrera.py` | `egreso_carrera()` | `./data/certificado-2026.csv` -> `(curso, _ignorar, nombres, apellidos, carnet, especialidad)` | `./templates/certificado-2026.pdf` | `./outputs/{especialidad}/{curso}/{nombres} {apellidos}.pdf` | **Flujo activo en `main.py`**. Usa fuentes `notosbo` y `spacemit`. |
| `app/sindical.py` | `sindical_2026()` | `./data.csv` -> `(docente,)` | `./templates/federacion-sindicato.pdf` | `./outputs/{docente}.pdf` | Estampa `docente` en `(190, 290)` con tamaño `20`. |
| `app/tecnico_medio.py` | `tecnico_medio_2024()` | `./data.csv` -> `(nombres, horas, especialidad)` | `./templates/certificado-2024.pdf` | `./outputs/{nombres}.pdf` | Inserta `"TECNICO MEDIO"` y `"16"` fijos además de `nombres` y `especialidad`. |

### Cómo agregar un nuevo flujo

1. Crear un módulo dedicado en `app/` siguiendo el patrón de `app/egreso_carrera.py`, `app/sindical.py` o `app/tecnico_medio.py`.
2. Declarar las constantes de ruta (`INPUT_DATA`, `TEMPLATE_NAME`, `OUTPUT_PATH`), definir la lista de `CampoTexto` y delegar en `generar_certificados_csv(...)`.
3. Re-exportar la función (y el módulo si no colisiona en nombre) en `app/__init__.py` y actualizar `__all__`.

## Comandos de instalación y ejecución

Ejecutar siempre los comandos desde la **raíz del repositorio**, ya que todas las rutas de entrada, plantillas y salida en los módulos de `app/` (`./data.csv`, `./data/...`, `./templates/...`, `./outputs`) son relativas al directorio de trabajo actual.

```bash
# Crear y activar entorno virtual (ejemplo)
python3 -m venv .venv
source .venv/bin/activate

# Instalar dependencias (notar el nombre del archivo)
pip install -r requerimientos.txt

# Ejecutar el generador configurado en main.py
python3 main.py
```

- **Pruebas y linters**: el repositorio versionado no cuenta con una suite de pruebas automatizadas (`pytest`/`unittest`) ni herramientas de linting configuradas más allá de `.editorconfig`. Al verificar cambios en Python, compilar sintaxis con `python3 -m py_compile app/*.py main.py` y comprobar las reglas de `.editorconfig`.

## Convenciones de código y estilo

- **Formato (`.editorconfig`)**:
  - Codificación `utf-8`, saltos de línea `lf`, salto de línea final obligatorio y sin espacios en blanco al final de las líneas.
  - Archivos `.py`: indentación de 4 espacios y longitud máxima de línea de 79 caracteres (PEP 8).
- **Idioma y encabezados**:
  - Usar español para nombres de funciones, variables, docstrings, comentarios y documentación del dominio.
  - Mantener `# -*- coding: utf-8 -*-` en la primera línea de los archivos `.py`.
- **Nomenclatura y exportaciones**:
  - Los módulos de flujo usan nombres descriptivos del dominio (`egreso_carrera.py`, `sindical.py`, `tecnico_medio.py`) y sus funciones públicas retornan `list[Path]`.
  - Evitar colisiones en `app/__init__.py` entre nombres de submódulos y funciones re-exportadas (por ejemplo, `egreso_carrera` se exporta como función y no como submódulo porque comparten nombre).
  - Las funciones auxiliares internas del motor usan doble guion bajo inicial (`__leer_csv`, `__resolver_ruta_salida`, etc.).

## Consideraciones y restricciones importantes

1. **Lectura de CSV (`__leer_csv`)**: usa `utf-8-sig` por defecto (soporta BOM de Excel), omite filas vacías y aplica `.strip()` a cada celda. Si `tiene_encabezado=False`, es obligatorio indicar `columnas`; cualquier fila con distinta cantidad de columnas lanza `ValueError` indicando el número de línea. Los flujos existentes en `app/` esperan CSV sin encabezado.
2. **Coordenadas en PyMuPDF**: `pagina.insert_text((x, y), ...)` trabaja en puntos PDF con origen en la esquina superior izquierda. Las coordenadas dependen del diseño de cada plantilla y del largo del texto (en `app/egreso_carrera.py` se conservan offsets de referencia en comentarios según especialidad). Verificar visualmente cualquier cambio de posición o tamaño de fuente.
3. **Rutas de salida, directorios y duplicados**:
   - `generar_pdf` crea los subdirectorios padre automáticamente justo antes de guardar (`ruta_destino.parent.mkdir(parents=True, exist_ok=True)`), evitando crear carpetas vacías si la plantilla no puede abrirse.
   - `__resolver_ruta_salida` formatea cada segmento con los datos originales (permitiendo especificadores como `{id:03d}`), sanitiza `/` y `\` dentro de los valores y rechaza segmentos vacíos o que empiecen con `.` (`.`, `..`, nombres ocultos) con `ValueError` por número de registro.
   - `generar_certificados` valida todas las rutas del lote antes de generar el primer PDF y renombra duplicados dentro del mismo lote con sufijos ` (2)`, ` (3)`, etc. (entre ejecuciones distintas los archivos existentes se sobrescriben).
4. **Cierre de documentos PDF**: el motor abre las plantillas con `with fitz.open(str(plantilla)) as pdf:` para liberar descriptores de archivo de forma segura; mantener este patrón en cualquier extensión futura.
5. **Privacidad y datos locales**: `data.csv`, `data/`, `stating/` y `outputs/` contienen datos personales reales (nombres y carnets). No copiar datos personales reales en código, commits ni documentación, no exponer valores de registros en mensajes de error de ruta y no modificar ni eliminar plantillas en `templates/` sin solicitud explícita.
