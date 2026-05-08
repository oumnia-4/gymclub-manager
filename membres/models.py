from django.db import models
from datetime import date
from dateutil.relativedelta import relativedelta

DUREE_CHOICES = [
    ('1', 'Mensuel (1 mois)'),
    ('3', 'Trimestriel (3 mois)'),
    ('12', 'Annuel (12 mois)'),
]

class TypeAbonnement(models.Model):
    libelle = models.CharField(max_length=100)
    prix_mensuel = models.DecimalField(max_digits=8, decimal_places=2)
    avantages = models.TextField(blank=True)

    def __str__(self):
        return self.libelle

class Membre(models.Model):
    nom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    type_abonnement = models.ForeignKey(
        TypeAbonnement, on_delete=models.SET_NULL, null=True
    )
    date_inscription = models.DateField(default=date.today)
    duree = models.CharField(max_length=2, choices=DUREE_CHOICES, default='1')

    def date_expiration(self):
        mois = int(self.duree)
        return self.date_inscription + relativedelta(months=mois)

    def est_actif(self):
        return self.date_expiration() >= date.today()

    def __str__(self):
        return self.nom

class Paiement(models.Model):
    membre = models.ForeignKey(Membre, on_delete=models.CASCADE)
    montant = models.DecimalField(max_digits=8, decimal_places=2)
    date_paiement = models.DateField(default=date.today)

    def __str__(self):
        return f"{self.membre.nom} - {self.montant} DH"