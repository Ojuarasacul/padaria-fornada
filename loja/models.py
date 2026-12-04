import random
import string
from decimal import Decimal

from django.db import models
from django.templatetags.static import static
from django.urls import reverse
from django.utils import timezone


class Categoria(models.Model):
    nome = models.CharField(max_length=60)
    slug = models.SlugField(unique=True)
    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['ordem', 'nome']
        verbose_name = 'categoria'

    def __str__(self):
        return self.nome


class Produto(models.Model):
    categoria = models.ForeignKey(Categoria, on_delete=models.PROTECT, related_name='produtos')
    nome = models.CharField(max_length=80)
    slug = models.SlugField(unique=True)
    chamada = models.CharField('frase curta', max_length=120, blank=True,
                               help_text='Aparece embaixo do nome, estilo vitrine.')
    descricao = models.TextField('descrição', blank=True)
    preco = models.DecimalField('preço', max_digits=7, decimal_places=2)
    unidade = models.CharField(max_length=20, default='un',
                               help_text='Ex.: un, 100 g, fatia, 6 un')
    foto = models.ImageField(upload_to='produtos/', blank=True,
                             help_text='Envie uma foto nova pelo painel (opcional).')
    imagem_padrao = models.CharField(max_length=80, blank=True,
                                     help_text='Arquivo em static/loja/img usado quando não há foto enviada.')
    destaque = models.BooleanField(default=False)
    disponivel = models.BooleanField('disponível hoje', default=True)
    ordem = models.PositiveSmallIntegerField(default=0)

    class Meta:
        ordering = ['ordem', 'nome']

    def __str__(self):
        return self.nome

    def get_absolute_url(self):
        return reverse('loja:produto', args=[self.slug])

    @property
    def url_imagem(self):
        if self.foto:
            return self.foto.url
        if self.imagem_padrao:
            return static(f'loja/img/{self.imagem_padrao}')
        return static('loja/img/hero-cesta.jpg')


class Fornada(models.Model):
    """Horário em que um produto sai do forno. Ajuda o cliente a vir na hora
    certa (ou pedir antes) e diminui a fila nos horários de pico."""
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE, related_name='fornadas')
    horario = models.TimeField('horário')

    class Meta:
        ordering = ['horario']

    def __str__(self):
        return f'{self.horario:%H:%M} · {self.produto}'

    def status(self, agora=None):
        agora = agora or timezone.localtime().time()
        h = self.horario
        minutos = (h.hour * 60 + h.minute) - (agora.hour * 60 + agora.minute)
        if minutos <= -45:
            return 'passou'
        if minutos <= 0:
            return 'quentinho'
        if minutos <= 30:
            return 'no-forno'
        return 'em-breve'


def gerar_codigo():
    letras = ''.join(random.choices('ABCDEFGHJKLMNPQRSTUVWXYZ', k=2))
    numeros = ''.join(random.choices(string.digits, k=3))
    return f'{letras}{numeros}'


class Pedido(models.Model):
    RETIRADA, ENTREGA = 'retirada', 'entrega'
    TIPOS = [(RETIRADA, 'Retirar no balcão expresso'), (ENTREGA, 'Receber em casa')]

    PAGAMENTOS = [
        ('pix', 'Pix'),
        ('cartao', 'Cartão na entrega/retirada'),
        ('dinheiro', 'Dinheiro'),
    ]

    RECEBIDO, PREPARO, PRONTO, CAMINHO, CONCLUIDO, CANCELADO = (
        'recebido', 'preparo', 'pronto', 'caminho', 'concluido', 'cancelado')
    STATUS = [
        (RECEBIDO, 'Recebido'),
        (PREPARO, 'Em preparo'),
        (PRONTO, 'Pronto'),
        (CAMINHO, 'Saiu para entrega'),
        (CONCLUIDO, 'Concluído'),
        (CANCELADO, 'Cancelado'),
    ]

    TAXA_ENTREGA = Decimal('6.00')

    codigo = models.CharField(max_length=8, unique=True, editable=False)
    nome = models.CharField(max_length=80)
    telefone = models.CharField(max_length=20)
    tipo = models.CharField(max_length=10, choices=TIPOS, default=RETIRADA)
    endereco = models.CharField('endereço', max_length=160, blank=True)
    horario = models.DateTimeField('horário combinado')
    pagamento = models.CharField(max_length=10, choices=PAGAMENTOS, default='pix')
    observacoes = models.TextField('observações', blank=True)
    status = models.CharField(max_length=10, choices=STATUS, default=RECEBIDO)
    taxa_entrega = models.DecimalField(max_digits=6, decimal_places=2, default=0)
    criado_em = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['horario']

    def __str__(self):
        return f'#{self.codigo} · {self.nome}'

    def save(self, *args, **kwargs):
        if not self.codigo:
            codigo = gerar_codigo()
            while Pedido.objects.filter(codigo=codigo).exists():
                codigo = gerar_codigo()
            self.codigo = codigo
        super().save(*args, **kwargs)

    def get_absolute_url(self):
        return reverse('loja:pedido', args=[self.codigo])

    @property
    def subtotal(self):
        return sum((i.total for i in self.itens.all()), Decimal('0'))

    @property
    def total(self):
        return self.subtotal + self.taxa_entrega

    def _fluxo(self):
        fluxo = [self.RECEBIDO, self.PREPARO, self.PRONTO]
        if self.tipo == self.ENTREGA:
            fluxo.append(self.CAMINHO)
        fluxo.append(self.CONCLUIDO)
        return fluxo

    def etapas(self):
        """Linha do tempo mostrada para o cliente na tela do pedido."""
        fluxo = self._fluxo()
        nomes = dict(self.STATUS)
        if self.tipo == self.RETIRADA:
            nomes[self.PRONTO] = 'Pronto no balcão'
            nomes[self.CONCLUIDO] = 'Retirado'
        else:
            nomes[self.CONCLUIDO] = 'Entregue'
        atual = fluxo.index(self.status) if self.status in fluxo else -1
        return [{'nome': nomes[s], 'feito': i <= atual, 'atual': i == atual}
                for i, s in enumerate(fluxo)]

    def proximo_status(self):
        fluxo = self._fluxo()
        if self.status in fluxo and self.status != self.CONCLUIDO:
            return fluxo[fluxo.index(self.status) + 1]
        return None

    def proximo_status_nome(self):
        prox = self.proximo_status()
        return dict(self.STATUS).get(prox, '')


class ItemPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name='itens')
    produto = models.ForeignKey(Produto, on_delete=models.SET_NULL, null=True)
    nome = models.CharField(max_length=80)
    preco_unitario = models.DecimalField(max_digits=7, decimal_places=2)
    quantidade = models.PositiveSmallIntegerField(default=1)

    class Meta:
        verbose_name = 'item do pedido'
        verbose_name_plural = 'itens do pedido'

    def __str__(self):
        return f'{self.quantidade}× {self.nome}'

    @property
    def total(self):
        return self.preco_unitario * self.quantidade
