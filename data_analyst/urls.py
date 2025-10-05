from django.urls import path
from . import views

app_name = 'data_analyst'

urlpatterns = [
    path('', views.home, name='home'),
    path('upload/', views.upload_dataset, name='upload_dataset'),
    path('dataset/<int:dataset_id>/', views.dataset_detail, name='dataset_detail'),
    path('dataset/<int:dataset_id>/start-conversation/', views.start_conversation, name='start_conversation'),
    path('conversation/<int:conversation_id>/', views.chat, name='chat'),
    path('conversation/<int:conversation_id>/send-message/', views.send_message, name='send_message'),
    path('dataset/<int:dataset_id>/analysis/', views.analysis_history, name='analysis_history'),
    path('dataset/<int:dataset_id>/delete/', views.delete_dataset, name='delete_dataset'),
]