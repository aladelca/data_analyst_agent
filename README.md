# Data Analyst Agent

Una aplicación Django que permite cargar datasets (CSV, XLSX) y chatear con un agente de análisis de datos inteligente que utiliza el Code Interpreter de OpenAI.

## Características

- 📊 **Carga de Datasets**: Soporte para archivos CSV y Excel (.xlsx, .xls)
- 🤖 **Agente Inteligente**: Chat con un analista de datos que puede interpretar preguntas y generar código
- 💬 **Conversaciones**: Historial de conversaciones con el agente
- 📈 **Análisis Automático**: Generación automática de código Python para análisis de datos
- 🎨 **Interfaz Moderna**: UI responsive con Bootstrap 5
- 🔒 **Autenticación**: Sistema de usuarios integrado

## Instalación

### 1. Clonar el repositorio
```bash
git clone <url-del-repositorio>
cd data_analyst_agent
```

### 2. Crear entorno virtual
```bash
python -m venv venv
source venv/bin/activate  # En Windows: venv\Scripts\activate
```

### 3. Instalar dependencias

**Opción A: Instalación automática (recomendada)**
```bash
python install_requirements.py
```

**Opción B: Instalación con conda (recomendada para Python 3.13)**
```bash
python install_conda.py
```

**Opción C: Instalación manual**
```bash
# Para Python 3.13+ (versión completa)
pip install -r requirements-py313.txt

# Para Python 3.13+ (versión mínima si hay problemas)
pip install -r requirements-minimal.txt

# Para Python 3.8-3.12
pip install -r requirements.txt
```

**Nota:** Si tienes Python 3.13 y encuentras problemas de compatibilidad, usa la opción B (conda) o la versión mínima de requirements.

### 4. Configurar variables de entorno
Edita el archivo `.env` y configura tu API key de OpenAI:

```env
# OpenAI Configuration
OPENAI_API_KEY=tu_api_key_de_openai_aqui

# Django Configuration
SECRET_KEY=tu_secret_key_django_aqui
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### 5. Ejecutar migraciones
```bash
python manage.py makemigrations
python manage.py migrate
```

### 6. Crear superusuario
```bash
python manage.py createsuperuser
```

### 7. Ejecutar el servidor
```bash
python manage.py runserver
```

La aplicación estará disponible en `http://localhost:8000`

## Uso

### 1. Subir un Dataset
- Ve a la página principal
- Haz clic en "Subir Nuevo Dataset"
- Selecciona un archivo CSV o Excel
- Proporciona un nombre y descripción opcional

### 2. Chatear con el Agente
- Desde la página de detalle del dataset, haz clic en "Chatear con el Agente"
- Escribe preguntas sobre tu dataset en lenguaje natural
- El agente generará código Python y ejecutará análisis automáticamente

### 3. Ver Análisis
- Accede al historial de análisis desde la página del dataset
- Revisa el código generado y los resultados

## Ejemplos de Preguntas

- "¿Cuáles son las columnas de este dataset?"
- "Muestra un resumen estadístico de las variables numéricas"
- "Crea un gráfico de dispersión entre X e Y"
- "¿Hay valores faltantes en el dataset?"
- "Calcula la correlación entre las variables"
- "Muestra la distribución de la variable Z"

## Tecnologías Utilizadas

- **Backend**: Django 4.2.7
- **Base de Datos**: SQLite
- **IA**: OpenAI GPT-4
- **Análisis de Datos**: Pandas, NumPy, Matplotlib, Seaborn, Plotly
- **Frontend**: Bootstrap 5, jQuery
- **Archivos**: OpenPyXL para Excel

## Estructura del Proyecto

```
data_analyst_agent/
├── data_analyst_agent/          # Configuración principal
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── data_analyst/                # Aplicación principal
│   ├── models.py               # Modelos de datos
│   ├── views.py                # Vistas
│   ├── services.py             # Servicios de OpenAI
│   ├── forms.py                # Formularios
│   └── urls.py                 # URLs de la app
├── templates/                   # Templates HTML
│   ├── base.html
│   └── data_analyst/
├── static/                      # Archivos estáticos
├── media/                       # Archivos subidos
├── requirements.txt
├── .env
└── manage.py
```

## Configuración de OpenAI

Para usar esta aplicación, necesitas una API key de OpenAI:

1. Ve a [OpenAI Platform](https://platform.openai.com/)
2. Crea una cuenta o inicia sesión
3. Ve a la sección "API Keys"
4. Crea una nueva API key
5. Copia la key y pégala en el archivo `.env`

## Limitaciones

- Tamaño máximo de archivo: 10MB
- Formatos soportados: CSV, XLSX, XLS
- Requiere conexión a internet para usar OpenAI
- Los análisis se ejecutan en el servidor (no en el navegador)

## Contribuir

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## Licencia

Este proyecto está bajo la Licencia MIT. Ver el archivo `LICENSE` para más detalles.

## Soporte

Si tienes problemas o preguntas, por favor abre un issue en el repositorio.