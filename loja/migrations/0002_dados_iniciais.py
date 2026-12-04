"""Cardápio inicial da padaria.

Coloquei os produtos numa migration de dados para que qualquer pessoa que
clonar o projeto rode `python manage.py migrate` e já veja o site completo,
sem precisar cadastrar tudo na mão pelo admin.
"""
from datetime import time
from decimal import Decimal

from django.db import migrations

CATEGORIAS = [
    ('Pães', 'paes', 1),
    ('Folhados', 'folhados', 2),
    ('Doces e bolos', 'doces', 3),
    ('Café', 'cafe', 4),
]

# categoria, nome, slug, chamada, descricao, preco, unidade, imagem, destaque, fornadas
PRODUTOS = [
    ('paes', 'Pão francês', 'pao-frances',
     'Casca que estala. Miolo que abraça.',
     'O clássico de toda manhã, feito com farinha especial e 18 horas de fermentação lenta. '
     'Sai do forno cinco vezes por dia, então sempre tem fornada fresca.',
     '0.90', 'un', 'pao-frances.jpg', True, ['06:30', '09:00', '11:30', '16:00', '18:30']),
    ('paes', 'Fermentação natural', 'fermentacao-natural',
     '48 horas de paciência em cada fatia.',
     'Levain próprio, farinha integral e um toque de centeio. Casca grossa, miolo úmido e aquela '
     'acidez leve que combina com tudo, da manteiga ao azeite.',
     '24.00', '700 g', 'fermentacao-natural.jpg', True, ['07:30', '15:00']),
    ('paes', 'Baguete tradicional', 'baguete',
     'Do jeito francês, sem atalho.',
     'Massa hidratada, longa fermentação e corte feito à mão. Ideal para bruschetta ou para comer '
     'puro, ainda quente.',
     '9.50', 'un', 'baguete.jpg', False, ['08:00', '17:00']),
    ('paes', 'Pão de forma da casa', 'pao-de-forma',
     'Macio de verdade, sem conservante.',
     'Fatiado na hora, com leite, manteiga e um toque de mel. Dura até 4 dias bem fechado.',
     '16.00', '500 g', 'pao-de-forma.jpg', False, ['09:30']),
    ('paes', 'Australiano com sementes', 'australiano',
     'Escuro, levemente adocicado, cheio de grãos.',
     'Cacau, melado de cana, girassol, linhaça e aveia por cima.',
     '19.00', '450 g', 'australiano.jpg', False, ['10:00']),
    ('paes', 'Focaccia de tomate-cereja', 'focaccia',
     'Azeite, alecrim e tomate assado.',
     'Massa aerada de alta hidratação, finalizada com flor de sal. Vendida em pedaço generoso.',
     '14.00', 'pedaço', 'focaccia.jpg', False, ['11:00', '17:30']),
    ('paes', 'Pão de queijo', 'pao-de-queijo',
     'Mineiro, com queijo canastra.',
     'Polvilho azedo e doce, queijo meia-cura de verdade. Crocante por fora, puxa-puxa por dentro.',
     '4.50', 'un', 'pao-de-queijo.jpg', True, ['06:30', '08:30', '15:30']),
    ('folhados', 'Croissant amanteigado', 'croissant',
     '27 camadas. Nenhuma pressa.',
     'Manteiga francesa laminada em três dias de processo. Leve, folhado e com aquele barulho bom '
     'quando você morde.',
     '11.00', 'un', 'croissant.jpg', True, ['07:00', '10:30']),
    ('folhados', 'Caracol de canela', 'caracol-canela',
     'Canela, açúcar mascavo e cobertura de cream cheese.',
     'Massa brioche enrolada à mão. Sai morninho, melhor ainda com café.',
     '12.00', 'un', 'caracol-canela.jpg', False, ['09:00', '16:30']),
    ('doces', 'Bolo de cenoura', 'bolo-cenoura',
     'Com ganache de chocolate meio amargo.',
     'Receita de família, fofinho e com casquinha de chocolate que quebra.',
     '9.00', 'fatia', 'bolo-cenoura.jpg', False, []),
    ('doces', 'Naked cake de frutas vermelhas', 'naked-cake',
     'Sob encomenda, para 15 pessoas.',
     'Massa de baunilha, recheio de creme e frutas vermelhas frescas. Encomende até as 14h '
     'do dia anterior.',
     '139.00', 'inteiro', 'naked-cake.jpg', False, []),
    ('doces', 'Cookie de chocolate', 'cookies',
     'Borda crocante, centro mole.',
     'Três tipos de chocolate e flor de sal. Assado em pequenas fornadas o dia todo.',
     '7.50', 'un', 'cookies.jpg', False, ['10:00', '15:00']),
    ('doces', 'Kit café da manhã', 'kit-cafe-da-manha',
     'Para dois. Chega pronto para a mesa.',
     '4 pães franceses, 2 croissants, 4 pães de queijo, manteiga da casa e geleia de frutas vermelhas. '
     'O favorito de quem pede entrega no domingo.',
     '59.00', 'kit', 'sacola.jpg', False, []),
    ('cafe', 'Café coado', 'cafe-coado',
     'Passado na hora, no filtro de pano.',
     'Blend de grãos especiais com notas de chocolate e caramelo. Copo de 200 ml.',
     '6.50', '200 ml', 'cafe-mesa.jpg', False, []),
    ('cafe', 'Cappuccino', 'cappuccino',
     'Grão especial do cerrado mineiro.',
     'Espresso duplo com leite vaporizado e microespuma. Vai em copo térmico quando é para viagem.',
     '10.00', '240 ml', 'cappuccino.jpg', False, []),
]


def criar(apps, schema_editor):
    Categoria = apps.get_model('loja', 'Categoria')
    Produto = apps.get_model('loja', 'Produto')
    Fornada = apps.get_model('loja', 'Fornada')

    cats = {}
    for nome, slug, ordem in CATEGORIAS:
        cats[slug], _ = Categoria.objects.get_or_create(slug=slug, defaults={'nome': nome, 'ordem': ordem})

    for ordem, (cat, nome, slug, chamada, desc, preco, unidade, img, destaque, fornadas) in enumerate(PRODUTOS):
        p, criado = Produto.objects.get_or_create(slug=slug, defaults=dict(
            categoria=cats[cat], nome=nome, chamada=chamada, descricao=desc,
            preco=Decimal(preco), unidade=unidade, imagem_padrao=img,
            destaque=destaque, ordem=ordem,
        ))
        if criado:
            for h in fornadas:
                hh, mm = map(int, h.split(':'))
                Fornada.objects.create(produto=p, horario=time(hh, mm))


def apagar(apps, schema_editor):
    apps.get_model('loja', 'Produto').objects.all().delete()
    apps.get_model('loja', 'Categoria').objects.all().delete()


class Migration(migrations.Migration):
    dependencies = [('loja', '0001_initial')]
    operations = [migrations.RunPython(criar, apagar)]
