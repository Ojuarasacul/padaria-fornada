from decimal import Decimal

from django import template

register = template.Library()


@register.filter
def brl(valor):
    """12.5 -> 'R$ 12,50' (formato brasileiro, sem depender do locale do servidor)."""
    if valor in (None, ''):
        return ''
    valor = Decimal(valor).quantize(Decimal('0.01'))
    inteiro, centavos = f'{valor:.2f}'.split('.')
    inteiro = f'{int(inteiro):,}'.replace(',', '.')
    return f'R$ {inteiro},{centavos}'


@register.filter
def telefone(valor):
    v = ''.join(c for c in str(valor) if c.isdigit())
    if len(v) == 11:
        return f'({v[:2]}) {v[2]} {v[3:7]}-{v[7:]}'
    if len(v) == 10:
        return f'({v[:2]}) {v[2:6]}-{v[6:]}'
    return valor
