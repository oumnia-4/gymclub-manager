from django.contrib.auth.decorators import login_required
from django.http import HttpResponseForbidden
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Membre, TypeAbonnement, Paiement
from datetime import date

@login_required
def dashboard(request):
    from datetime import date, timedelta
    from collections import Counter
    import json

    tous_membres = Membre.objects.all()
    membres_actifs = [m for m in tous_membres if m.est_actif()]
    membres_expires = [m for m in tous_membres if not m.est_actif()]
    paiements_recents = Paiement.objects.order_by('-date_paiement')[:5]

    # Membres qui expirent dans les 7 prochains jours
    aujourd_hui = date.today()
    expirent_bientot = [m for m in membres_actifs if m.date_expiration() <= aujourd_hui + timedelta(days=7)]

    # Données graphique ligne (6 derniers mois)
    from dateutil.relativedelta import relativedelta
    mois_labels = []
    mois_data = []
    for i in range(5, -1, -1):
        mois = aujourd_hui - relativedelta(months=i)
        label = mois.strftime('%b')
        count = tous_membres.filter(
            date_inscription__year=mois.year,
            date_inscription__month=mois.month
        ).count()
        mois_labels.append(label)
        mois_data.append(count)

    context = {
        'total_membres': tous_membres.count(),
        'nb_actifs': len(membres_actifs),
        'nb_expires': len(membres_expires),
        'paiements_recents': paiements_recents,
        'expirent_bientot': expirent_bientot,
        'mois_labels': json.dumps(mois_labels),
        'mois_data': json.dumps(mois_data),
    }
    return render(request, 'membres/dashboard.html', context)

@login_required
def liste_membres(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    membres = Membre.objects.all()
    search = request.GET.get('search', '')
    if search:
        membres = membres.filter(nom__icontains=search)
    type_filtre = request.GET.get('type', '')
    if type_filtre:
        membres = membres.filter(type_abonnement__id=type_filtre)
    statut = request.GET.get('statut', '')
    if statut == 'actif':
        membres = [m for m in membres if m.est_actif()]
    elif statut == 'expire':
        membres = [m for m in membres if not m.est_actif()]
    types = TypeAbonnement.objects.all()
    context = {
        'membres': membres,
        'types': types,
        'search': search,
        'type_filtre': type_filtre,
        'statut': statut,
    }
    return render(request, 'membres/liste_membres.html', context)

@login_required
def ajouter_membre(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    types = TypeAbonnement.objects.all()
    if request.method == 'POST':
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        type_id = request.POST.get('type_abonnement')
        duree = request.POST.get('duree')
        date_inscription = request.POST.get('date_inscription')
        Membre.objects.create(
            nom=nom,
            email=email,
            type_abonnement_id=type_id,
            duree=duree,
            date_inscription=date_inscription,
        )
        messages.success(request, f'Membre {nom} ajouté avec succès !')
        return redirect('liste_membres')
    return render(request, 'membres/form_membre.html', {'types': types, 'action': 'Ajouter'})

@login_required
def detail_membre(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    membre = get_object_or_404(Membre, pk=pk)
    paiements = Paiement.objects.filter(membre=membre).order_by('-date_paiement')
    return render(request, 'membres/detail_membre.html', {'membre': membre, 'paiements': paiements})

@login_required
def modifier_membre(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    membre = get_object_or_404(Membre, pk=pk)
    types = TypeAbonnement.objects.all()
    if request.method == 'POST':
        membre.nom = request.POST.get('nom')
        membre.email = request.POST.get('email')
        membre.type_abonnement_id = request.POST.get('type_abonnement')
        membre.duree = request.POST.get('duree')
        membre.date_inscription = request.POST.get('date_inscription')
        membre.save()
        messages.success(request, 'Membre modifié avec succès !')
        return redirect('liste_membres')
    context = {
        'types': types,
        'membre': membre,
        'action': 'Modifier',
    }
    return render(request, 'membres/form_membre.html', context)

@login_required
def supprimer_membre(request, pk):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    membre = get_object_or_404(Membre, pk=pk)
    
    if request.method == 'POST':
        nom = membre.nom
        membre.delete()
        messages.success(request, f'Membre {nom} supprimé.')
        return redirect('liste_membres')
    return render(request, 'membres/confirmer_suppression.html', {'membre': membre})

@login_required
def liste_paiements(request):
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    paiements = Paiement.objects.order_by('-date_paiement')
    membres = Membre.objects.all()
    membre_filtre = request.GET.get('membre', '')
    if membre_filtre:
        paiements = paiements.filter(membre__id=membre_filtre)
    context = {
        'paiements': paiements,
        'membres': membres,
        'membre_filtre': membre_filtre,
    }
    return render(request, 'membres/liste_paiements.html', context)

@login_required
def ajouter_paiement(request):
    membres = Membre.objects.all()
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    if request.method == 'POST':
        membre_id = request.POST.get('membre')
        montant = request.POST.get('montant')
        date_paiement = request.POST.get('date_paiement')
        Paiement.objects.create(
            membre_id=membre_id,
            montant=montant,
            date_paiement=date_paiement,
        )
        messages.success(request, 'Paiement enregistré avec succès !')
        return redirect('liste_paiements')
    return render(request, 'membres/paiement_form.html', {'membres': membres})

@login_required
def supprimer_paiement(request, pk):
    paiement = get_object_or_404(Paiement, pk=pk)
    if not request.user.is_superuser:
        return HttpResponseForbidden("Erreur.Accès refusé.")
    if request.method == 'POST':
        paiement.delete()
        messages.success(request, 'Paiement supprimé.')
        return redirect('liste_paiements')
    return render(request, 'membres/paiement_form.html', {'membres': membres})    