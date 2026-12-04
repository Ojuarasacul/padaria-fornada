from datetime import datetime
from decimal import Decimal
from zoneinfo import ZoneInfo

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .forms import horarios_disponiveis
from .models import Pedido, Produto
from .templatetags.loja_extras import brl

SP = ZoneInfo('America/Sao_Paulo')


class PaginasTest(TestCase):
    def test_paginas_publicas_abrem(self):
        for nome in ['home', 'cardapio', 'sacola', 'acompanhar', 'sobre']:
            with self.subTest(pagina=nome):
                self.assertEqual(self.client.get(reverse(f'loja:{nome}')).status_code, 200)

    def test_cardapio_filtra_por_categoria(self):
        r = self.client.get(reverse('loja:cardapio'), {'categoria': 'cafe'})
        nomes = [p.nome for p in r.context['produtos']]
        self.assertIn('Cappuccino', nomes)
        self.assertNotIn('Pão francês', nomes)

    def test_painel_exige_login_da_equipe(self):
        r = self.client.get(reverse('loja:painel'))
        self.assertEqual(r.status_code, 302)


class FluxoDePedidoTest(TestCase):
    def setUp(self):
        self.pao = Produto.objects.get(slug='pao-frances')
        self.croissant = Produto.objects.get(slug='croissant')

    def _encher_sacola(self):
        self.client.post(reverse('loja:sacola_adicionar', args=[self.pao.id]), {'quantidade': 10})
        self.client.post(reverse('loja:sacola_adicionar', args=[self.croissant.id]), {'quantidade': 2})

    def test_sacola_soma_itens(self):
        self._encher_sacola()
        r = self.client.get(reverse('loja:sacola'))
        self.assertEqual(r.context['subtotal'], Decimal('31.00'))  # 10 × 0,90 + 2 × 11,00

    def test_checkout_cria_pedido_e_limpa_sacola(self):
        self._encher_sacola()
        horario = horarios_disponiveis()[0][0]
        r = self.client.post(reverse('loja:finalizar'), {
            'nome': 'Ana Souza', 'telefone': '(61) 99999-1234', 'tipo': 'entrega',
            'endereco': 'SQN 210, bloco B', 'horario': horario, 'pagamento': 'pix',
        })
        pedido = Pedido.objects.get()
        self.assertRedirects(r, pedido.get_absolute_url())
        self.assertEqual(pedido.itens.count(), 2)
        self.assertEqual(pedido.total, Decimal('37.00'))  # 31 + 6 de entrega
        self.assertEqual(pedido.telefone, '61999991234')
        self.assertEqual(len(self.client.session['sacola']), 0)

    def test_entrega_sem_endereco_da_erro(self):
        self._encher_sacola()
        r = self.client.post(reverse('loja:finalizar'), {
            'nome': 'Ana', 'telefone': '61999991234', 'tipo': 'entrega',
            'horario': horarios_disponiveis()[0][0], 'pagamento': 'pix',
        })
        self.assertEqual(r.status_code, 200)
        self.assertIn('endereco', r.context['form'].errors)
        self.assertFalse(Pedido.objects.exists())

    def test_equipe_avanca_status(self):
        pedido = Pedido.objects.create(nome='Ana', telefone='61999991234',
                                       horario=datetime(2026, 12, 4, 9, 0, tzinfo=SP))
        equipe = User.objects.create_user('balcao', password='x', is_staff=True)
        self.client.force_login(equipe)
        self.client.post(reverse('loja:painel_avancar', args=[pedido.codigo]))
        pedido.refresh_from_db()
        self.assertEqual(pedido.status, Pedido.PREPARO)

    def test_acompanhar_por_codigo(self):
        pedido = Pedido.objects.create(nome='Ana', telefone='61999991234',
                                       horario=datetime(2026, 12, 4, 9, 0, tzinfo=SP))
        r = self.client.get(reverse('loja:acompanhar'), {'codigo': pedido.codigo.lower()})
        self.assertRedirects(r, pedido.get_absolute_url())


class RegrasTest(TestCase):
    def test_horarios_respeitam_preparo_e_intervalo(self):
        agora = datetime(2026, 12, 4, 10, 7, tzinfo=SP)
        slots = horarios_disponiveis(agora)
        self.assertEqual(slots[0][1], 'Hoje, 10:30')  # 10:07 + 20 min → arredonda para 10:30

    def test_depois_de_fechar_oferece_amanha(self):
        agora = datetime(2026, 12, 4, 21, 0, tzinfo=SP)
        self.assertEqual(horarios_disponiveis(agora)[0][1], 'Amanhã, 06:30')

    def test_formato_brl(self):
        self.assertEqual(brl(Decimal('1234.5')), 'R$ 1.234,50')
