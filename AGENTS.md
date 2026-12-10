# AGENTS.md

Guía de contexto, estructura y convenciones del proyecto `pdf-bth-agent` para agentes de codificación.

## Resumen del proyecto

`pdf-bth-agent` es una utilidad en Python para generar en lote certificados académicos (BTH / Técnico Medio) y reconocimientos sindicales en formato PDF. El flujo lee registros desde archivos CSV y estampa el texto sobre plantillas PDF base utilizando **PyMuPDF** (`fitz`) y fuentes de **`pymupdf-fonts`**.

- **Lenguaje**: Python 3 (`3.10+`)
- **Dependencias principales** (`requerimientos.txt`):
  - `PyMuPDF==1.25.0` (importado como `fitz`)
  - `pymupdf-fonts==1.0.5`
- **Licencia**: MIT (`LICENSE`)

## Estructura del proyecto

```text
pdf-bth-agent/
├── main.py              # Punto de entrada; importa y ejecuta el generador activo
├── app/
│   ├── __init__.py      # Inicialización del paquete app
│   └── generator.py     # Lectura de CSV y generación de PDFs con PyMuPDF
├── data.csv             # CSV activo en raíz para flujos de certificado/sindical
├── data/                # CSVs por carrera/lote (p. ej. refactor.csv) y fuentes (.xlsx)
├── templates/           # [gitignored] Plantillas PDF base
├── stating/             # [gitignored] Zona de preparación (staging) de CSVs intermedios
├── outputs/             # [gitignored] PDFs generados (raíz y subcarpetas por carrera)
├── requerimientos.txt   # Dependencias Python (nombre en español, no requirements.txt)
├── .editorconfig        # Reglas de formato y estilo del editor
├── .gitignore           # Exclusiones de Git (incluye outputs/, templates/, stating/)
├── README.md            # Documentación general (actualmente vacía)
└── LICENSE              # Licencia MIT
```

### Plantillas existentes en `templates/` *(no versionadas en Git)*

- `certificado-2024.pdf`
- `certificado-2025.pdf`
- `certificado-sin-horas.pdf`
- `federacion-sindicato.pdf`
- `federacion-sindicato-2025.pdf`

## Flujos de generación (`app/generator.py`)

El módulo `app/generator.py` define la constante `OUTPUT_PATH = './outputs'` y organiza la lógica en parejas de funciones: una función pública que lee el CSV y una función privada `__crear_*` que abre la plantilla con `fitz.open()`, inserta el texto con `pagina.insert_text()` y guarda el resultado con `pdf.save()`.

| Función pública | Archivo CSV (UTF-8, sin encabezado) | Plantilla PDF | Salida generada | Notas |
| :--- | :--- | :--- | :--- | :--- |
| `certificado_2024()` | `./data.csv` -> `[nombres, horas, especialidad]` | `./templates/certificado-2024.pdf` | `./outputs/{nombres}.pdf` | Inserta `"TECNICO MEDIO"` y `"16"` fijos además de nombre y especialidad. |
| `certicado_sindical_2025()` | `./data.csv` -> `[grado, docente]` | `./templates/federacion-sindicato.pdf` | `./outputs/{grado} {docente}.pdf` | Concatena `grado + ' ' + docente`. |
| `certicado_sindical_2026()` | `./data.csv` -> `[docente]` | `./templates/federacion-sindicato.pdf` | `./outputs/{docente}.pdf` | Flujo actualmente invocado en `main.py`. |
| `certicado_carrera_2025(file_name)` | `./data/{file_name}.csv` -> `[cursoId, _, nombres, apellidos, carnet, especialidad]` | `./templates/certificado-2025.pdf` | `./outputs/{file_name}/{cursoId}-{estudiante}.pdf` | Usa fuentes `notosbo` y `spacemit`. Requiere que exista `./outputs/{file_name}/`. |

## Comandos de instalación y ejecución

Ejecutar siempre los comandos desde la **raíz del repositorio**, ya que todas las rutas en `app/generator.py` (`./data.csv`, `./data/...`, `./templates/...`, `./outputs`) son relativas al directorio de trabajo actual.

```bash
# Crear y activar entorno virtual (ejemplo)
python3 -m venv .venv
source .venv/bin/activate

# Instalar dependencias (notar el nombre del archivo)
pip install -r requerimientos.txt

# Ejecutar el generador configurado en main.py
python3 main.py
```

- **Pruebas y linters**: actualmente el proyecto no cuenta con una suite de pruebas automatizadas (`pytest`/`unittest`) ni herramientas de linting configuradas más allá de `.editorconfig`.

## Convenciones de código y estilo

- **Formato (`.editorconfig`)**:
  - Codificación `utf-8`, saltos de línea `lf`, salto de línea final obligatorio y sin espacios en blanco al final de las líneas.
  - Archivos `.py`: indentación de 4 espacios y longitud máxima de línea de 79 caracteres (PEP 8).
- **Idioma y encabezados**:
  - Usar español para nombres de funciones, variables, comentarios y documentación del dominio.
  - Mantener `# -*- coding: utf-8 -*-` en la primera línea de los archivos `.py`.
- **Nomenclatura existente**:
  - Varias funciones públicas conservan el prefijo `certicado_*` (sin la `f`). No renombrarlas salvo que el usuario solicite explícitamente un refactor, para evitar romper llamadas existentes.
  - Las funciones auxiliares de renderizado usan doble guion bajo inicial (`__crear_*`).

## Consideraciones y restricciones importantes

1. **CSVs sin fila de encabezado**: los lectores usan `csv.reader` con desempaquetado directo en cada fila (`for [...] in lector_csv:`). Incluir una fila de encabezados o un número distinto de columnas provocará `ValueError` o generará un PDF erróneo.
2. **Coordenadas en PyMuPDF**: `pagina.insert_text((x, y), ...)` trabaja en puntos PDF con origen en la esquina superior izquierda. Las coordenadas dependen del diseño de cada plantilla y del largo del texto (por ejemplo, en `certicado_carrera_2025` existen offsets de referencia en comentarios según especialidad). Verificar visualmente cualquier cambio de posición o tamaño de fuente.
3. **Directorios de salida**: `pdf.save(...)` no crea subdirectorios inexistentes. Antes de ejecutar flujos que escriban en `./outputs/{carrera}/`, asegurar que el directorio exista (o crearlo con `os.makedirs(..., exist_ok=True)` al implementar mejoras).
4. **Cierre de documentos PDF**: en código nuevo o refactorizado, preferir `with fitz.open(template_path) as pdf:` para liberar descriptores de archivo de forma segura.
5. **Privacidad y datos locales**: `data.csv`, `data/`, `stating/` y `outputs/` contienen datos personales reales (nombres y carnets). No copiar datos personales reales en código, commits ni documentación, y no modificar ni eliminar plantillas en `templates/` sin solicitud explícita.
