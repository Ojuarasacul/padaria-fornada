from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path

admin.site.site_header = 'Fornada · Gestão'
admin.site.site_title = 'Fornada'
admin.site.index_title = 'Painel da padaria'

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('loja.urls')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
