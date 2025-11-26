
from django.shortcuts import render,redirect
from django.http import HttpResponse 
from django.contrib.auth.models import User
#BIBLIOTECA DE AUTOMENSAGENS
from django.contrib.messages import constants
from django.contrib import messages
#BIBLIOTECA DE AUTETICACAO 
from django.contrib.auth import authenticate, login as auth
from django.contrib.auth import logout

#IMPORTACAO DA MODEL
from .models import motoristas

# CADASTRO
def cadastro(request):
    if request.method == 'GET':
        return render(request, 'cadastro.html')

    elif request.method == 'POST':
        username = request.POST.get('username')
        senha = request.POST.get('senha')
        confirmar_senha = request.POST.get('confirmar_senha')

        if senha != confirmar_senha:
            messages.add_message(request, constants.ERROR, 'Senha e Confirmar Senha não conferem')
            return redirect('cadastro')

        User.objects.create_user(
            username=username,
            password=senha,
        )

        messages.add_message(request, constants.SUCCESS, 'Cadastro realizado com sucesso!')
        return redirect('login')


# LOGIN
def login(request):

    if request.method == 'GET':
        return render(request, 'login.html')

    elif request.method == 'POST':
        username = request.POST.get('username') or ""
        senha = request.POST.get('senha') or ""

        if username.strip() == "":
            messages.add_message(request, constants.ERROR, '')
            request.session.set_expiry(1)
            return redirect('login')
        # 1️⃣ Verifica se o usuário existe
        if not User.objects.filter(username=username).exists():
            messages.add_message(request, constants.ERROR, 'Usuario nao existe')
            return redirect('login')

        
        # 3️⃣ Verifica se a senha está correta
        user = authenticate(request, username=username, password=senha)

        if user is None:
            messages.add_message(request, constants.ERROR, 'Senha incorreta.')
            return redirect('login')

        # 4️⃣ Login OK
        auth(request, user) 
        messages.add_message(request, constants.SUCCESS, 'Você saiu da conta.')
        
        return redirect('motor')
# MOTOR (PÁGINA PRIVADA)
def motor(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.method == "GET":
        listamotorista = motoristas.objects.all()
        return render(request, 'motor.html', {'motoristas': listamotorista})

    elif request.method == "POST":
        foto = request.FILES.get('foto')
        nome = request.POST.get('nome')
        idade = request.POST.get('idade')

        motorista = motoristas(
            foto=foto,
            nome=nome,
            idade=idade,
        )
        motorista.save()

        return redirect('motor')


# LOGOUT
def sair(request):
    # mantém a sessão ativa mais 10 segundos
   
    return redirect('login')