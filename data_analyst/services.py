import os
import pandas as pd
import json
import io
import base64
import logging
from typing import Dict, Any, Optional
from django.conf import settings
import openai
from .models import Dataset, Message, DataAnalysis

# Configurar matplotlib para usar backend no-interactivo
import matplotlib
matplotlib.use('Agg')  # Debe estar ANTES de importar pyplot
import matplotlib.pyplot as plt

# Configurar logger
logger = logging.getLogger(__name__)


class OpenAIService:
    """Servicio para interactuar con OpenAI Code Interpreter"""
    
    def __init__(self):
        logger.info("Inicializando OpenAIService")
        api_key = settings.OPENAI_API_KEY
        if not api_key:
            logger.error("OPENAI_API_KEY no está configurada")
        else:
            logger.info(f"API Key cargada: {api_key[:10]}...")
        self.client = openai.OpenAI(api_key=api_key)
    
    def analyze_data_with_code_interpreter(self, dataset: Dataset, user_question: str, conversation_history: list = None) -> Dict[str, Any]:
        """
        Analiza datos usando el Code Interpreter de OpenAI
        """
        try:
            logger.info(f"Iniciando análisis para dataset: {dataset.name}")
            logger.info(f"Pregunta del usuario: {user_question}")

            # Leer el dataset
            logger.info("Cargando dataset...")
            df = self._load_dataset(dataset)
            logger.info(f"Dataset cargado: {len(df)} filas, {len(df.columns)} columnas")

            # Preparar el contexto del dataset
            dataset_info = self._get_dataset_info(df)
            logger.debug(f"Info del dataset preparada")

            # Preparar el historial de conversación
            conversation_context = self._prepare_conversation_context(conversation_history)

            # Crear el prompt para el Code Interpreter
            system_prompt = f"""
            Eres un analista de datos experto. Tienes acceso a un dataset con la siguiente información:

            {dataset_info}

            {conversation_context}

            Responde a la pregunta del usuario: "{user_question}"

            Para responder:
            1. Analiza la pregunta y determina qué análisis necesitas hacer
            2. Escribe código Python usando pandas, matplotlib, seaborn, plotly, etc.
            3. Ejecuta el código y obtén los resultados
            4. Proporciona una explicación clara de los hallazgos
            5. Incluye visualizaciones cuando sea apropiado

            Responde en español y sé específico en tus análisis.
            """

            # Preparar los mensajes para la API
            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_question}
            ]

            logger.info("Llamando a la API de OpenAI...")
            # Llamar a la API de OpenAI
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=messages,
                temperature=0.1,
                max_tokens=2000
            )
            logger.info("Respuesta recibida de OpenAI")

            # Procesar la respuesta
            assistant_response = response.choices[0].message.content
            logger.info(f"Respuesta del asistente (primeros 100 chars): {assistant_response[:100]}...")

            # Extraer código si existe
            code_generated = self._extract_code_from_response(assistant_response)
            if code_generated:
                logger.info(f"Código extraído: {len(code_generated)} caracteres")
            else:
                logger.info("No se encontró código en la respuesta")

            # Ejecutar el código si existe
            execution_result = None
            if code_generated:
                logger.info("Ejecutando código generado...")
                execution_result = self._execute_code(code_generated, df)
                logger.info(f"Resultado de ejecución: {execution_result.get('success')}")

            return {
                'response': assistant_response,
                'code_generated': code_generated,
                'execution_result': execution_result,
                'success': True
            }

        except Exception as e:
            logger.error(f"Error en analyze_data_with_code_interpreter: {str(e)}", exc_info=True)
            return {
                'response': f"Error al procesar la consulta: {str(e)}",
                'code_generated': None,
                'execution_result': None,
                'success': False
            }
    
    def _load_dataset(self, dataset: Dataset) -> pd.DataFrame:
        """Carga un dataset desde el archivo"""
        file_path = dataset.file.path
        
        if dataset.is_csv():
            df = pd.read_csv(file_path)
        elif dataset.is_excel():
            df = pd.read_excel(file_path)
        else:
            raise ValueError(f"Tipo de archivo no soportado: {dataset.file_type}")
        
        return df
    
    def _get_dataset_info(self, df: pd.DataFrame) -> str:
        """Obtiene información básica del dataset"""
        info = f"""
        - Número de filas: {len(df)}
        - Número de columnas: {len(df.columns)}
        - Columnas: {', '.join(df.columns.tolist())}
        - Tipos de datos:
        """
        
        for col, dtype in df.dtypes.items():
            info += f"  - {col}: {dtype}\n"
        
        info += f"\n- Primeras 5 filas:\n{df.head().to_string()}"
        info += f"\n- Información estadística:\n{df.describe().to_string()}"
        
        return info
    
    def _prepare_conversation_context(self, conversation_history: list) -> str:
        """Prepara el contexto de la conversación anterior"""
        if not conversation_history:
            return ""
        
        context = "\n\nConversación anterior:\n"
        for msg in conversation_history[-5:]:  # Últimos 5 mensajes
            context += f"- {msg['role']}: {msg['content']}\n"
        
        return context
    
    def _extract_code_from_response(self, response: str) -> Optional[str]:
        """Extrae código Python de la respuesta del asistente"""
        import re
        
        # Buscar bloques de código entre ```python y ```
        code_pattern = r'```python\s*(.*?)\s*```'
        matches = re.findall(code_pattern, response, re.DOTALL)
        
        if matches:
            return matches[0].strip()
        
        # Buscar bloques de código entre ``` y ```
        code_pattern = r'```\s*(.*?)\s*```'
        matches = re.findall(code_pattern, response, re.DOTALL)
        
        if matches:
            return matches[0].strip()
        
        return None
    
    def _execute_code(self, code: str, df: pd.DataFrame) -> Dict[str, Any]:
        """Ejecuta el código Python generado"""
        try:
            import sys
            import warnings

            # Suprimir warnings de matplotlib y seaborn
            warnings.filterwarnings('ignore')

            # Reemplazar plt.show() con código para guardar la imagen
            code_modified = code.replace('plt.show()', '')

            logger.info("Código a ejecutar (modificado):")
            logger.info(code_modified)

            # Crear un contexto de ejecución seguro
            safe_globals = {
                'pd': pd,
                'df': df,
                'plt': plt,
                'sns': __import__('seaborn'),
                'plotly': __import__('plotly'),
                'np': __import__('numpy'),
                'len': len,
                'str': str,
                'int': int,
                'float': float,
                'list': list,
                'dict': dict,
                'tuple': tuple,
                'set': set,
                'print': print,
            }

            # Capturar la salida si hay prints
            output = io.StringIO()
            old_stdout = sys.stdout
            sys.stdout = output

            try:
                # Ejecutar el código modificado
                exec(code_modified, safe_globals)
                result = output.getvalue()
                logger.info(f"Salida de la ejecución: {result}")

                # Capturar gráficos generados
                images = []
                for fig_num in plt.get_fignums():
                    fig = plt.figure(fig_num)
                    buf = io.BytesIO()
                    fig.savefig(buf, format='png', bbox_inches='tight', dpi=100)
                    buf.seek(0)
                    img_base64 = base64.b64encode(buf.read()).decode('utf-8')
                    images.append(img_base64)
                    buf.close()
                    logger.info(f"Imagen capturada de figura {fig_num}")

            finally:
                sys.stdout = old_stdout
                # Cerrar cualquier figura abierta
                plt.close('all')

            return {
                'success': True,
                'output': result if result else "Código ejecutado exitosamente",
                'images': images,
                'error': None
            }

        except Exception as e:
            logger.error(f"Error ejecutando código: {str(e)}", exc_info=True)
            return {
                'success': False,
                'output': None,
                'images': [],
                'error': str(e)
            }
    
    def generate_visualization_code(self, dataset: Dataset, visualization_type: str, columns: list) -> str:
        """Genera código para visualizaciones específicas"""
        df_name = "df"
        
        if visualization_type == "histogram":
            return f"""
import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(10, 6))
for col in {columns}:
    plt.hist({df_name}[col], alpha=0.7, label=col)
plt.legend()
plt.title('Histogramas de {", ".join(columns)}')
plt.xlabel('Valores')
plt.ylabel('Frecuencia')
plt.show()
"""
        elif visualization_type == "scatter":
            if len(columns) >= 2:
                return f"""
import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(10, 6))
plt.scatter({df_name}['{columns[0]}'], {df_name}['{columns[1]}'])
plt.xlabel('{columns[0]}')
plt.ylabel('{columns[1]}')
plt.title('Gráfico de Dispersión: {columns[0]} vs {columns[1]}')
plt.show()
"""
        elif visualization_type == "correlation":
            return f"""
import matplotlib.pyplot as plt
import seaborn as sns

plt.figure(figsize=(12, 8))
correlation_matrix = {df_name}[{columns}].corr()
sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', center=0)
plt.title('Matriz de Correlación')
plt.show()
"""
        
        return "# Código de visualización no disponible para este tipo"