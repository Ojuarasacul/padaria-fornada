from django.urls import path

from . import views

app_name = 'loja'

urlpatterns = [
    path('', views.home, name='home'),
    path('cardapio/', views.cardapio, name='cardapio'),
    path('produto/<slug:slug>/', views.produto, name='produto'),
    path('sacola/', views.sacola, name='sacola'),
    path('sacola/adicionar/<int:produto_id>/', views.sacola_adicionar, name='sacola_adicionar'),
    path('sacola/remover/<int:produto_id>/', views.sacola_remover, name='sacola_remover'),
    path('finalizar/', views.finalizar, name='finalizar'),
    path('pedido/<str:codigo>/', views.pedido, name='pedido'),
    path('acompanhar/', views.acompanhar, name='acompanhar'),
    path('sobre/', views.sobre, name='sobre'),
    path('painel/', views.painel, name='painel'),
    path('painel/avancar/<str:codigo>/', views.painel_avancar, name='painel_avancar'),
]
