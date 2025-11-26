from groq import Groq
import os
import textwrap
from django.conf import settings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
import numpy as np
from .models import Pergunta, DataTreinamento

class GroqEmbedding:
    def __init__(self, client):
        self.client = client

    def embed_documents(self, texts):
        vectors = []
        for t in texts:
            emb = self.client.embeddings.create(
                model="",
                input=t
            ).data[0].embedding
            vectors.append(emb)
        return vectors

    def embed_query(self, text):
        return self.client.embeddings.create(
            model="nomic-embed-text",
            input=text
        ).data[0].embedding


client = Groq(api_key=settings.CHAVE_GROQ)

# Fuçao do RAG para Trabalho da LLM
class RagContext:
    def __init__(self, db_path='banco_faiss', chunk_size=500, chunk_overlap=100):
        self.db_path = db_path

        self.embedder = GroqEmbedding(client)

        self.splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
#Funcao de Treinamento e Criacao do FAISS
    def train(self, docs, motoristas_id):
        chunks = self.splitter.split_documents(docs)

        db_path = f"{self.db_path}_{motoristas_id}"

        # cria a pasta caso não exista
        os.makedirs(db_path, exist_ok=True)

        # se existir um banco FAISS prévio, carregamos
        if os.path.exists(f"{db_path}/index.faiss"):
            vectordb = FAISS.load_local(
                folder_path=db_path,
                embeddings=self.embedder,
                allow_dangerous_deserialization=True
            )
            vectordb.add_documents(chunks)

        else:
            vectordb = FAISS.from_documents(
                chunks,
                embedding=self.embedder
            )

        vectordb.save_local(db_path)
        print("FAISS atualizado em:", db_path)
 #Funcao para Recuperacao de informação   
    def retrieval(self, pergunta_id, motorista_id,k=5):
        pergunta = Pergunta.objects.get(id=pergunta_id)
        vectordb = FAISS.load_local(self.db_path + f'_{motorista_id}', self.embeddings,)
        
        date = self._extract_date_from_question(pergunta.pergunta)
        if date:
            docs = vectordb.similarity_search(pergunta.pergunta, max(k*5, 20), filter={'date': date})
        else:
            docs = vectordb.similarity_search(pergunta.pergunta, k)


        contexto = "\n\n".join([
            f"Material: {doc.page_content}"
            for doc in docs
        ])

        for doc in docs:
            data = DataTreinamento(
                recording_id=doc.metadata['id_recording'],
                text=doc.page_content
            )
            data.save()
            pergunta.data_treinamento.add(data)
                


        header = "Transcrições recuperadas do paciente"
        if date:
            header += f" — Sessão do dia {date}"

        system_prompt = textwrap.dedent(f"""
            Você é um assistente de um psicólogo com acesso a transcrições de consultas.
            Responda APENAS com base no CONTEXTO a seguir. Caso a pergunta especifique uma data,
            considere somente os trechos referentes àquela sessão. Se a informação não estiver no contexto,
            diga explicitamente que não encontrou e não invente dados.

            Regras:
            - Seja direto e profissional.
            - Se houver múltiplos trechos, sintetize sem repetir verbatim.
            - Se a pergunta pedir "o que foi dito", traga pontos objetivos (tópicos).
            - Se a pergunta pedir "resumo" ou "síntese", apresente bullets concisos.
            - Não exponha dados sensíveis como nomes/endereços que não estejam no contexto abaixo.
            - Caso o contexto esteja vazio, diga que não há material correspondente.

            {header}:
            ---
            {contexto or "∅ (sem resultados)"}
            ---
        """).strip()

        
        messages = [
            {'role': 'system', 'content': system_prompt},
            {'role': 'user', 'content': f'{pergunta.pergunta}'}
        ]

        for chunk in self.chat.stream(messages):
            token = chunk.content
            if token:
                yield token

