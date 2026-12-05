from django.db import models
from django.utils import timezone
# Create your models here.


class AIRequest(models.Model):
    prompt = models.TextField(
        help_text="User's input prompt"
    )
    response = models.TextField(
        blank=True,
        null=True,
        help_text="Gemini API response text"
    )
    success = models.BooleanField(
        default=True,
        help_text="Whether the request was successful"
    )
    error_message = models.TextField(
        blank=True,
        null=True,
        help_text="Error message if request failed"
    )
    response_time_ms = models.IntegerField(
        null=True,
        blank=True,
        help_text="API response time in milliseconds"
    )
    created_at = models.DateTimeField(
        default=timezone.now,
        db_index=True
    )

    class Meta:
        db_table = 'ai_requests'
        ordering = ['-created_at']
        verbose_name = 'AI Request'
        verbose_name_plural = 'AI Requests'
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['success']),
        ]

    def __str__(self):
        status = "✓" if self.success else "✗"
        return f"{status} {self.prompt[:50]}... ({self.created_at.strftime('%Y-%m-%d %H:%M')})"