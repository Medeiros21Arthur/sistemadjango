from django.db import models 
from usuarios.models import motoristas 
 
class Gravacoes(models.Model):
    video = models.FileField(upload_to='gravacoes')
    data = models.DateTimeField()
    transcrever = models.BooleanField(default=False)
    motoristas = models.ForeignKey(motoristas, on_delete=models.DO_NOTHING)
    humor = models.IntegerField(default=0)
    transcricao = models.TextField()
    #resumo = models.JSONField(default=list, blank=True)
    #segmentos = models.JSONField(default=list, blank=True)
    #embedding = models.JSONField(null=True, blank=True)

class DataTreinamento(models.Model):
    recording = models.ForeignKey(Gravacoes, on_delete=models.DO_NOTHING)
    text = models.TextField()
    
class Pergunta(models.Model):
    data_treinamento = models.ManyToManyField(DataTreinamento)
    pergunta = models.TextField()

    def __str__(self):
        return self.pergunta[:50]
    