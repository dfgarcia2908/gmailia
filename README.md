# Gmail IA

Asistente inteligente para Gmail que clasifica correos automáticamente y permite responder con ayuda de IA local (Ollama).

## Características

- **Clasificación automática** de correos: URGENTE, IMPORTANTE, NORMAL, SPAM
- **Interfaz web** (Streamlit) para leer y responder correos con IA
- **Múltiples cuentas** Gmail simultáneamente
- **Descarga de adjuntos** organizados en carpetas (tutelas, desacatos, EPS, juzgados, otros)
- **IA local** con Ollama (phi3:mini) — sin enviar datos a la nube
- **Ejecutable** compilable con PyInstaller para Windows

## Requisitos

- Python 3.12+
- [Ollama](https://ollama.ai/) con el modelo `phi3:mini`
- Credenciales OAuth de Google (archivo `client_secret.json`)

## Instalación

1. **Clona el repositorio:**

   ```bash
   git clone https://github.com/dfgarcia2908/gmailia.git
   cd gmailia
   ```

2. **Crea un entorno virtual e instala dependencias:**

   ```bash
   python -m venv .venv
   .venv\Scripts\activate    # Windows
   # source .venv/bin/activate  # Linux/Mac
   pip install -r requirements.txt
   ```

3. **Configura las credenciales de Google:**

   - Ve a [Google Cloud Console](https://console.cloud.google.com/)
   - Crea un proyecto y habilita la API de Gmail
   - Descarga las credenciales OAuth como `client_secret.json`
   - Coloca el archivo en la raíz del proyecto

4. **Instala Ollama y descarga el modelo:**

   ```bash
   ollama pull phi3:mini
   ```

5. **Agrega tu cuenta Gmail:**

   ```bash
   python agregar_cuenta.py
   ```

   O en Windows: ejecuta `Agregar cuenta.bat`

## Uso

### Interfaz web (Streamlit)

```bash
python -m streamlit run app.py
```

O en Windows: ejecuta `Abrir Gmail IA.bat` o el acceso directo del escritorio.

### Clasificador automático (daemon)

```bash
python gmailia.py
```

O en Windows: ejecuta `lanzador.bat` o el acceso directo del escritorio.

### Crear accesos directos en el escritorio (Windows)

```bash
crear_boton_escritorio.bat
```

## Estructura del proyecto

```
gmailia/
├── app.py                  # Interfaz web Streamlit
├── gmailia.py              # Clasificador automático (daemon)
├── ia.py                   # Integración con Ollama
├── config.py               # Configuración general
├── cuentas.py              # Gestión de cuentas Gmail
├── gmail_utils.py          # Utilidades de la API de Gmail
├── agregar_cuenta.py       # Script para agregar cuentas
├── requirements.txt        # Dependencias Python
├── cuentas.json.example    # Ejemplo de configuración de cuentas
├── gmailia.spec            # Spec de PyInstaller
├── Abrir Gmail IA.bat      # Lanzador de la interfaz web
├── Abrir Gmail IA.vbs      # Lanzador VBS de la interfaz web
├── Agregar cuenta.bat      # Lanzador para agregar cuentas
├── lanzador.bat            # Lanzador del clasificador
├── lanzador.vbs            # Lanzador VBS del clasificador
└── crear_boton_escritorio.bat  # Crea accesos directos
```

## Configuración

### Cuentas

Las cuentas se almacenan en `cuentas.json`. Usa `agregar_cuenta.py` para agregar nuevas cuentas. Ver `cuentas.json.example` para el formato.

### Modelo de IA

Por defecto usa `phi3:mini` en `http://localhost:11434`. Puedes cambiar el modelo y la URL en `config.py`.

### Clasificación de adjuntos

Los adjuntos se organizan automáticamente en subcarpetas dentro de `documentos/`:
- `tutelas/` — Correos con "tutela" en el asunto
- `desacatos/` — Correos con "desacato" en el asunto
- `eps/` — Correos con "EPS" en el asunto
- `juzgados/` — Correos con "juzgado" en el asunto
- `otros/` — Resto de correos

## Notas de seguridad

- **Nunca subas** `client_secret.json`, `gmail_token.json`, ni la carpeta `tokens/` al repositorio
- El archivo `.gitignore` ya excluye estos archivos
- La IA corre 100% local con Ollama — tus correos no se envían a servicios externos

## Licencia

Uso personal.
