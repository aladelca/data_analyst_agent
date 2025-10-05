from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
import pandas as pd
import json
import logging
from .models import Dataset, Conversation, Message, DataAnalysis
from .services import OpenAIService
from .forms import DatasetUploadForm

# Configurar logger
logger = logging.getLogger(__name__)


def home(request):
    """Vista principal que muestra los datasets disponibles"""
    datasets = Dataset.objects.all().order_by('-uploaded_at')
    recent_conversations = Conversation.objects.all().order_by('-created_at')[:5]
    
    context = {
        'datasets': datasets,
        'recent_conversations': recent_conversations,
    }
    return render(request, 'data_analyst/home.html', context)


def upload_dataset(request):
    """Vista para cargar nuevos datasets"""
    if request.method == 'POST':
        form = DatasetUploadForm(request.POST, request.FILES)
        if form.is_valid():
            dataset = form.save(commit=False)
            dataset.uploaded_by = "Usuario"

            # Determinar el tipo de archivo
            file_extension = dataset.file.name.split('.')[-1].lower()
            if file_extension in ['csv']:
                dataset.file_type = 'csv'
            elif file_extension in ['xlsx', 'xls']:
                dataset.file_type = 'excel'
            else:
                messages.error(request, 'Tipo de archivo no soportado. Use CSV o XLSX.')
                return render(request, 'data_analyst/upload.html', {'form': form})

            # Guardar primero para obtener el archivo en el sistema
            dataset.save()

            # Calcular estadísticas básicas del dataset
            try:
                if dataset.file_type == 'csv':
                    df = pd.read_csv(dataset.file.path)
                else:
                    df = pd.read_excel(dataset.file.path)

                dataset.row_count = len(df)
                dataset.column_count = len(df.columns)
                dataset.save()

            except Exception as e:
                messages.error(request, f'Error al procesar el archivo: {str(e)}')
                dataset.delete()  # Eliminar el dataset si falla el procesamiento
                return render(request, 'data_analyst/upload.html', {'form': form})

            messages.success(request, f'Dataset "{dataset.name}" cargado exitosamente.')
            return redirect('data_analyst:dataset_detail', dataset_id=dataset.id)
    else:
        form = DatasetUploadForm()

    return render(request, 'data_analyst/upload.html', {'form': form})


def dataset_detail(request, dataset_id):
    """Vista de detalle de un dataset"""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    conversations = Conversation.objects.filter(dataset=dataset).order_by('-created_at')
    
    context = {
        'dataset': dataset,
        'conversations': conversations,
    }
    return render(request, 'data_analyst/dataset_detail.html', context)


def start_conversation(request, dataset_id):
    """Inicia una nueva conversación con el agente"""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    
    conversation = Conversation.objects.create(
        dataset=dataset,
        user="Usuario",
        title=f"Conversación sobre {dataset.name}"
    )
    
    return redirect('data_analyst:chat', conversation_id=conversation.id)


def chat(request, conversation_id):
    """Vista de chat con el agente"""
    conversation = get_object_or_404(Conversation, id=conversation_id)
    messages = Message.objects.filter(conversation=conversation).order_by('created_at')
    
    context = {
        'conversation': conversation,
        'messages': messages,
    }
    return render(request, 'data_analyst/chat.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def send_message(request, conversation_id):
    """API endpoint para enviar mensajes al agente"""
    try:
        logger.info(f"Recibiendo mensaje para conversación {conversation_id}")
        conversation = get_object_or_404(Conversation, id=conversation_id)
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()

        logger.info(f"Mensaje del usuario: {user_message}")

        if not user_message:
            logger.warning("Mensaje vacío recibido")
            return JsonResponse({'error': 'Mensaje vacío'}, status=400)

        # Guardar mensaje del usuario
        user_msg = Message.objects.create(
            conversation=conversation,
            message_type='user',
            content=user_message
        )
        logger.info(f"Mensaje del usuario guardado con ID: {user_msg.id}")

        # Obtener historial de conversación
        conversation_history = []
        previous_messages = Message.objects.filter(conversation=conversation).order_by('created_at')
        for msg in previous_messages:
            conversation_history.append({
                'role': 'user' if msg.message_type == 'user' else 'assistant',
                'content': msg.content
            })
        logger.info(f"Historial de conversación: {len(conversation_history)} mensajes")

        # Procesar con OpenAI
        logger.info("Creando instancia de OpenAIService")
        openai_service = OpenAIService()
        logger.info("Llamando a analyze_data_with_code_interpreter")
        result = openai_service.analyze_data_with_code_interpreter(
            conversation.dataset,
            user_message,
            conversation_history
        )
        logger.info(f"Resultado recibido. Success: {result['success']}")

        # Guardar respuesta del asistente
        images = result.get('execution_result', {}).get('images', []) if result.get('execution_result') else []
        assistant_msg = Message.objects.create(
            conversation=conversation,
            message_type='assistant',
            content=result['response'],
            code_generated=result['code_generated'],
            execution_result=json.dumps(result['execution_result']) if result['execution_result'] else None,
            images=images if images else None
        )
        logger.info(f"Respuesta del asistente guardada con ID: {assistant_msg.id}")
        if images:
            logger.info(f"Guardadas {len(images)} imágenes")

        # Si se generó código y se ejecutó exitosamente, guardar como análisis
        if result['code_generated'] and result['execution_result'] and result['execution_result'].get('success'):
            logger.info("Guardando análisis de datos")
            DataAnalysis.objects.create(
                dataset=conversation.dataset,
                analysis_type='Análisis Conversacional',
                description=user_message,
                code_used=result['code_generated'],
                result_data=result['execution_result'],
                created_by="Usuario"
            )

        logger.info("Enviando respuesta exitosa al cliente")
        return JsonResponse({
            'success': True,
            'user_message': {
                'id': user_msg.id,
                'content': user_msg.content,
                'created_at': user_msg.created_at.isoformat()
            },
            'assistant_message': {
                'id': assistant_msg.id,
                'content': assistant_msg.content,
                'code_generated': assistant_msg.code_generated,
                'execution_result': assistant_msg.execution_result,
                'images': assistant_msg.images,
                'created_at': assistant_msg.created_at.isoformat()
            }
        })

    except Exception as e:
        logger.error(f"Error en send_message: {str(e)}", exc_info=True)
        return JsonResponse({'error': str(e)}, status=500)


def analysis_history(request, dataset_id):
    """Vista del historial de análisis de un dataset"""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    analyses = DataAnalysis.objects.filter(dataset=dataset).order_by('-created_at')
    
    context = {
        'dataset': dataset,
        'analyses': analyses,
    }
    return render(request, 'data_analyst/analysis_history.html', context)


def delete_dataset(request, dataset_id):
    """Elimina un dataset"""
    dataset = get_object_or_404(Dataset, id=dataset_id)
    
    if request.method == 'POST':
        dataset.delete()
        messages.success(request, f'Dataset "{dataset.name}" eliminado exitosamente.')
        return redirect('data_analyst:home')
    
    context = {'dataset': dataset}
    return render(request, 'data_analyst/delete_dataset.html', context)