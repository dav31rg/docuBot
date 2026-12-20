# DocuBot

DocuBot es una aplicación de escritorio en Python para tareas básicas de gestión
de documentos PDF. La interfaz está construida con Tkinter y las operaciones PDF
con `pypdf`.

## Funciones

### Merge PDF

- Añade varios archivos PDF y muestra la lista en el orden de combinación.
- Permite quitar archivos y moverlos hacia arriba o abajo.
- Permite elegir el nombre y la ubicación del PDF resultante.
- Informa si un archivo no se puede leer, está dañado o requiere una contraseña.

### Extract PDF Pages

- Abre un PDF e indica su nombre y el total de páginas.
- Permite elegir páginas en la lista o escribir rangos.
- Acepta expresiones como `1,3,5`, `1-5` y `1,3,5-8,12`.
- Los números de página que muestra la aplicación empiezan en 1. El archivo
  resultante mantiene el orden original del documento.
- Indica cuántas páginas están seleccionadas y permite elegir el archivo de
  salida.

Los selectores aceptan extensiones `.pdf` y `.PDF`. Ambas herramientas evitan
reemplazar el documento de entrada. Los PDF que requieren una contraseña no se
procesan.

## Requisitos

- Python 3.12 o compatible.
- Tkinter disponible en el entorno de Python.
- `pypdf` para ejecutar la aplicación.
- `pytest` y Ruff para pruebas y análisis de código.

El proyecto utiliza el entorno virtual existente `.venv` en la raíz. No crees
otro entorno ni instales paquetes globalmente. Como `pyproject.toml` todavía no
define dependencias, instálalas dentro del entorno existente si hace falta:

```bash
source .venv/bin/activate
python -m pip install pypdf pytest ruff
```

Comprueba que se usa el intérprete del proyecto:

```bash
which python
python --version
```

La ruta de `python` debe apuntar a `docuBot/.venv/bin/python`.

## Ejecutar la aplicación

Desde la raíz del repositorio y con `.venv` activado:

```bash
PYTHONPATH=src python -m docubot.main
```

DocuBot abre una ventana con las pestañas **Merge PDF** y **Extract PDF Pages**.
En WSL se necesita un entorno gráfico compatible con Tkinter, como WSLg.

## Ejecutar las pruebas y Ruff

```bash
source .venv/bin/activate
PYTHONPATH=src python -m pytest tests -q
ruff check src tests
```

Las pruebas usan archivos temporales y no abren la interfaz gráfica.

## Estructura del proyecto

```text
src/docubot/
├── main.py                         # Inicializa la ventana y las pestañas
├── modules/
│   ├── merge_pdf/                  # Servicio y errores de combinación
│   └── extract_pdf_pages/          # Servicio y errores de extracción
└── ui/
    ├── merge_pdf_view.py           # Interfaz para combinar PDF
    └── extract_pdf_view.py         # Interfaz para extraer páginas

tests/unit/modules/
├── merge_pdf/                      # Pruebas del servicio de combinación
└── extract_pdf_pages/              # Pruebas del servicio de extracción
```

Cada servicio procesa PDF sin depender de Tkinter, de modo que la lógica puede
probarse directamente con pytest.
