import json
import logging
from datetime import datetime

from django.conf import settings
from django.contrib import messages
from django.contrib.auth import authenticate, login as auth_login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User as AuthUser
from django.contrib.auth.hashers import check_password, make_password
from django.contrib.auth.forms import UserCreationForm
from django.core.mail import send_mail
from django.db import models
from django.db.models import Sum
from django.http import HttpResponse, HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Membre, Tontines, Pret, Cotisation, Epargne, Versementsol, Versementcotis, Sanction, Aide, Remboursement, Don, Notification, TontinesMembres
from .forms import MembreForm, LoginForm, TontinesForm, UserForm, PretForm, DonForm, AideForm, SanctionForm, RemboursementForm, VersementsolForm, VersementcotisForm, EpargneForm, CotisationForm, CustomAuthenticationForm, PasswordRegistrationForm, TontineChoiceForm, NotificationForm

logging.basicConfig(level=logging.INFO)

def home(request):
    request.session.flush()
    return render(request,'home.html')

def base(request):
    return render(request,'base.html')

def page_accueil(request):
    membres = Membre.objects.exclude(anneenais__isnull=True)
    current_year = datetime.now().year
    ages = [current_year - m.anneenais for m in membres if m.anneenais and m.anneenais > 1900]
    groupes = {}
    for age in ages:
        tranche = f"{(age//10)*10}-{(age//10)*10+9}"
        groupes[tranche] = groupes.get(tranche, 0) + 1
    context = {
        "groupes_ages_labels": json.dumps(list(groupes.keys())),
        "groupes_ages_values": json.dumps(list(groupes.values())),
    }
    return render(request, "accueil.html", context)

def login_view(request):
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        try:
            user = AuthUser.objects.get(username=username)
            if user.has_usable_password():
                user_auth = authenticate(request, username=username, password=password)
                if user_auth is not None:
                    auth_login(request, user_auth)
                    if user_auth.is_superuser:
                        return redirect('tableau_de_bord_global')
                    else:
                        return redirect('page_accueil')
                else:
                    return render(request, 'login.html', {'erreur': "Mot de passe incorrect."})
            else:
                return redirect('register',username=username)
        except AuthUser.DoesNotExist:
                return render(request, 'login.html', {'erreur': "Nom d'utilisateur invalide."})

    return render(request,'login.html')

def register(request, username):
    try:
        user = AuthUser.objects.get(username=username)
    except AuthUser.DoesNotExist:
        messages.error(request, "Utilisateur introuvable.")
        return redirect('login')
    if request.method == 'POST':
        form = PasswordRegistrationForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data['password']
            user.set_password(password)
            user.save()
            messages.success(request, "Mot de passe défini avec succès. Vous pouvez maintenant vous connecter.")
            return redirect('login')
    else:
       form = PasswordRegistrationForm()
    return render(request, 'register.html', {'form': form, 'username': username})

def liste_super_utilisateurs(request):
    super_utilisateurs = AuthUser.objects.filter(is_superuser=True)
    return render(request, 'liste_super_utilisateurs.html', {'super_utilisateurs': super_utilisateurs})

def success_page(request):
    return render(request, 'success_page.html')

def notification_super_utilisateur(request, user_id):
    super_utilisateur = get_object_or_404(AuthUser, id=user_id)
    if not super_utilisateur.is_superuser:
        messages.error(request, "Cet utilisateur n'est pas un super utilisateur.")
        return redirect('liste_super_utilisateurs')
    if request.method == 'POST':
        message = request.POST.get('message')
        Notification.objects.create(super_utilisateur=super_utilisateur, message=message)
        messages.success(request, "Notification envoyée au super utilisateur.")
        return redirect('liste_super_utilisateurs')
    return render(request, 'notification_super_utilisateur.html', {'super_utilisateur': super_utilisateur})

def gerer_notifications(request):
    if not request.user.is_superuser:
        return redirect('home')
    notifications = Notification.objects.filter(statut='en_attente')
    if request.method == 'POST':
        id = request.POST.get('id')
        action = request.POST.get('action')
        notification = Notification.objects.get(id=id)
        if action == 'valider':
            notification.statut = 'valide'
        elif action == 'refuser':
            notification.statut = 'refuse'
        notification.save()
    return render(request, 'gerer_notifications.html', {'notifications': notifications})

def notification_utilisateur(message, user=None):
    sujet = "Notification Importante"
    corps = message
    if user:
        corps += f"\n\nUtilisateur: {user.username} ({user.email})"
    super_utilisateurs = AuthUser.objects.filter(is_superuser=True)
    emails = [admin.email for admin in super_utilisateurs if admin.email]
    if emails:
        send_mail(
            sujet,
            corps,
            settings.DEFAULT_FROM_EMAIL,
            emails,
            fail_silently=False,
        )

def choix_tontine(request):
    if request.method == 'POST':
        form = TontineChoiceForm(request.POST)
        if form.is_valid():
            notification = Notification()
            notification.utilisateur = request.user
            notification.details =f"Choix de la tontine : {form.cleaned_data['tontine']}"
            notification.statut = 'en_attente'
            notification.save()
            messages.success(request, "Votre choix de tontine a été soumis.")
            return redirect('voir_notifications')
    else:
        form = TontineChoiceForm()
    return render(request, 'choix_tontine.html', {'form': form})

def soumettre_demande(request):
    if request.method == 'POST':
        form = NotificationForm(request.POST)
        if form.is_valid():
            notification = form.save(commit=False)
            notification.utilisateur = request.user
            notification.save()
            messages.success(request, "Votre demande de tontine a été soumise avec succès.")
            return redirect('voir_notifications')
    else:
        form = NotificationForm()
    return render(request, 'soumettre_demande.html', {'form': form})

def afficher_notifications(request):
    if not request.user.is_superuser:
        return redirect('home')
    notifications = Notification.objects.filter(statut='en_attente')
    return render(request, 'voir_notifications.html', {'notifications': notifications})

def appliquer_modification(notification):
    try:
        data = json.loads(notification.details)
        logging.info(f"Données extraites : {data}")
    except json.JSONDecodeError:
        logging.error("Erreur de décodage JSON.")
        return False
    type_modif = notification.type_modification
    logging.info(f"Type de modification : {type_modif}")
    if type_modif == 'Tontine':
        try:
            tontine, created = Tontines.objects.update_or_create(
                idTontines=data['id'],
                defaults={'nomTontines': data['nom']}
            )
            action = 'créée' if created else 'mise à jour'
            logging.info(f"Tontine {action} : {tontine.nomTontines}")
        except Exception as e:
            logging.error(f"Erreur lors de la mise à jour de la tontine : {e}")
            return False
    elif type_modif == 'Pret':
        prets = Pret.objects.get(idMembre_preteur=data['idMembre_preteur'], idMembre_avaliste=data['idMembre_avaliste'])
        prets.montant = data.get('montant')
        prets.pourcentage = data.get('pourcentage')
        prets.date_demande = data.get('date_demande')
        prets.save()
    elif type_modif == 'Remboursement':
        remboursements = Remboursement.objects.get(idpret=data['idpret'])
        remboursements.montant_rembourse = data.get('montant_rembourse')
        remboursements.date_remboursement = data.get('date_remboursement')
        remboursements.save()
    elif type_modif == 'Epargne':
        epargnes = Epargne.objects.get(idMembre=data['idMembre'], idSeance=data['idSeance'])
        epargnes.montant = data.get('montant')
        epargnes.modeVersement = data.get('modeVersement')
        epargnes.couponVersement = data.get('couponVersement')
        epargnes.save()

def valider_demande(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id)
    if request.method == 'POST':
        try:
            details = json.loads(notification.details)
        except json.JSONDecodeError:
            messages.error(request, "Erreur lors de la lecture des détails de la notification.")
            return redirect('voir_notifications')
        try:
            membre_instance = Membre.objects.get(user=notification.utilisateur)
        except Membre.DoesNotExist:
            messages.error(request, "Membre lié à l'utilisateur non trouvé.")
            return redirect('voir_notifications')
        if notification.type_modification == 'Tontine':
            id_tontine = details.get('id')
            try:
                tontine_instance = Tontines.objects.get(idTontines=id_tontine)
            except Tontines.DoesNotExist:
                messages.error(request, "La tontine spécifiée est introuvable.")
                return redirect('voir_notifications')
            dernier_numero = TontinesMembres.objects.filter(
                membres=membre_instance, tontines=tontine_instance
                    ).aggregate(models.Max('numero_adhesion'))['numero_adhesion__max'] or 0
            TontinesMembres.objects.create(
                membres=membre_instance,
                tontines=tontine_instance,
                numero_adhesion=dernier_numero + 1
            )
            messages.success(request, f"{membre_instance.nom} a bien été ajouté à la tontine {tontine_instance.nomTontines} avec l'identifiant d'adhésion #{dernier_numero + 1}.")
            if TontinesMembres.objects.filter(membres=membre_instance, tontines=tontine_instance).exists():
                messages.warning(request, "Ce membre est déjà inscrit à cette tontine.")
            else:
                TontinesMembres.objects.create(membres=membre_instance, tontines=tontine_instance)
                messages.success(request, f"{membre_instance.nom} a bien été ajouté à la tontine {tontine_instance.nomTontines}.")
        elif notification.type_modification == 'Pret':
            id_pret = details.get('idPret')
            pret_instance = get_object_or_404(Pret, idpret=id_pret)
            id_membre_avaliste = details.get('idMembre_avaliste')
            montant = details.get('montant')
            pourcentage = details.get('pourcentage')
            date_demande = details.get('date_demande')
            Pret.objects.update_or_create(
                id=pret_instance.idpret,
                defaults={
                    'idMembre_preteur': membre_instance,
                    'idMembre_avaliste': get_object_or_404(Membre, idMembre=id_membre_avaliste) if id_membre_avaliste else None,
                    'montant': montant,
                    'pourcentage': pourcentage,
                    'date_demande': date_demande,
                }
            )
        elif notification.type_modification == 'Remboursement':
            Remboursement.objects.update_or_create(
                idpret=details.get('idpret'),
                defaults={
                    'montant_rembourse': details.get('montant_rembourse'),
                    'date_remboursement': details.get('date_remboursement'),
                }
            )
        elif notification.type_modification == 'Epargne':
            Epargne.objects.update_or_create(
                idMembre=details.get('idMembre'),
                defaults={
                    'montant': details.get('montant'),
                    'modeVersement': details.get('modeVersement'),
                }
            )
        elif notification.type_modification == 'Don':
            Don.objects.update_or_create(
                idTontines=details.get('idTontines'),
                defaults={
                    'nature_don': details.get('nature_don'),
                    'montant_don': details.get('montant_don'),
                    'date_don': details.get('date_don'),
                    'description_don': details.get('description_don'),
                }
            )
        elif notification.type_modification == 'Aide':
            Aide.objects.update_or_create(
                idMembre=details.get('idMembre'),
                defaults={
                    'date': details.get('date'),
                    'motif_aide': details.get('motif_aide'),
                    'montantAide': details.get('montantAide'),
                    'nomBeneficiaire': details.get('nomBeneficiaire'),
                }
            )
        elif notification.type_modification == 'Sanction':
            Sanction.objects.update_or_create(
                idMembre=details.get('idMembre'),
                defaults={
                    'dateSanction': details.get('dateSanction'),
                    'typeSanction': details.get('typeSanction'),
                    'montant': details.get('montant'),
                    'raison': details.get('raison'),
                }
            )
        elif notification.type_modification == 'Versementsol':
            Versementsol.objects.update_or_create(
                idMembre=details.get('idMembre'),
                defaults={
                    'montant': details.get('montant'),
                    'modeVersement': details.get('modeVersement'),
                }
            )
        elif notification.type_modification == 'Versementcotis':
            Versementcotis.objects.update_or_create(
                idMembre=details.get('idMembre'),
                defaults={
                    'montant': details.get('montant'),
                    'codeCotisation': details.get('codeCotisation'),
                }
            )
        elif notification.type_modification == 'Cotisation':
            Cotisation.objects.update_or_create(
                idMembre=details.get('idMembre'),
                defaults={
                    'codeCotisation': details.get('codeCotisation'),
                    'libelle': details.get('libelle'),
                    'nbPartMax': details.get('nbPartMax'),
                }
            )
        notification.statut = 'valide'
        notification.save()
        messages.success(request, "La demande a été validée et les modifications appliquées avec succès.")
        return redirect('voir_notifications')
    return render(request, 'confirmation_demande.html', {
        'notification': notification
    })

def refuser_demande(request, notification_id):
    demande = get_object_or_404(Notification, id=notification_id)
    if request.method == 'POST':
        demande.statut = 'refuse'
        demande.save()
        messages.success(request, "La demande a été refusée avec succès.")
        return redirect('tableau_de_bord_global')
    return render(request, 'refuser_demande.html', {
        'demande': demande,
        'details': demande.details
    })

@login_required
@require_POST
def supprimer_notification(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id)
    if notification.statut in ['valide', 'refuse']:
        notification.delete()
        messages.success(request, "Notification supprimée avec succès.")
    else:
        messages.warning(request, "Vous ne pouvez supprimer que les notifications traitées.")
    return redirect('voir_notifications')

def voir_notifications(request):
    notifications = Notification.objects.all().order_by('-date_envoi')
    return render(request, 'voir_notifications.html', {'notifications': notifications})

def traiter_notification(request, notification_id):
    notification = get_object_or_404(Notification, id=notification_id, statut='en_attente')
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'valider':
            if appliquer_modification(notification):
                notification.statut = 'valide'
                notification.save()
                messages.success(request, "Modification validée et appliquée.")
            else:
                messages.error(request, "Erreur lors de l'application de la modification.")
        elif action == 'refuser':
            notification.statut = 'refuse'
            notification.save()
            messages.info(request, "Modification refusée.")
        else:
            messages.error(request, "Action inconnue.")
        return redirect('voir_notifications')
    return render(request, 'traiter_notification.html', {'notification': notification})

def choix_parametres_tontine(request, user_id):
    user = get_object_or_404(Membre, user_id=user_id)
    tontines = user.tontines.all()
    if request.method == 'POST':
        idTontines = request.POST.get('tontine')
        return redirect('page_tontine', idTontines=idTontines)
    return render(request, 'choix_parametres_tontine.html', {'user': user, 'tontines': tontines})

def select_tontine_view(request):
    if request.method == 'POST':
        tontine_id = request.POST.get('tontine_id')
        membres = Membre.objects.get(login=request.user.login)
        membres.tontine = Tontines.objects.get(id=tontine_id)
        membre.save()
        messages.success(request, "Tontine sélectionnée avec succès.")
        return redirect('tableau_de_bord')
    tontine = Tontines.objects.all()
    return render(request, 'select_tontine.html', {'tontine': tontine})

@login_required
def tableau_de_bord_global(request):
    membres = Membre.objects.prefetch_related('tontine').all()
    for membre_info in membres:
        membre_info.total_prets = 0
        membre_info.total_epargnes = 0
    return render(request, 'tableau_de_bord_global.html', {'membres': membres})

def tableau_de_bord(request):
    try:
        membre_info = Membre.objects.get(user=request.user)
        tontine = membre_info.tontines.all()
        prets_info = Pret.objects.filter(idmembre_preteur=membre_info) | \
                     Pret.objects.filter(idmembre_avaliste=membre_info)
        epargnes_info = Epargne.objects.filter(idmembre=membre_info)
    except Membre.DoesNotExist:
        membre_info = None
        tontine = []
        prets_info = []
        epargnes_info = []
    except Exception as e:
        print(f"Une erreur s'est produite : {e}")
        membre_info = None
        tontine = []
        prets_info = []
        epargnes_info = []
    context = {
        'membre': membre_info,
        'tontine': tontine,
        'prets': prets_info,
        'epargnes': epargnes_info,
    }
    return render(request, 'tableau_de_bord.html', context)

@login_required
def membres(request):
    if request.user.is_authenticated:
        if request.user.is_superuser:
            membres = Membre.objects.all().prefetch_related('tontine')
        else:
            membre_utilisateur = Membre.objects.filter(user=request.user).first()
            if membre_utilisateur:
                tontines_utilisateur = membre_utilisateur.tontines.all()
                membres = Membre.objects.filter(tontines__in=tontines_utilisateur).distinct()
            else:
                membres = []
        return render(request, 'membre.html', {'membres': membres})
    else:
        return redirect('login')

def tontine(request):
    tontine = list(Tontines.objects.all())
    return render(request, 'tontine.html', { 'tontine': tontine})

def creer_pret(request):
    if request.method == 'POST':
        form = PretForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('prets')
    else:
        form = PretForm()
    return render(request, 'creer_pret.html', {'form': form})

def prets(request):
    prets = Pret.objects.all()
    context = {
        'prets': prets,
    }
    return render(request, 'pret.html', context)

def epargnes(request):
    membres = Membre.objects.all()
    epargnes = Epargne.objects.filter(idmembre__in=membres)
    context = {
        'epargnes': epargnes,
        'membres': membres,
    }
    return render(request, 'epargne.html', context)

def aides(request):
    membres = Membre.objects.get(user=request.user)
    aides = Aide.objects.all(membres=membres)
    return render(request, 'aide.html', {'aides': aides})

def versementsols(request):
    membres = Membre.objects.get(user=request.user)
    versementsols = Versementsol.objects.all(membres=membres)
    return render(request, 'versementsol.html', {'versementsols': versementsols})

def versementcotisa(request):
    membres = Membre.objects.get(user=request.user)
    versementcotisa = Versementcotis.objects.all(membres=membres)
    return render(request, 'versementcotis.html', {'versementcotisa': versementcotisa})

def cotisations(request):
    membres = Membre.objects.all()
    cotisations = Cotisation.objects.filter(idmembre__in=membres)
    context = {
        'cotisations': cotisations,
        'membres': membres,
    }
    return render(request, 'cotisation.html', context)

def sanctions(request):
    membres = Membre.objects.get(user=request.user)
    sanctions = Sanction.objects.all(membres=membres)
    return render(request, 'sanction.html', {'sanctions': sanctions})

def remboursements(request):
    remboursements = Remboursement.objects.all()
    context = {
        'remboursements': remboursements
    }
    return render(request, 'remboursement.html', context)

def dons(request):
    dons = Don.objects.all()
    return render(request, 'don.html', {'dons': dons})

from django.db import transaction

@transaction.atomic
def ajouter_membre(request):
    if request.method == 'POST':
        form = MembreForm(request.POST)
        if form.is_valid():
            try:
                membre_instance = form.save(commit=False)
                
                # Créer l'utilisateur
                user = AuthUser(
                    username=membre_instance.login,
                    email=membre_instance.email,
                    is_superuser=membre_instance.is_admin,
                    is_staff=membre_instance.is_admin
                )
                user.set_unusable_password()
                user.save()
                
                # Lier et sauvegarder le membre
                membre_instance.user = user
                membre_instance.save()
                
                messages.success(request, "Membre ajouté avec succès.")
                return redirect('membres')
                
            except Exception as e:
                messages.error(request, f"Erreur lors de l'ajout : {str(e)}")
                print(f"DEBUG: {e}")  # Pour voir l'erreur dans la console
    else:
        form = MembreForm()
    
    return render(request, 'ajouter_membre.html', {'form': form})

def ajouter_tontine(request):
    if request.method == 'POST':
        form = TontinesForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('tontine')
    else:
        form = TontinesForm()
    return render(request, 'ajouter_tontine.html', {'form': form})

def ajouter_pret(request):
    if request.method == 'POST':
        form = PretForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('prets')
    else:
        form = PretForm()
    return render(request, 'ajouter_pret.html', {'form': form})

def modifier_informations(request):
    if request.method == 'POST':
        if 'modifier_tontine' in request.POST:
            form = TontineChoiceForm(request.POST)
            if form.is_valid():
                tontine = form.cleaned_data['tontine']
                request.session['demande_type'] = 'Tontine'
                request.session['demande_data'] = {
                    'id': tontine.idTontines,
                    'nom': getattr(tontine, 'nomTontines', 'N/A'),
                }
                return redirect('confirmation_demande')
        elif 'modifier_pret' in request.POST:
            form = PretForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Pret'
                request.session['demande_data'] = {
                    'idMembre_preteur': data.get('idMembre_preteur').idMembre if data.get('idMembre_preteur') else None,
                    'idMembre_avaliste': data.get('idMembre_avaliste').idMembre if data.get('idMembre_avaliste') else None,
                    'montant': str(data.get('montant')),
                    'pourcentage': str(data.get('pourcentage')),
                    'date_demande': str(data.get('date_demande')),
                }
                return redirect('confirmation_demande')
        elif 'modifier_remboursement' in request.POST:
            form = RemboursementForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Remboursement'
                request.session['demande_data'] = {
                    'idpret': data.get('idpret').idpret if data.get('idpret') else None,
                    'montant_rembourse': str(data.get('montant_rembourse')),
                    'date_remboursement': str(data.get('date_remboursement')),
                }
                return redirect('confirmation_demande')
        elif 'modifier_epargne' in request.POST:
            form = EpargneForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Epargne'
                request.session['demande_data'] = {
                    'montant': str(data.get('montant')),
                    'modeVersement': data.get('modeVersement'),
                    'couponVersement': data.get('couponVersement'),
                    'idMembre': data.get('idMembre').idMembre if data.get('idMembre') else None,
                    'idSeance': data.get('idSeance').idSeance if data.get('idSeance') else None,
                }
                return redirect('confirmation_demande')
        elif 'modifier_don' in request.POST:
            form = DonForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Don'
                request.session['demande_data'] = {
                    'nature_don': data.get('nature_don'),
                    'montant_don': str(data.get('montant_don')),
                    'date_don': str(data.get('date_don')),
                    'description_don': data.get('description_don'),
                    'idTontines': data.get('idTontines').idTontines if data.get('idTontines') else None,
                    'idMembre': data.get('idMembre').idTontines if data.get('idMembre') else None,
                }
                return redirect('confirmation_demande')
        elif 'modifier_aide' in request.POST:
            form = AideForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Aide'
                request.session['demande_data'] = {
                    'date': str(data.get('date')),
                    'motif_aide': data.get('motif_aide'),
                    'montantAide': str(data.get('montantAide')),
                    'nomBeneficiaire': data.get('nomBeneficiaire'),
                    'lienBeneficiareAvecMembre': data.get('lienBeneficiareAvecMembre'),
                    'type_aide': data.get('type_aide'),
                    'lieu': data.get('lieu'),
                    'idMembre': data.get('idMembre').idMembre if data.get('idMembre') else None,
                }
                return redirect('confirmation_demande')
        elif 'modifier_sanction' in request.POST:
            form = SanctionForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Sanction'
                request.session['demande_data'] = {
                    'dateSanction': str(data.get('dateSanction')),
                    'typeSanction': data.get('typeSanction'),
                    'montant': str(data.get('montant')),
                    'raison': data.get('raison'),
                    'idMembre': data.get('idMembre').idMembre if data.get('idMembre') else None,
                }
                return redirect('confirmation_demande')
        elif 'modifier_versementsol' in request.POST:
            form = VersementsolForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Versementsol'
                request.session['demande_data'] = {
                    'montant': str(data.get('montant')),
                    'modeVersement': data.get('modeVersement'),
                    'couponVersement': data.get('couponVersement'),
                    'idMembre': data.get('idMembre').idMembre if data.get('idMembre') else None,
                    'idSeance': data.get('idSeance').idSeance if data.get('idSeance') else None,
                }
                return redirect('confirmation_demande')
        elif 'modifier_versementcotis' in request.POST:
            form = VersementcotisForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Versementcotis'
                request.session['demande_data'] = {
                    'montant': str(data.get('montant')),
                    'modeVersement': data.get('modeVersement'),
                    'couponVersement': data.get('couponVersement'),
                    'codeCotisation': data.get('codeCotisation'),
                    'idMembre': data.get('idMembre').idMembre if data.get('idMembre') else None,
                    'idSeance': data.get('idSeance').idSeance if data.get('idSeance') else None,
                }
                return redirect('confirmation_demande')
        elif 'modifier_cotisation' in request.POST:
            form = CotisationForm(request.POST)
            if form.is_valid():
                data = form.cleaned_data
                request.session['demande_type'] = 'Cotisation'
                request.session['demande_data'] = {
                    'codeCotisation': data.get('codeCotisation'),
                    'libelle': data.get('libelle'),
                    'nbPartMax': data.get('nbPartMax'),
                    'montant': str(data.get('montant')),
                    'idMembre': data.get('idMembre').idMembre if data.get('idMembre') else None,
                    'tontine': data.get('tontine').idTontines if data.get('tontine') else None,
                    'penaliteDefaillanceBenef': str(data.get('penaliteDefaillanceBenef')),
                    'penaliteDefaillanceNonBenef': str(data.get('penaliteDefaillanceNonBenef')),
                    'miseAPrix': str(data.get('miseAPrix')),
                }
                return redirect('confirmation_demande')
        else:
            return redirect('modifier_informations')
        forms = {
            'tontine_form': TontineChoiceForm(request.POST),
            'pret_form': PretForm(request.POST),
            'remboursement_form': RemboursementForm(request.POST),
            'epargne_form': EpargneForm(request.POST),
            'don_form': DonForm(request.POST),
            'aide_form': AideForm(request.POST),
            'sanction_form': SanctionForm(request.POST),
            'versementsol_form': VersementsolForm(request.POST),
            'versementcotis_form': VersementcotisForm(request.POST),
            'cotisation_form': CotisationForm(request.POST),
        }
        return render(request, 'modifier_informations.html', {'forms': forms})
    else:
        forms = {
            'tontine_form': TontineChoiceForm(),
            'pret_form': PretForm(),
            'remboursement_form': RemboursementForm(),
            'epargne_form': EpargneForm(),
            'don_form': DonForm(),
            'aide_form': AideForm(),
            'sanction_form': SanctionForm(),
            'versementsol_form': VersementsolForm(),
            'versementcotis_form': VersementcotisForm(),
            'cotisation_form': CotisationForm(),
        }
        return render(request, 'modifier_informations.html', {'forms': forms})

def confirmation_demande(request):
    if request.method == 'POST':
        if 'confirmer' in request.POST:
            demande_type = request.session.get('demande_type')
            demande_data = request.session.get('demande_data')
            if demande_type and demande_data:
                details_str = json.dumps(demande_data, indent=2, default=str)
                Notification.objects.create(
                    utilisateur=request.user,
                    type_modification=demande_type,
                    details=details_str,
                    statut='en_attente',
                    date_envoi=timezone.now(),
                )
                request.session.pop('demande_type', None)
                request.session.pop('demande_data', None)
                return redirect('notification_succes')
        elif 'annuler' in request.POST:
            return redirect('modifier_informations')
        return redirect('modifier_informations')
    else:
        demande_type = request.session.get('demande_type')
        demande_data = request.session.get('demande_data')
        return render(request, 'confirmation_demande.html', {
            'demande_type': demande_type,
            'demande_data': demande_data,
        })

def notification_succes(request):
    return render(request, 'notification_succes.html')

def modifier_personnelles(request):
    if request.method == 'POST':
        nouveau_message = request.POST.get('message')
        Notification.objects.create(
            membre=request.user,
            super_utilisateur=...,
            message=nouveau_message
        )
        messages.success(request, "Votre demande a été envoyée.")
        return redirect('tableau_de_bord')
    return render(request, 'modifier_personnelles.html')

def ajouter_don(request):
    if request.method == 'POST':
        form = DonForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('dons')
    else:
        form = DonForm()
    return render(request, 'ajouter_don.html', {'form': form})

def ajouter_sanction(request):
    if request.method == 'POST':
        form = SanctionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('sanctions')
    else:
        form =SanctionForm()
    return render(request, 'ajouter_sanction.html', {'form': form})

def ajouter_aide(request):
    if request.method == 'POST':
        form = AideForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('aides')
    else:
        form = AideForm()
    return render(request, 'ajouter_aide.html', {'form': form})

def ajouter_remboursement(request):
    if request.method == 'POST':
        form = RemboursementForm(request.POST)
        if form.is_valid():
            remboursement = form.save(commit=False)
            remboursement.save()
            return redirect('prets')
    else:
        form = RemboursementForm()
    prets = Pret.objects.all()
    return render(request, 'ajouter_remboursement.html', {'form': form, 'prets': prets})

def ajouter_versementsol(request):
    if request.method == 'POST':
        form = VersementsolForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('versementsols')
    else:
        form = VersementsolForm()
    return render(request, 'ajouter_versementsol.html', {'form': form})

def ajouter_versementcotisa(request):
    if request.method == 'POST':
        form = VersementcotisForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('versementcotisa')
    else:
        form = VersementcotisForm()
    return render(request, 'ajouter_versementcotisa.html', {'form': form})

def ajouter_epargne(request):
    if request.method == 'POST':
        form = EpargneForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('epargnes')
    else:
        form = EpargneForm()
    return render(request, 'ajouter_epargne.html', {'form': form})

def ajouter_cotisation(request):
    if request.method == 'POST':
        form = CotisationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('cotisations')
    else:
        form = CotisationForm()
    return render(request, 'ajouter_cotisation.html', {'form': form})

def supprimer_membre(request, idMembre):
    # Vérifier si l'utilisateur connecté est un superutilisateur
    if not request.user.is_superuser:
        messages.error(request, "Vous n'avez pas l'autorisation de supprimer un membre.")
        return redirect('membres')
    
    # Récupérer le membre à supprimer
    membres = get_object_or_404(Membre, pk=idMembre)
    
    # Empêcher un membre de se supprimer lui-même
    if request.user == membres.user:
        messages.error(request, "Vous ne pouvez pas supprimer votre propre compte.")
        return redirect('membres')
    
    if request.method == 'POST':
        # Désactiver le membre
        membres.actif = 0
        membres.save()
        
        # Supprimer les cotisations associées
        Cotisation.objects.filter(idmembre=membres).delete()
        
        # Supprimer l'utilisateur associé
        # if membres.user:
            # membres.user_id.delete()
        
        messages.success(request, f"Le membre {membres.nom} a été supprimé avec succès.")
        return redirect('membres')
    
    return render(request, 'supprimer_membre.html', {'membres': membres})

def supprimer_tontine(request, idTontines):
    tontine = get_object_or_404(Tontines, idTontines=idTontines)
    if request.method == "POST":
        tontine.delete()
        messages.success(request, "Tontine supprimée avec succès.")
        return redirect('tontine')
    return render(request, 'supprimer_tontine.html', {'tontine': tontine})

def supprimer_aide(request, numAide):
    aides = get_object_or_404(Aide, numAide = numAide)
    if request.method == "POST":
        aides.delete()
        messages.success(request, "Tontine supprimée avec succès.")
        return redirect('aides')
    return render(request, 'supprimer_aide.html', {'aides': aides})

def supprimer_cotisation(request, codeCotisation ):
    cotisations = get_object_or_404(Cotisation, codecotisation =codeCotisation ) 
    if request.method == "POST":
        cotisations.delete()
        messages.success(request, "Cotisation supprimée avec succès.")
        return redirect('cotisations')
    return render(request, 'supprimer_cotisation.html', {'cotisations': cotisations})

def supprimer_epargne(request, idEpargne):
    epargnes = get_object_or_404(Epargne, idepargne=idEpargne)
    if request.method == "POST":
        epargnes.delete()
        messages.success(request, "Epargne supprimée avec succès.")
        return redirect('epargnes')
    return render(request, 'supprimer_epargne.html', {'epargnes': epargnes})

def supprimer_remboursement(request, idRembo):
    remboursements = get_object_or_404(Remboursement, idrembo=idRembo)
    if request.method == "POST":
        remboursements.delete()
        messages.success(request, "Remboursement supprimé avec succès.")
        return redirect('remboursements')
    return render(request, 'supprimer_remboursement.html', {'remboursements': remboursements})

def supprimer_sanction(request, idSanction):
    sanctions = get_object_or_404(Sanction, idSanction=idSanction)
    if request.method == "POST":
        sanctions.delete()
        messages.success(request, "Sanction supprimée avec succès.")
        return redirect('sanctions')
    return render(request, 'supprimer_sanction.html', {'sanctions': sanctions})

def supprimer_versementcotis(request, idVersCotis):
    versementcotisa = get_object_or_404(Versementcotis, idVersCotis=idVersCotis)
    if request.method == "POST":
        versementcotisa.delete()
        messages.success(request, "Versement de cotisation supprimée avec succès.")
        return redirect('versementcotisa')
    return render(request, 'supprimer_versementcotis.html', {'versementcotisa': versementcotisa})

def supprimer_versementsol(request, idVersSol):
    versementsols = get_object_or_404(Versementsol, idVersSol=idVersSol)
    if request.method == "POST":
        versementsols.delete()
        messages.success(request, "Remboursement supprimé avec succès.")
        return redirect('versementsols')
    return render(request, 'supprimer_versementsol.html', {'versementsols': versementsols})

def supprimer_don(request, iddon):
    dons = get_object_or_404(Don, iddon=iddon)
    if request.method == "POST":
        dons.delete()
        messages.success(request, "Don supprimé avec succès.")
        return redirect('dons')
    return render(request, 'supprimer_don.html', {'dons': dons})

def supprimer_pret(request, idpret):
    prets = get_object_or_404(Pret,idpret=idpret)
    if request.method == "POST":
        prets.delete()
        messages.success(request, "Pret supprimé avec succès.")
        return redirect('prets')
    return render(request, 'supprimer_pret.html', {'prets': prets})

def modifier_membre(request, idMembre):
    membre_instance = get_object_or_404(Membre, idmembre=idMembre)
    if request.method == 'POST':
        form = MembreForm(request.POST, instance=membre_instance)
        if form.is_valid():
            form.save()
            return redirect('membres')
    else:
        form = MembreForm(instance=membre_instance)
    return render(request, 'modifier_membre.html', {'form': form})

def modifier_tontine(request, idTontines):
    tontine = get_object_or_404(Tontines, idtontines=idTontines)
    if request.method == 'POST':
        form = TontinesForm(request.POST, instance=tontine)
        if form.is_valid():
            form.save()
            return redirect('tontine')
    else:
        form = TontinesForm(instance=tontine)
    return render(request, 'modifier_tontine.html', {'form': form})

def modifier_aide(request, numAide):
    aides = get_object_or_404(Aide, numAide=numAide)
    if request.method == 'POST':
        form = AideForm(request.POST, instance=aides)
        if form.is_valid():
            form.save()
            return redirect('aides')
    else:
        form = AideForm(instance=aides)
    return render(request, 'modifier_aide.html', {'form': form})

def modifier_sanction(request, idSanction):
    sanctions = get_object_or_404(Sanction, idSanction=idSanction)
    if request.method == 'POST':
        form = SanctionForm(request.POST, instance=sanctions)
        if form.is_valid():
            form.save()
            return redirect('sanctions')
    else:
        form = SanctionForm(instance=sanctions)
    return render(request, 'modifier_sanction.html', {'form': form})

def modifier_remboursement(request, idRembo):
    remboursements = get_object_or_404(Remboursement, idrembo=idRembo)
    if request.method == 'POST':
        form = RemboursementForm(request.POST, instance=remboursements)
        if form.is_valid():
            form.save()
            return redirect('remboursements')
    else:
        form = RemboursementForm(instance=remboursements)
    return render(request, 'modifier_remboursement.html', {'form': form})

def modifier_epargne(request, idEpargne):
    epargnes = get_object_or_404(Epargne, idepargne = idEpargne)
    if request.method == 'POST':
        form = EpargneForm(request.POST, instance=epargnes)
        if form.is_valid():
            form.save()
            return redirect('epargnes')
    else:
        form = EpargneForm(instance=epargnes)
    return render(request, 'modifier_epargne.html', {'form': form})

def modifier_pret(request, idpret):
    prets = get_object_or_404(Pret, idpret = idpret)
    if request.method == 'POST':
        form = PretForm(request.POST, instance=prets)
        if form.is_valid():
            form.save()
            return redirect('prets')
    else:
        form = PretForm(instance=prets)
    return render(request, 'modifier_pret.html', {'form': form})

def modifier_versementcotis(request, idVersCotis):
    versementcotisa = get_object_or_404(Versementcotis, idVersCotis = idVersCotis)
    if request.method == 'POST':
        form = VersementcotisForm(request.POST, instance=versementcotisa )
        if form.is_valid():
            form.save()
            return redirect('versementcotisa')
    else:
        form = VersementcotisForm(instance=versementcotisa )
    return render(request, 'modifier_versementcotis.html', {'form': form})

def modifier_versementsol(request, idVersSol):
    versementsols = get_object_or_404(Versementsol, idVersSol = idVersSol)
    if request.method == 'POST':
        form =VersementsolForm(request.POST, instance=versementsols)
        if form.is_valid():
            form.save()
            return redirect('versementsols')
    else:
        form = VersementsolForm(instance=versementsols)
    return render(request, 'modifier_versementsol.html', {'form': form})

def modifier_cotisation(request, codeCotisation):
    cotisations = get_object_or_404(Cotisation, codecotisation = codeCotisation)
    if request.method == 'POST':
        form =CotisationForm(request.POST, instance=cotisations)
        if form.is_valid():
            form.save()
            return redirect('cotisations')
    else:
        form = CotisationForm(instance=cotisations)
    return render(request, 'modifier_cotisation.html', {'form': form})

def modifier_don(request, iddon):
    dons = get_object_or_404(Don, iddon = iddon)
    if request.method == 'POST':
        form =DonForm(request.POST, instance=dons)
        if form.is_valid():
            form.save()
            return redirect('dons')
    else:
        form = DonForm(instance=dons)
    return render(request, 'modifier_don.html', {'form': form})

def afficher_prets(request, idMembre):
    membre_instance = get_object_or_404(Membre, id=idMembre)
    prets_avaliste = membre_instance.prets_en_avaliste.all()
    prets_preteur = membre_instance.prets_en_preteur.all()
    return render(request, 'afficher_prets.html', {
        'membre': membre_instance,
        'prets_avaliste': prets_avaliste,
        'prets_preteur': prets_preteur,
    })
