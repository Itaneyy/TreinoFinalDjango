from . import models
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, permission_required


def principal(request):
    equipamentos = models.Equipamento.objects.filter(disponivel=True).order_by('-id')[:3]
    return render(request, 'equipamento/index.html', {'lista': equipamentos})


def lista(request):
    categorias = models.Categoria.objects.all()
    equipamentos = models.Equipamento.objects.filter(disponivel=True)

    categoria_id = request.GET.get('categoria', '')
    if categoria_id.isdigit():
        equipamentos = equipamentos.filter(categoria_id=int(categoria_id))
    else:
        categoria_id = ''

    contexto = {
        'lista': equipamentos,
        'categorias': categorias,
        'categoria_selecionada': categoria_id,
    }
    return render(request, 'equipamento/lista.html', contexto)


def detalhe(request, id):
    equipamento = models.Equipamento.objects.get(pk=id)
    return render(request, 'equipamento/detalhe.html', {'equipamento': equipamento})


@login_required
@permission_required('equipamento.add_solicitacao', raise_exception=True)
def solicitar(request, id):
    equipamento = models.Equipamento.objects.get(pk=id)

    # Só aceita equipamentos disponíveis (inclusive via URL direta)
    if not equipamento.disponivel:
        return redirect('equipamentos:detalhe', id=id)

    if request.method == 'POST':
        models.Solicitacao.objects.create(
            equipamento=equipamento,
            usuario=request.user,
        )
        return redirect('equipamentos:principal')

    return render(request, 'equipamento/solicitar.html', {'equipamento': equipamento})


@login_required
@permission_required('equipamento.view_solicitacao', raise_exception=True)
def minhas_solicitacoes(request):
    solicitacoes = models.Solicitacao.objects.filter(usuario=request.user)
    return render(request, 'equipamento/minhas_solicitacoes.html', {'lista': solicitacoes})