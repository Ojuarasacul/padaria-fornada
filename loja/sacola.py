"""Sacola de compras guardada na sessão do navegador.

Não precisa de cadastro: o cliente monta o pedido e só informa nome e
telefone no final. Menos atrito = mais pedidos online = menos fila.
"""
from decimal import Decimal

from .models import Produto

CHAVE = 'sacola'


class Sacola:
    def __init__(self, request):
        self.session = request.session
        self.dados = self.session.setdefault(CHAVE, {})

    def adicionar(self, produto, quantidade=1, substituir=False):
        pid = str(produto.id)
        atual = 0 if substituir else self.dados.get(pid, 0)
        nova = max(0, min(atual + quantidade, 50))
        if nova:
            self.dados[pid] = nova
        else:
            self.dados.pop(pid, None)
        self._salvar()

    def remover(self, produto):
        self.dados.pop(str(produto.id), None)
        self._salvar()

    def limpar(self):
        self.session[CHAVE] = {}
        self.dados = self.session[CHAVE]
        self._salvar()

    def _salvar(self):
        self.session.modified = True

    def itens(self):
        produtos = Produto.objects.filter(id__in=self.dados.keys())
        for produto in produtos:
            qtd = self.dados[str(produto.id)]
            yield {'produto': produto, 'quantidade': qtd, 'total': produto.preco * qtd}

    def __len__(self):
        return sum(self.dados.values())

    @property
    def subtotal(self):
        return sum((i['total'] for i in self.itens()), Decimal('0'))
