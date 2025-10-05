from django.db import models
import os


class Dataset(models.Model):
    """Modelo para almacenar información de datasets cargados"""
    name = models.CharField(max_length=255, verbose_name="Nombre del Dataset")
    file = models.FileField(upload_to='datasets/', verbose_name="Archivo")
    file_type = models.CharField(max_length=10, verbose_name="Tipo de Archivo")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Carga")
    uploaded_by = models.CharField(max_length=100, default="Usuario", verbose_name="Subido por")
    description = models.TextField(blank=True, null=True, verbose_name="Descripción")
    row_count = models.IntegerField(null=True, blank=True, verbose_name="Número de Filas")
    column_count = models.IntegerField(null=True, blank=True, verbose_name="Número de Columnas")
    
    class Meta:
        verbose_name = "Dataset"
        verbose_name_plural = "Datasets"
        ordering = ['-uploaded_at']
    
    def __str__(self):
        return self.name
    
    def get_file_extension(self):
        """Obtiene la extensión del archivo"""
        return os.path.splitext(self.file.name)[1].lower()
    
    def is_csv(self):
        return self.get_file_extension() == '.csv'
    
    def is_excel(self):
        return self.get_file_extension() in ['.xlsx', '.xls']


class Conversation(models.Model):
    """Modelo para almacenar conversaciones con el agente"""
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='conversations')
    user = models.CharField(max_length=100, default="Usuario")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    title = models.CharField(max_length=255, blank=True, verbose_name="Título")
    
    class Meta:
        verbose_name = "Conversación"
        verbose_name_plural = "Conversaciones"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Conversación sobre {self.dataset.name} - {self.created_at.strftime('%d/%m/%Y %H:%M')}"


class Message(models.Model):
    """Modelo para almacenar mensajes individuales en las conversaciones"""
    MESSAGE_TYPES = [
        ('user', 'Usuario'),
        ('assistant', 'Asistente'),
    ]

    conversation = models.ForeignKey(Conversation, on_delete=models.CASCADE, related_name='messages')
    message_type = models.CharField(max_length=10, choices=MESSAGE_TYPES, verbose_name="Tipo de Mensaje")
    content = models.TextField(verbose_name="Contenido")
    code_generated = models.TextField(blank=True, null=True, verbose_name="Código Generado")
    execution_result = models.TextField(blank=True, null=True, verbose_name="Resultado de Ejecución")
    images = models.JSONField(blank=True, null=True, verbose_name="Imágenes Generadas")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")

    class Meta:
        verbose_name = "Mensaje"
        verbose_name_plural = "Mensajes"
        ordering = ['created_at']

    def __str__(self):
        return f"{self.get_message_type_display()}: {self.content[:50]}..."


class DataAnalysis(models.Model):
    """Modelo para almacenar análisis realizados sobre los datasets"""
    dataset = models.ForeignKey(Dataset, on_delete=models.CASCADE, related_name='analyses')
    analysis_type = models.CharField(max_length=100, verbose_name="Tipo de Análisis")
    description = models.TextField(verbose_name="Descripción")
    code_used = models.TextField(verbose_name="Código Utilizado")
    result_data = models.JSONField(blank=True, null=True, verbose_name="Datos del Resultado")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Fecha de Creación")
    created_by = models.CharField(max_length=100, default="Usuario", verbose_name="Creado por")
    
    class Meta:
        verbose_name = "Análisis de Datos"
        verbose_name_plural = "Análisis de Datos"
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.analysis_type} - {self.dataset.name}"