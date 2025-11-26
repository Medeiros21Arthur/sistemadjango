from django.contrib import admin
from .models import motoristas
from consultas.models import Pergunta

@admin.register(Pergunta)
class PerguntaAdmin(admin.ModelAdmin):
    readonly_fields = ('data_treinamento',)
admin.site.register(motoristas)



# admintotal 102195