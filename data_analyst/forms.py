from django import forms
from .models import Dataset


class DatasetUploadForm(forms.ModelForm):
    """Formulario para cargar datasets"""
    
    class Meta:
        model = Dataset
        fields = ['name', 'file', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nombre del dataset'
            }),
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.csv,.xlsx,.xls'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Descripción opcional del dataset'
            })
        }
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Verificar el tipo de archivo
            allowed_extensions = ['.csv', '.xlsx', '.xls']
            file_extension = file.name.split('.')[-1].lower()
            
            if f'.{file_extension}' not in allowed_extensions:
                raise forms.ValidationError(
                    'Tipo de archivo no soportado. Use archivos CSV o Excel (.xlsx, .xls)'
                )
            
            # Verificar el tamaño del archivo (máximo 10MB)
            if file.size > 10 * 1024 * 1024:
                raise forms.ValidationError(
                    'El archivo es demasiado grande. El tamaño máximo permitido es 10MB.'
                )
        
        return file