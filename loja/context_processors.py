from .sacola import Sacola


def sacola(request):
    """Deixa a quantidade de itens da sacola disponível no menu de todas as páginas."""
    return {'qtd_sacola': len(Sacola(request))}
