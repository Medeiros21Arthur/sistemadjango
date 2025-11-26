from groq import Groq
from django.shortcuts import get_object_or_404
from .models import Gravacoes
from django.conf import settings
from langchain_core.documents import Document

def transcribe_recording(id_recording):
    recording = get_object_or_404(Gravacoes, id=id_recording)
    client = Groq(api_key=settings.CHAVE_GROQ)

    print("Arquivo encontrado:", recording.video.path)

    with open(recording.video.path, "rb") as f:
        transcription = client.audio.transcriptions.create(
            model="whisper-large-v3",
            file=f,
            response_format="text",
            language="pt"
        )

    print("\n=== TRANSCRIÇÃO ===")
    print(transcription)

    # salva no banco
    recording.transcricao = transcription
    recording.save(update_fields=["transcricao"])

    print("\nTranscrição salva!")
   