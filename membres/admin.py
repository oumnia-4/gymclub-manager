from django.contrib import admin
from .models import TypeAbonnement, Membre, Paiement

@admin.register(TypeAbonnement)
class TypeAbonnementAdmin(admin.ModelAdmin):
    list_display = ['libelle', 'prix_mensuel']

@admin.register(Membre)
class MembreAdmin(admin.ModelAdmin):
    list_display = ['nom', 'email', 'type_abonnement', 'date_inscription', 'duree', 'date_expiration', 'est_actif']
    list_filter = ['type_abonnement', 'duree']
    search_fields = ['nom', 'email']
    list_editable = ['date_inscription']

@admin.register(Paiement)
class PaiementAdmin(admin.ModelAdmin):
    list_display = ['membre', 'montant', 'date_paiement']