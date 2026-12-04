from datetime import datetime, time, timedelta

from django import forms
from django.utils import timezone

from .models import Pedido

ABRE, FECHA = time(6, 30), time(20, 0)
PREPARO_MINUTOS = 20
INTERVALO = 15


def horarios_disponiveis(agora=None):
    """Gera as janelas de retirada/entrega de 15 em 15 minutos.

    Hoje: a partir de agora + tempo de preparo. Se a padaria já fechou,
    oferece os horários de amanhã.
    """
    agora = agora or timezone.localtime()
    tz = agora.tzinfo
    inicio = agora + timedelta(minutes=PREPARO_MINUTOS)
    dia = agora.date()
    if inicio.time() > FECHA:
        dia += timedelta(days=1)
        inicio = datetime.combine(dia, ABRE, tzinfo=tz)
    elif inicio.time() < ABRE:
        inicio = datetime.combine(dia, ABRE, tzinfo=tz)
    # arredonda para o próximo múltiplo de 15
    resto = inicio.minute % INTERVALO
    if resto or inicio.second:
        inicio += timedelta(minutes=INTERVALO - resto)
    inicio = inicio.replace(second=0, microsecond=0)

    fim = datetime.combine(dia, FECHA, tzinfo=tz)
    slots = []
    atual = inicio
    rotulo_dia = 'Hoje' if dia == agora.date() else 'Amanhã'
    while atual <= fim:
        slots.append((atual.isoformat(), f'{rotulo_dia}, {atual:%H:%M}'))
        atual += timedelta(minutes=INTERVALO)
    return slots


class CheckoutForm(forms.ModelForm):
    horario = forms.ChoiceField(label='Horário')

    class Meta:
        model = Pedido
        fields = ['nome', 'telefone', 'tipo', 'endereco', 'horario', 'pagamento', 'observacoes']
        widgets = {
            'tipo': forms.RadioSelect,
            'pagamento': forms.RadioSelect,
            'nome': forms.TextInput(attrs={'placeholder': 'Como podemos te chamar?', 'autocomplete': 'name'}),
            'telefone': forms.TextInput(attrs={'placeholder': '(61) 9 0000-0000', 'autocomplete': 'tel',
                                               'inputmode': 'tel'}),
            'endereco': forms.TextInput(attrs={'placeholder': 'Rua, número, bairro',
                                               'autocomplete': 'street-address'}),
            'observacoes': forms.Textarea(attrs={'rows': 3,
                                                 'placeholder': 'Ex.: pão bem moreninho, sem cebola na focaccia…'}),
        }
        labels = {'tipo': 'Como você quer receber?', 'pagamento': 'Pagamento',
                  'endereco': 'Endereço de entrega', 'observacoes': 'Observações'}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['horario'].choices = horarios_disponiveis()

    def clean_telefone(self):
        tel = ''.join(c for c in self.cleaned_data['telefone'] if c.isdigit())
        if len(tel) < 10:
            raise forms.ValidationError('Informe o telefone com DDD.')
        return tel

    def clean_horario(self):
        return datetime.fromisoformat(self.cleaned_data['horario'])

    def clean(self):
        dados = super().clean()
        if dados.get('tipo') == Pedido.ENTREGA and not dados.get('endereco'):
            self.add_error('endereco', 'Precisamos do endereço para entregar.')
        return dados


class AcompanharForm(forms.Form):
    codigo = forms.CharField(max_length=8, label='Código do pedido',
                             widget=forms.TextInput(attrs={'placeholder': 'Ex.: KM482',
                                                           'autocapitalize': 'characters'}))
