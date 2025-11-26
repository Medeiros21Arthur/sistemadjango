from django.db.models.signals import post_save
from .models import Gravacoes
from django.dispatch import receiver
from .tasks import transcribe_recording 

@receiver(post_save, sender= Gravacoes )
def signals_gravacoes_transcricao_resumos(sender, instance, created, **kwargs):
    if created:
        transcribe_recording(instance.id)

