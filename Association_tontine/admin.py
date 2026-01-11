from django.contrib import admin
from django.utils.html import format_html
from django.contrib.admin.models import LogEntry

# Register your models here.
from .models import Membre, Tontines, Pret, Cotisation, Epargne, Versementsol, Versementcotis, Sanction, Aide, Remboursement, Don

admin.site.register(Don)
admin.site.register(Pret)
admin.site.register(Aide)
admin.site.register(Membre)
admin.site.register(Epargne)
admin.site.register(Tontines)
admin.site.register(Sanction)
admin.site.register(Cotisation)
admin.site.register(Versementsol)
admin.site.register(Remboursement)
admin.site.register(Versementcotis)

