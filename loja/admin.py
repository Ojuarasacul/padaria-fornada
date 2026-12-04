from django.contrib import admin
from django.utils.html import format_html

from .models import Categoria, Fornada, ItemPedido, Pedido, Produto


@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ['nome', 'ordem']
    list_editable = ['ordem']
    prepopulated_fields = {'slug': ['nome']}


class FornadaInline(admin.TabularInline):
    model = Fornada
    extra = 1


@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ['miniatura', 'nome', 'categoria', 'preco', 'unidade', 'destaque', 'disponivel']
    list_display_links = ['miniatura', 'nome']
    list_editable = ['preco', 'destaque', 'disponivel']
    list_filter = ['categoria', 'disponivel', 'destaque']
    search_fields = ['nome']
    prepopulated_fields = {'slug': ['nome']}
    inlines = [FornadaInline]

    @admin.display(description='')
    def miniatura(self, obj):
        return format_html('<img src="{}" style="width:44px;height:44px;object-fit:cover;border-radius:10px">',
                           obj.url_imagem)


class ItemInline(admin.TabularInline):
    model = ItemPedido
    extra = 0
    readonly_fields = ['nome', 'preco_unitario', 'quantidade']
    exclude = ['produto']


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ['codigo', 'nome', 'tipo', 'horario', 'status', 'pagamento', 'total_formatado']
    list_filter = ['status', 'tipo', 'pagamento', 'horario']
    list_editable = ['status']
    search_fields = ['codigo', 'nome', 'telefone']
    date_hierarchy = 'horario'
    inlines = [ItemInline]

    @admin.display(description='total')
    def total_formatado(self, obj):
        return f'R$ {obj.total:.2f}'.replace('.', ',')
