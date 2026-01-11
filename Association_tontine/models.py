# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = False` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Aide(models.Model):
    numaide = models.AutoField(db_column='numAide', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    date = models.DateField(blank=True, null=True)
    motif_aide = models.CharField(blank=True, null=True)
    montantaide = models.DecimalField(db_column='montantAide', max_digits=10, decimal_places=5)  # Field name made lowercase. max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    nombeneficiaire = models.CharField(db_column='nomBeneficiaire')  # Field name made lowercase.
    lienbeneficiareavecmembre = models.CharField(db_column='lienBeneficiareAvecMembre')  # Field name made lowercase.
    type_aide = models.CharField(blank=True, null=True)
    lieu = models.CharField(blank=True, null=True)
    idmembre = models.ForeignKey('Membre', models.DO_NOTHING, db_column='idMembre')  # Field name made lowercase.

    class Meta:
        managed = False
        db_table = 'aide'


class AssociationTontineDemandemodification(models.Model):
    type_demande = models.CharField()
    donnees = models.TextField()
    statut = models.CharField()
    date_creation = models.DateTimeField()
    utilisateur = models.ForeignKey('AuthUser', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'association_tontine_demandemodification'


class AssociationTontineNotification(models.Model):
    tontine = models.ForeignKey('Tontines', models.DO_NOTHING, blank=True, null=True)
    notification = models.ForeignKey('Notification', models.DO_NOTHING, blank=True, null=True)
    created_at = models.TextField(blank=True, null=True)  # This field type is a guess.
    updated_at = models.TextField(blank=True, null=True)  # This field type is a guess.
    utilisateur_id = models.IntegerField()
    type_modification = models.CharField(blank=True, null=True)
    details = models.TextField(blank=True, null=True)
    statut = models.CharField(blank=True, null=True)
    date_envoi = models.DateTimeField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'association_tontine_notification'


class AuthGroup(models.Model):
    name = models.CharField(unique=True)

    class Meta:
        managed = False
        db_table = 'auth_group'


class AuthGroupPermissions(models.Model):
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)
    permission = models.ForeignKey('AuthPermission', models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_group_permissions'


class AuthPermission(models.Model):
    name = models.CharField()
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING)
    codename = models.CharField()

    class Meta:
        managed = False
        db_table = 'auth_permission'


class AuthUser(models.Model):
    password = models.CharField()
    last_login = models.DateTimeField(blank=True, null=True)
    is_superuser = models.BooleanField()
    username = models.CharField(unique=True)
    first_name = models.CharField()
    last_name = models.CharField()
    email = models.CharField()
    is_staff = models.BooleanField()
    is_active = models.BooleanField()
    date_joined = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'auth_user'


class AuthUserGroups(models.Model):
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    group = models.ForeignKey(AuthGroup, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_groups'


class AuthUserUserPermissions(models.Model):
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)
    permission = models.ForeignKey(AuthPermission, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'auth_user_user_permissions'


class Cotisation(models.Model):
    codecotisation = models.AutoField(db_column='codeCotisation', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    libelle = models.CharField()
    nbpartmax = models.IntegerField(db_column='nbPartMax', blank=True, null=True)  # Field name made lowercase.
    penalitedefaillancebenef = models.DecimalField(db_column='penaliteDefaillanceBenef', max_digits=10, decimal_places=5, blank=True, null=True)  # Field name made lowercase. max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    penalitedefaillancenonbenef = models.DecimalField(db_column='penaliteDefaillanceNonBenef', max_digits=10, decimal_places=5, blank=True, null=True)  # Field name made lowercase. max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    miseaprix = models.DecimalField(db_column='miseAPrix', max_digits=10, decimal_places=5)  # Field name made lowercase. max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    idmembre = models.ForeignKey('Membre', models.DO_NOTHING, db_column='idMembre')  # Field name made lowercase.
    tontines = models.ForeignKey('Tontines', models.DO_NOTHING, db_column='tontines')
    montant = models.DecimalField(max_digits=10, decimal_places=5)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    utilisateur_id = models.BigIntegerField()
    date_paiement = models.DateTimeField(blank=True, null=True)
    est_valide = models.BooleanField()

    class Meta:
        managed = False
        db_table = 'cotisation'


class DjangoAdminLog(models.Model):
    action_time = models.DateTimeField()
    object_id = models.TextField(blank=True, null=True)
    object_repr = models.CharField()
    action_flag = models.SmallIntegerField()
    change_message = models.TextField()
    content_type = models.ForeignKey('DjangoContentType', models.DO_NOTHING, blank=True, null=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING)

    class Meta:
        managed = False
        db_table = 'django_admin_log'


class DjangoContentType(models.Model):
    app_label = models.CharField()
    model = models.CharField()

    class Meta:
        managed = False
        db_table = 'django_content_type'


class DjangoMigrations(models.Model):
    app = models.CharField()
    name = models.CharField()
    applied = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_migrations'


class DjangoSession(models.Model):
    session_key = models.CharField(primary_key=True, blank=True, null=False)
    session_data = models.TextField()
    expire_date = models.DateTimeField()

    class Meta:
        managed = False
        db_table = 'django_session'


class Don(models.Model):
    iddon = models.AutoField(primary_key=True, blank=True, null=False)
    nature_don = models.CharField()
    date_don = models.DateField()
    montant_don = models.DecimalField(max_digits=20, decimal_places=5)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    description_don = models.CharField()
    idmembre = models.ForeignKey('Membre', models.DO_NOTHING, db_column='idMembre')  # Field name made lowercase.
    idtontines = models.ForeignKey('Tontines', models.DO_NOTHING, db_column='idTontines')  # Field name made lowercase.
    utilisateur_id = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'don'


class Epargne(models.Model):
    idepargne = models.AutoField(db_column='idEpargne', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    montant = models.DecimalField(max_digits=10, decimal_places=5)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    modeversement = models.CharField(db_column='modeVersement')  # Field name made lowercase.
    couponversement = models.CharField(db_column='couponVersement', unique=True, blank=True, null=True)  # Field name made lowercase.
    idseance = models.BigIntegerField(db_column='idSeance')  # Field name made lowercase.
    idmembre = models.ForeignKey('Membre', models.DO_NOTHING, db_column='idMembre')  # Field name made lowercase.
    utilisateur_id = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'epargne'


class Membre(models.Model):
    idmembre = models.AutoField(db_column='idMembre', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    nom = models.CharField(blank=True, null=True)
    prenom = models.CharField(blank=True, null=True)
    anneenais = models.SmallIntegerField(db_column='anneeNais', blank=True, null=True)  # Field name made lowercase.
    anneeentree = models.SmallIntegerField(db_column='anneeEntree', blank=True, null=True)  # Field name made lowercase.
    login = models.CharField(unique=True)
    sexe = models.CharField()
    telephone1 = models.CharField(blank=True, null=True)
    telephone2 = models.CharField(blank=True, null=True)
    actif = models.IntegerField(blank=True, null=True)
    photo = models.CharField(blank=True, null=True)
    user = models.ForeignKey(AuthUser, models.DO_NOTHING, blank=True, null=True)
    is_admin = models.BooleanField()
    engagement = models.CharField()
    email = models.CharField(blank=True, null=True)
    tontine = models.ForeignKey('Tontines', models.DO_NOTHING, blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'membre'


class Notification(models.Model):
    utilisateur = models.ForeignKey(AuthUser, models.DO_NOTHING, blank=True, null=False)
    super_utilisateur = models.ForeignKey(AuthUser, models.DO_NOTHING, related_name='notification_super_utilisateur_set', blank=True, null=True)
    statut = models.CharField(blank=True, null=True)
    date_envoi = models.DateTimeField()
    details = models.TextField(blank=True, null=True)
    type_modification = models.CharField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'notification'


class Pret(models.Model):
    idpret = models.AutoField(primary_key=True, blank=True, null=False)
    observations = models.TextField(blank=True, null=True)
    pourcentage = models.DecimalField(max_digits=20, decimal_places=5)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    idseance = models.BigIntegerField(db_column='idSeance', blank=True, null=True)  # Field name made lowercase.
    idseance_1 = models.BigIntegerField(db_column='idSeance_1', blank=True, null=True)  # Field name made lowercase.
    idmembre_avaliste = models.ForeignKey(Membre, models.DO_NOTHING, db_column='idMembre_avaliste_id')  # Field name made lowercase.
    idmembre_preteur = models.ForeignKey(Membre, models.DO_NOTHING, db_column='idMembre_preteur_id', related_name='pret_idmembre_preteur_set')  # Field name made lowercase.
    montant = models.DecimalField(max_digits=20, decimal_places=5, blank=True, null=True)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    statut = models.CharField(blank=True, null=True)
    date_demande = models.DateTimeField(blank=True, null=True)
    est_rembourse = models.IntegerField(blank=True, null=True)
    utilisateur = models.ForeignKey(AuthUser, models.DO_NOTHING, blank=True, null=True)
    cni_avaliste = models.CharField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'pret'


class Remboursement(models.Model):
    idrembo = models.AutoField(db_column='idRembo', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    montant_rembourse = models.DecimalField(max_digits=20, decimal_places=5, blank=True, null=True)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    idpret = models.ForeignKey(Pret, models.DO_NOTHING, db_column='idpret')
    idmembre = models.ForeignKey(Membre, models.DO_NOTHING, db_column='idMembre', blank=True, null=True)  # Field name made lowercase.
    date_remboursement = models.DateTimeField(blank=True, null=True)
    idseance = models.IntegerField(db_column='idSeance', blank=True, null=True)  # Field name made lowercase.
    utilisateur_id = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'remboursement'


class Sanction(models.Model):
    idsanction = models.AutoField(db_column='idSanction', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    datesanction = models.DateField(db_column='dateSanction')  # Field name made lowercase.
    typesanction = models.CharField(db_column='typeSanction')  # Field name made lowercase.
    montant = models.DecimalField(max_digits=10, decimal_places=5, blank=True, null=True)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    raison = models.TextField()
    idmembre = models.ForeignKey(Membre, models.DO_NOTHING, db_column='idMembre')  # Field name made lowercase.
    utilisateur_id = models.BigIntegerField()

    class Meta:
        managed = False
        db_table = 'sanction'


class Tontines(models.Model):
    idtontines = models.AutoField(db_column='idTontines', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    nomtontines = models.CharField(db_column='nomTontines')  # Field name made lowercase.
    montanttontine = models.DecimalField(
        db_column='montantTontine', 
        max_digits=20,    # Permet des montants jusqu'à des centaines de milliards
        decimal_places=2, # Standard pour la monnaie
        default=0.00
    )
    datecreation = models.DateField(db_column='dateCreation', blank=True, null=True)  # Field name made lowercase.
    type_tontine = models.CharField(blank=True, null=True)
    montant_obligatoire = models.DecimalField(
        max_digits=15, 
        decimal_places=2, 
        blank=True, 
        null=True
    )
    membres = models.IntegerField(blank=True, null=True)
    libelle = models.CharField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tontines'


class TontinesMembres(models.Model):
    tontines_id = models.IntegerField()
    membres = models.ForeignKey(Membre, models.DO_NOTHING)
    date_adhesion = models.DateField(blank=True, null=True)
    numero_adhesion = models.IntegerField()
    date_entree = models.DateField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = 'tontines_membres'


class Versementcotis(models.Model):
    idverscotis = models.AutoField(db_column='idVersCotis', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    montant = models.DecimalField(max_digits=10, decimal_places=5)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    modeversement = models.CharField(db_column='modeVersement')  # Field name made lowercase.
    couponversement = models.CharField(db_column='couponVersement', unique=True, blank=True, null=True)  # Field name made lowercase.
    idseance = models.BigIntegerField(db_column='idSeance')  # Field name made lowercase.
    codecotisation = models.ForeignKey(Cotisation, models.DO_NOTHING, db_column='codeCotisation')  # Field name made lowercase.
    idmembre = models.ForeignKey(Membre, models.DO_NOTHING, db_column='idMembre')  # Field name made lowercase.
    utilisateur_id = models.BigIntegerField()

    class Meta:
        managed = False
        db_table = 'versementcotis'


class Versementsol(models.Model):
    idverssol = models.AutoField(db_column='idVersSol', primary_key=True, blank=True, null=False)  # Field name made lowercase.
    montant = models.DecimalField(max_digits=10, decimal_places=5)  # max_digits and decimal_places have been guessed, as this database handles decimal fields as float
    modeversement = models.CharField(db_column='modeVersement')  # Field name made lowercase.
    couponversement = models.CharField(db_column='couponVersement', unique=True, blank=True, null=True)  # Field name made lowercase.
    idseance = models.BigIntegerField(db_column='idSeance')  # Field name made lowercase.
    idmembre = models.ForeignKey(Membre, models.DO_NOTHING, db_column='idMembre')  # Field name made lowercase.
    utilisateur_id = models.BigIntegerField()

    class Meta:
        managed = False
        db_table = 'versementsol'
