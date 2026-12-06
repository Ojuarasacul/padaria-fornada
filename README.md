# Fornada — padaria artesanal em Django

**Pão quente. Sem fila.**

Site de pedidos para a padaria da Maria, desenvolvido para a atividade "Desenvolvimento de aplicação Web utilizando Django" (IESB, turma Construção de Backend).
O site resolve dois problemas que a diretora apontou: **filas longas no balcão** e **clientes que precisam se deslocar até a loja para comprar**.

![Página inicial](docs/prints/13-site-home.jpg)

## O que o site faz

| Para o cliente | Para a equipe |
| --- | --- |
| Cardápio com fotos, preços e filtro por categoria | Painel de pedidos em colunas (Recebidos → Em preparo → Prontos/A caminho) |
| Horário das fornadas do dia, com status ("quentinho agora", "no forno") | Botão para avançar o status de cada pedido |
| Sacola de compras | Admin do Django personalizado: produtos, fornadas, preços e pedidos |
| Checkout com **retirada no balcão** (fura-fila) ou **entrega** | Indicadores de pedidos em aberto e entregues hoje |
| Escolha do horário de retirada, em intervalos de 15 min | |
| Código do pedido e página de acompanhamento em tempo real | |

## Como rodar

Você precisa do Python 3.10 ou mais novo.

```bash
git clone https://github.com/Ojuarasacul/padaria-fornada.git
cd padaria-fornada
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate           # cria o banco e já cadastra o cardápio
python manage.py createsuperuser   # usuário da equipe (painel e admin)
python manage.py runserver
```

Abra no navegador:

- Site: http://127.0.0.1:8000/
- Painel da equipe: http://127.0.0.1:8000/painel/
- Admin: http://127.0.0.1:8000/admin/

> O cardápio (4 categorias, 15 produtos e horários de fornada) é criado por uma *migration* de dados (`loja/migrations/0002_dados_iniciais.py`). Não é preciso cadastrar nada à mão.

### Testes

```bash
python manage.py test loja
```

São 11 testes, que cobrem as páginas, a sacola, o checkout, o painel da equipe e as regras de horário.

## Estrutura

```
padaria-fornada/
├── config/              # settings, urls do projeto
├── loja/                # app principal
│   ├── models.py        # Categoria, Produto, Fornada, Pedido, ItemPedido
│   ├── views.py         # páginas do site + painel da equipe
│   ├── forms.py         # checkout e horários disponíveis
│   ├── sacola.py        # sacola guardada na sessão
│   ├── admin.py         # admin personalizado
│   ├── templates/loja/  # HTML (Django Templates)
│   ├── static/loja/     # CSS, JS e fotos
│   └── tests.py
├── templates/admin/     # identidade visual do admin
├── docs/
│   ├── relatorio.pdf    # relatório / tutorial da atividade
│   └── prints/          # imagens deste README
└── .vscode/             # extensões recomendadas e configuração de debug
```

## Design

O guia visual (cores, tipografia, componentes e tom de voz) foi montado no Figma antes de partir para o CSS:

![Guia visual no Figma](docs/prints/01-figma-guia-visual.jpg)

## Tecnologias

- Python 3 + Django 4.2
- SQLite
- HTML, CSS e JavaScript puros (sem framework de CSS)
- VS Code (extensões Python, Django e Figma for VS Code)
- Figma

## Créditos

Fotos de produtos: [Unsplash](https://unsplash.com) (licença livre do Unsplash).
Endereço e telefone da padaria são fictícios.
