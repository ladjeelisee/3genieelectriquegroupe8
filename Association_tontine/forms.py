from django import forms
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.contrib.auth.hashers import make_password
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.hashers import check_password
from django.contrib.auth.forms import AuthenticationForm

from .models import Membre, Tontines, Pret, Cotisation, Epargne, Versementsol, Versementcotis, Sanction, Aide, Remboursement, Don, Notification

class CustomAuthenticationForm(forms.Form):
    login = forms.CharField(required=True)
    password = forms.CharField(widget=forms.PasswordInput, required=True)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)  # Appel correct du constructeur parent

    def clean(self):
        login = self.cleaned_data.get('login')
        password = self.cleaned_data.get('password')

        if not login or not password:
            raise forms.ValidationError("Veuillez entrer un nom d'utilisateur et un mot de passe.")

        try:
            user = membre.objects.get(login=login)
            if not check_password(password, user.password):  # Vérification du mot de passe haché
                raise forms.ValidationError("Nom d'utilisateur ou mot de passe incorrect.")
        except membre.DoesNotExist:
            raise forms.ValidationError("Nom d'utilisateur ou mot de passe incorrect.")

        return self.cleaned_data


class PasswordRegistrationForm(forms.Form):
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Mot de passe'}),
        label='Mot de passe',
        min_length=6
    )
    password_confirm = forms.CharField(
        widget=forms.PasswordInput(attrs={'placeholder': 'Confirmer mot de passe'}),
        label='Confirmer mot de passe',
        min_length=6
    )

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        password_confirm = cleaned_data.get("password_confirm")

        if password and password_confirm and password != password_confirm:
            raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        return cleaned_data


class LoginForm(forms.Form):
    username = forms.CharField(label='Nom d\'utilisateur', max_length=50)
    password = forms.CharField(label='Mot de passe', widget=forms.PasswordInput)

class UserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = User
        fields = ['username','email','password']

class NotificationForm(forms.ModelForm):

    
    class Meta:
        model = Notification
        fields = ['details','statut']        

class TontineChoiceForm(forms.Form):
    tontine = forms.ModelChoiceField(
        queryset=Tontines.objects.exclude(type_tontine='S'),
        label="Choisissez votre Tontine",
        empty_label="Sélectionnez une tontine",
        required=True
    )
    details = forms.CharField(
        widget=forms.Textarea(attrs={
            'placeholder': 'Expliquez les raisons de votre demande',
            'rows': 4,  # Ajustez la taille du champ de texte
            'class': 'form-control'  # Ajoutez des classes CSS pour le style
        }),
        label="Détails",
        required=True  # Assurez-vous que le champ est requis
    )
    #type_modification = forms.CharField(
   #     widget=forms.HiddenInput(),
  #      initial='modification_tontine'
   # )

    def clean_details(self):
        details = self.cleaned_data.get('details')
        if not details:
            raise forms.ValidationError("Ce champ est requis.")
        return details

class MembreForm(forms.ModelForm):
    class Meta:
        model = Membre
        fields = ['nom', 'prenom', 'login', 'anneenais', 'anneeentree', 'sexe',
                  'engagement', 'telephone1', 'telephone2', 'email',
                  'actif', 'photo', 'is_admin']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'login': 'Identifiant',
            'anneeNais': 'Année de naissance',
            'anneeEntree': 'Année d’entrée',
            'sexe': 'Sexe',
            'engagement': 'Engagement',
            'telephone1': 'Téléphone principal',
            'telephone2': 'Téléphone secondaire',
            'email': 'Adresse email',
            'actif': 'Actif',
            'photo': 'Photo',
            'is_admin': 'Administrateur',
        }
        widgets = {
            'anneeNais': forms.NumberInput(attrs={'placeholder': 'Ex: 1990'}),
            'anneeEntree': forms.NumberInput(attrs={'placeholder': 'Ex: 2021'}),
            'email': forms.EmailInput(attrs={'placeholder': 'exemple@email.com'}),
        }

class TontinesForm(forms.ModelForm):
    class Meta:
        model = Tontines    
        fields = ['nomtontines', 'montanttontine', 'datecreation', 'type_tontine']
        labels = {
            'nomTontines': 'Nom de la Tontine',
            'montantTontine': 'Montant',
            'Datecreation': 'Date de création',
            'type_tontine': 'Type de Tontine',
        }
        widgets = {
            'Datecreation': forms.DateInput(attrs={'type': 'date'}),
        }

        

class PretForm(forms.ModelForm):
    class Meta:
        model = Pret
        fields = ['idmembre_preteur', 'idmembre_avaliste', 'montant', 'pourcentage', 'date_demande','cni_avaliste']
        labels = {
            'idMembre_preteur': 'Membre Prêteur',
            'idMembre_avaliste': 'Membre Avaliste',
            'montant': 'Montant du prêt',
            'pourcentage': 'Taux d\'intérêt (%)',
            'date_demande': 'Date de la demande',
            'cni_avaliste':"Photocophie de la CNI de l'avaliste"
        }
        widgets = {
            'date_demande': forms.DateInput(attrs={'type': 'date'}),
            'avaliste': forms.Select(attrs={'class': 'form-control'}),
            'cni_avaliste': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }

    def clean_montant(self):
        montant = self.cleaned_data.get('montant')
        if montant and montant <= 0:
            raise forms.ValidationError("Le montant doit être supérieur à 0.")
        return montant


class DonForm(forms.ModelForm):
    class Meta:
        model = Don
        fields = ['nature_don', 'montant_don', 'date_don', 'description_don', 'idtontines', 'idmembre']
        labels = {
            'nature_don': 'Nature du don',
            'montant_don': 'Montant',
            'date_don': 'Date',
            'description_don': 'Description',
            'idTontines': 'Tontine liée',
            'idMembre': 'Membre donateur',
        }
        widgets = {
            'date_don': forms.DateInput(attrs={'type': 'date'}),
            'description_don': forms.Textarea(attrs={'rows': 2}),
        }
class AideForm(forms.ModelForm):
    class Meta:
        model = Aide
        fields = ['date', 'motif_aide', 'montantaide', 'nombeneficiaire', 'lienbeneficiareavecmembre', 'type_aide', 'lieu', 'idmembre']
        labels = {
            'date': 'Date',
            'motif_aide': 'Motif',
            'montantAide': 'Montant de l’aide',
            'nomBeneficiaire': 'Nom du bénéficiaire',
            'lienBeneficiareAvecMembre': 'Lien avec le membre',
            'type_aide': 'Type d’aide',
            'lieu': 'Lieu',
            'idMembre': 'Membre demandeur',
        }
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date'}),
            'motif_aide': forms.Textarea(attrs={'rows': 2}),
        }

class SanctionForm(forms.ModelForm):
    class Meta:
        model = Sanction
        fields = ['datesanction', 'typesanction', 'montant', 'raison', 'idmembre']
        labels = {
            'dateSanction': 'Date de la sanction',
            'typeSanction': 'Type',
            'montant': 'Montant',
            'raison': 'Motif',
            'idMembre': 'Membre sanctionné',
        }
        widgets = {
            'dateSanction': forms.DateInput(attrs={'type': 'date'}),
            'raison': forms.Textarea(attrs={'rows': 2}),
        }

class RemboursementForm(forms.ModelForm):
    class Meta:
        model = Remboursement
        fields = ['idpret', 'montant_rembourse', 'date_remboursement']
        labels = {
            'idpret': 'Prêt concerné',
            'montant_rembourse': 'Montant remboursé',
            'date_remboursement': 'Date de remboursement',
        }
        widgets = {
            'date_remboursement': forms.DateInput(attrs={'type': 'date'}),
        }

class VersementsolForm(forms.ModelForm):
    class Meta:
        model = Versementsol
        fields = ['montant', 'modeversement', 'couponversement', 'idmembre', 'idseance']
        labels = {
            'montant': 'Montant',
            'modeVersement': 'Mode de versement',
            'couponVersement': 'Coupon',
            'idMembre': 'Membre',
            'idSeance': 'Séance',
        }
class VersementcotisForm(forms.ModelForm):
    class Meta:
        model = Versementcotis
        fields = ['montant', 'modeversement', 'couponversement', 'codecotisation', 'idmembre', 'idseance']
        labels = {
            'montant': 'Montant',
            'modeVersement': 'Mode de versement',
            'couponVersement': 'Coupon',
            'codeCotisation': 'Cotisation',
            'idMembre': 'Membre',
            'idSeance': 'Séance',
        }

from django.forms import TextInput, NumberInput, Select

class EpargneForm(forms.ModelForm):
    class Meta:
        model = Epargne
        fields = ['montant', 'modeversement', 'couponversement', 'idmembre', 'idseance']
        labels = {
            'montant': 'Montant',
            'modeVersement': 'Mode de versement',
            'couponVersement': 'Coupon',
            'idMembre': 'Membre',
            'idSeance': 'Séance',
        }
        widgets = {
            'montant': NumberInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 5000'}),
            'modeVersement': TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: catch ou Numerique'}),
            'couponVersement': TextInput(attrs={'class': 'form-control', 'placeholder': 'Coupon code'}),
            'idMembre': Select(attrs={'class': 'form-select'}),
            'idSeance': NumberInput(attrs={'class': 'form-control', 'placeholder': 'seance consideree'}),
        }


class CotisationForm(forms.ModelForm):
    class Meta:
        model = Cotisation
        fields = ['utilisateur_id','codecotisation', 'libelle', 'nbpartmax','montant', 'idmembre', 'tontines', 'penalitedefaillancebenef', 'penalitedefaillancenonbenef', 'miseaprix']
        labels = {
            'codeCotisation': 'Code',
            'libelle': 'Libellé',
            'nbPartMax': 'Nombre de parts max',
            'montant':'Montant de la cotisation',
            'idMembre': 'Membre',
            'tontine': 'Tontine associée',
            'penaliteDefaillanceBenef': 'Pénalité (bénéficiaire)',
            'penaliteDefaillanceNonBenef': 'Pénalité (non bénéficiaire)',
            'miseAPrix': 'Mise à prix',
        }
