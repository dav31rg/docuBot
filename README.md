# DocuBot

DocuBot es una aplicación de escritorio desarrollada en Python para la gestión básica de documentos PDF. Cuenta con una interfaz gráfica construida con Tkinter y utiliza `pypdf` para procesar los documentos.

## Funciones

### Merge PDF

- Añade varios archivos PDF y muestra la lista en el orden de combinación.
- Permite quitar archivos y moverlos hacia arriba o abajo.
- Permite elegir el nombre y la ubicación del PDF resultante.
- Informa si un archivo no se puede leer, está dañado o requiere una contraseña.

### Extract PDF Pages

- Abre un PDF e indica su nombre y el total de páginas.
- Permite elegir páginas individualmente o escribir rangos.
- Acepta expresiones como `1,3,5`, `1-5` y `1,3,5-8,12`.
- Los números de página empiezan en 1.
- El archivo resultante mantiene el orden original del documento.
- Indica cuántas páginas están seleccionadas y permite elegir el archivo de salida.

Los selectores aceptan extensiones `.pdf` y `.PDF`. Ambas herramientas evitan reemplazar el documento de entrada. Los PDF que requieren una contraseña no se procesan.

## Descargar para Windows

Puedes descargar la versión ejecutable de DocuBot desde GitHub Releases.

**[Descargar DocuBot v1.0.0](https://github.com/dav31rg/docuBot/releases/tag/v1.0.0)**

1. Accede a la página de Releases.
2. Descarga `DocuBot.exe` desde la sección Assets.
3. Ejecuta el archivo para abrir la aplicación.

No necesitas instalar Python ni configurar dependencias para utilizar esta versión.

> Nota: Windows puede mostrar una advertencia de seguridad porque el ejecutable no cuenta con una firma digital. Descarga el archivo únicamente desde el repositorio oficial de DocuBot.

## Requisitos para desarrollo

- Python 3.12 o compatible.
- Tkinter disponible en el entorno de Python.
- `pypdf` para procesar documentos PDF.
- `pytest` para ejecutar pruebas.
- Ruff para análisis de código.
- PyInstaller para generar el ejecutable de Windows.

## Configuración del entorno de desarrollo

Clona el repositorio:

```bash
git clone https://github.com/dav31rg/docuBot.git
cd docuBot
```

Crea un entorno virtual:

### Windows (PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### Linux / WSL

```bash
python -m venv .venv
source .venv/bin/activate
```

Instala las dependencias del proyecto:

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

## Ejecutar la aplicación

Desde la raíz del repositorio y con el entorno virtual activado:

```bash
python -m docubot.main
```

Si ejecutas el proyecto directamente desde el código fuente sin instalar el paquete:

```bash
PYTHONPATH=src python -m docubot.main
```

En WSL se necesita un entorno gráfico compatible con Tkinter, como WSLg.

## Ejecutar las pruebas

```bash
python -m pytest tests -q
```

Las pruebas utilizan archivos temporales y no requieren abrir la interfaz gráfica.

## Análisis de código

Ejecuta Ruff para verificar el código:

```bash
ruff check src tests
```

## Generar el ejecutable de Windows

Para generar una versión independiente de DocuBot, utiliza PyInstaller desde Windows.

Desde PowerShell, en la raíz del repositorio y con el entorno virtual activado:

```powershell
pyinstaller --clean --noconfirm --onefile --windowed --name DocuBot --paths src src\docubot\main.py
```

El ejecutable se generará en:

```text
dist/
└── DocuBot.exe
```

**Importante:** PyInstaller debe ejecutarse en Windows para generar un ejecutable `.exe`. Si se ejecuta desde Linux o WSL, generará un ejecutable para Linux.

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

Cada servicio procesa PDF sin depender de Tkinter, de modo que la lógica puede probarse directamente con pytest.

## Tecnologías utilizadas

- **Lenguaje:** Python
- **Interfaz gráfica:** Tkinter
- **Procesamiento PDF:** pypdf
- **Pruebas:** pytest
- **Análisis de código:** Ruff
- **Empaquetado:** PyInstaller