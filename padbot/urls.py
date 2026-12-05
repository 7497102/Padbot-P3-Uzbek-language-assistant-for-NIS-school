from django.urls import path, include
from .views import *

urlpatterns = [
    path('generate/', GenerateTextView.as_view(), name='generate'),
    path('process-generated/', ProcessGeneratedResponseView.as_view(), name='process-generated'),
    path('transcribe/', TranscribeAudioView.as_view(), name='transcribe'),
]