from django.contrib import admin

# Register your models here.


from .models import AIRequest


@admin.register(AIRequest)
class AIRequestAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'prompt_preview',
        'success',
        'response_time_ms',
        'created_at'
    ]
    list_filter = ['success', 'created_at']
    search_fields = ['prompt', 'response', 'error_message']
    readonly_fields = [
        'prompt',
        'response',
        'success',
        'error_message',
        'response_time_ms',
        'created_at'
    ]
    ordering = ['-created_at']

    def prompt_preview(self, obj):
        return obj.prompt[:100] + '...' if len(obj.prompt) > 100 else obj.prompt

    prompt_preview.short_description = 'Prompt'

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return True
