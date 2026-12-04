from django.contrib import messages
from django.contrib.admin.views.decorators import staff_member_required
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from .forms import AcompanharForm, CheckoutForm
from .models import Categoria, Fornada, ItemPedido, Pedido, Produto
from .sacola import Sacola


def _fornadas_de_hoje():
    agora = timezone.localtime().time()
    fornadas = Fornada.objects.select_related('produto').filter(produto__disponivel=True)
    lista = [{'f': f, 'status': f.status(agora)} for f in fornadas]
    # mostra a partir da última que já saiu, para o cliente ver o que está quentinho
    proximas = [x for x in lista if x['status'] != 'passou']
    return (proximas or lista)[:6]


def home(request):
    contexto = {
        'destaques': Produto.objects.filter(destaque=True, disponivel=True)[:4],
        'fornadas': _fornadas_de_hoje(),
        'categorias': Categoria.objects.all(),
    }
    return render(request, 'loja/home.html', contexto)


def cardapio(request):
    categorias = Categoria.objects.all()
    produtos = Produto.objects.select_related('categoria').filter(disponivel=True)
    ativa = request.GET.get('categoria')
    if ativa:
        produtos = produtos.filter(categoria__slug=ativa)
    return render(request, 'loja/cardapio.html', {
        'categorias': categorias, 'produtos': produtos, 'ativa': ativa,
    })


def produto(request, slug):
    item = get_object_or_404(Produto, slug=slug)
    # "Combina com": primeiro da mesma categoria, depois completa com os mais pedidos
    relacionados = list(Produto.objects.filter(categoria=item.categoria, disponivel=True)
                        .exclude(pk=item.pk)[:3])
    if len(relacionados) < 3:
        extras = (Produto.objects.filter(disponivel=True).exclude(pk=item.pk)
                  .exclude(pk__in=[r.pk for r in relacionados]).order_by('-destaque', 'ordem'))
        relacionados += list(extras[:3 - len(relacionados)])
    return render(request, 'loja/produto.html', {
        'produto': item, 'relacionados': relacionados,
        'fornadas': item.fornadas.all(),
    })


@require_POST
def sacola_adicionar(request, produto_id):
    item = get_object_or_404(Produto, pk=produto_id, disponivel=True)
    try:
        qtd = int(request.POST.get('quantidade', 1))
    except ValueError:
        qtd = 1
    substituir = request.POST.get('substituir') == '1'
    Sacola(request).adicionar(item, qtd, substituir=substituir)
    if not substituir:
        messages.success(request, f'{item.nome} foi para a sacola.')
    return redirect(request.POST.get('proximo') or 'loja:sacola')


@require_POST
def sacola_remover(request, produto_id):
    item = get_object_or_404(Produto, pk=produto_id)
    Sacola(request).remover(item)
    return redirect('loja:sacola')


def sacola(request):
    s = Sacola(request)
    return render(request, 'loja/sacola.html', {'itens': list(s.itens()), 'subtotal': s.subtotal})


def finalizar(request):
    s = Sacola(request)
    itens = list(s.itens())
    if not itens:
        messages.info(request, 'Sua sacola está vazia. Escolha alguma coisa gostosa primeiro.')
        return redirect('loja:cardapio')

    form = CheckoutForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        with transaction.atomic():
            pedido = form.save(commit=False)
            if pedido.tipo == Pedido.ENTREGA:
                pedido.taxa_entrega = Pedido.TAXA_ENTREGA
            else:
                pedido.endereco = ''
            pedido.save()
            ItemPedido.objects.bulk_create([
                ItemPedido(pedido=pedido, produto=i['produto'], nome=i['produto'].nome,
                           preco_unitario=i['produto'].preco, quantidade=i['quantidade'])
                for i in itens
            ])
        s.limpar()
        request.session['ultimo_pedido'] = pedido.codigo
        return redirect(pedido)

    return render(request, 'loja/finalizar.html', {
        'form': form, 'itens': itens, 'subtotal': s.subtotal,
        'taxa': Pedido.TAXA_ENTREGA, 'total_entrega': s.subtotal + Pedido.TAXA_ENTREGA,
    })


def pedido(request, codigo):
    obj = get_object_or_404(Pedido.objects.prefetch_related('itens'), codigo=codigo.upper())
    recem_criado = request.session.pop('ultimo_pedido', None) == obj.codigo
    return render(request, 'loja/pedido.html', {'pedido': obj, 'recem_criado': recem_criado})


def acompanhar(request):
    form = AcompanharForm(request.GET or None)
    if form.is_valid():
        codigo = form.cleaned_data['codigo'].strip().lstrip('#').upper()
        if Pedido.objects.filter(codigo=codigo).exists():
            return redirect('loja:pedido', codigo=codigo)
        form.add_error('codigo', 'Não encontramos esse código. Confere e tenta de novo?')
    return render(request, 'loja/acompanhar.html', {'form': form})


def sobre(request):
    return render(request, 'loja/sobre.html')


# ---------- Painel da equipe (balcão / cozinha) ----------

@staff_member_required
def painel(request):
    hoje = timezone.localdate()
    pedidos = (Pedido.objects.prefetch_related('itens')
               .exclude(status__in=[Pedido.CONCLUIDO, Pedido.CANCELADO])
               .order_by('horario'))
    colunas = [
        ('Recebidos', [p for p in pedidos if p.status == Pedido.RECEBIDO]),
        ('Em preparo', [p for p in pedidos if p.status == Pedido.PREPARO]),
        ('Prontos', [p for p in pedidos if p.status in (Pedido.PRONTO, Pedido.CAMINHO)]),
    ]
    concluidos_hoje = Pedido.objects.filter(status=Pedido.CONCLUIDO, horario__date=hoje).count()
    return render(request, 'loja/painel.html', {
        'colunas': colunas, 'concluidos_hoje': concluidos_hoje, 'em_aberto': len(pedidos),
    })


@staff_member_required
@require_POST
def painel_avancar(request, codigo):
    obj = get_object_or_404(Pedido, codigo=codigo)
    prox = obj.proximo_status()
    if prox:
        obj.status = prox
        obj.save(update_fields=['status'])
    return redirect('loja:painel')
