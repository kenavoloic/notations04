from django.db import models
from django.core.exceptions import ValidationError
from django.core.validators import RegexValidator
from django.utils import timezone
from django.contrib.auth.models import Group, User
from django.urls import reverse

class Societe(models.Model):
    socid = models.PositiveIntegerField(unique=True)
    socactif = models.BooleanField(default=True, verbose_name="Société active")
    soccode = models.CharField(max_length=255, verbose_name="Code société")
    socnom = models.CharField(max_length=255, verbose_name="Nom société")
    soccp = models.CharField(max_length=5, verbose_name="Code postal")
    socvillib1 = models.CharField(max_length=255, verbose_name="Ville")

    @property
    def nom(self):
        return self.socnom

    def __str__(self):
        return self.socnom

    def clean(self):
        if self.socnom:
            self.socnom = self.socnom.strip()
        if not self.socnom:
            raise ValidationError({'socnom': "Un nom de société est requis."})

    class Meta:
        verbose_name = "Société"
        verbose_name_plural = "Sociétés"
        ordering = ['socnom']
        indexes = [models.Index(fields=['socnom']),]

class Service(models.Model):
    nom = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.nom

    def clean(self):
        if self.nom:
            self.nom = self.nom.strip()
        if not self.nom:
            raise ValidationError({'nom': "Un nom de service est requis."})
        
    class Meta:
        verbose_name = "Service"
        verbose_name_plural = "Services"
        ordering = ['nom']
        indexes = [models.Index(fields=['nom']),]
        
class Conducteur(models.Model):
    salid = models.PositiveIntegerField(unique=True)
    salnom = models.CharField(max_length=255, verbose_name="Nom de famille")
    salnom2 = models.CharField(max_length=255, verbose_name="Prénom")
    salsocid = models.ForeignKey(Societe, to_field='socid', on_delete=models.CASCADE, verbose_name="Société")
    salactif = models.BooleanField(default=True, verbose_name="Conducteur actif")
    interim_p = models.BooleanField(default=False, verbose_name="Intérim")

    @property
    def nom(self):
        return self.salnom
    
    @property
    def prenom(self):
        return self.salnom2

    def __str__(self):
        return f"{self.salnom2} {self.salnom}"

    @property
    def nom_complet(self):
        return f"{self.salnom2} {self.salnom}"

    def clean(self):
        if self.salnom:
            self.salnom = self.salnom.strip()
        if self.salnom2:
            self.salnom2 = self.salnom2.strip()
        if not self.salnom:
            raise ValidationError({'salnom': "Un nom de famille est requis."})
        if not self.salnom2:
            raise ValidationError({'salnom2': "Un prénom est requis."})

    class Meta:
        verbose_name = "Conducteur"
        verbose_name_plural = "Conducteurs"
        ordering = ['salnom', 'salnom2']

class Notateur(models.Model):
    nom = models.CharField(max_length=255)
    prenom = models.CharField(max_length=255)
    service = models.ForeignKey(Service, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.prenom} {self.nom}"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    def clean(self):
        if self.nom:
            self.nom = self.nom.strip()
        if self.prenom:
            self.prenom = self.prenom.strip()
        if not self.nom:
            raise ValidationError({'nom': "Un nom est requis."})
        if not self.prenom:
            raise ValidationError({'prenom': "Un prénom est requis."})

    class Meta:
        verbose_name = "Notateur"
        verbose_name_plural = "Notateurs"
        ordering = ['nom', 'prenom']

class CritereNotation(models.Model):
    nom = models.CharField(max_length=255)
    valeur_mini = models.PositiveIntegerField()
    valeur_maxi = models.PositiveIntegerField()
    actif = models.BooleanField(default=True, help_text="Critère actuellement utilisé")
    created_at = models.DateTimeField(auto_now_add=True) 

    def __str__(self):
        return f"{self.nom} ({self.valeur_mini}-{self.valeur_maxi})"

    def clean(self):
        if self.nom:
            self.nom = self.nom.strip()
        if not self.nom:
            raise ValidationError({'nom': "Un nom de critère est requis."})
        if self.valeur_mini is not None and self.valeur_maxi is not None:
            if self.valeur_mini >= self.valeur_maxi:
                raise ValidationError('La valeur minimale doit être inférieure à la valeur maximale.')

    class Meta:
        verbose_name = "Critère de notation"
        verbose_name_plural = "Critères de notation"
        ordering = ['nom']

class Notation(models.Model):
    """Session de notation regroupant toutes les notes d'un conducteur par un notateur à une date donnée"""
    date_notation = models.DateField()
    notateur = models.ForeignKey(Notateur, on_delete=models.CASCADE)
    conducteur = models.ForeignKey(Conducteur, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.date_notation} - {self.conducteur} par {self.notateur}"

    def clean(self):
        if not self.date_notation:
            raise ValidationError({'date_notation': "Une date de notation est requise."})

    class Meta:
        verbose_name = "Notation"
        verbose_name_plural = "Notations"
        unique_together = ['conducteur', 'date_notation', 'notateur']
        ordering = ['-date_notation']

class Note(models.Model):
    """Note individuelle pour un critère spécifique dans une session de notation"""
    notation = models.ForeignKey(Notation, on_delete=models.CASCADE, help_text="Session de notation", related_name='notes')
    critere = models.ForeignKey(CritereNotation, on_delete=models.CASCADE, help_text="Critère évalué")
    valeur = models.PositiveIntegerField(null=True, blank=True, help_text="Note attribuée")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.notation.conducteur} - {self.critere.nom}: {self.valeur or 'Non noté'}"

    def clean(self):
        if self.valeur is not None:
            if self.valeur < self.critere.valeur_mini or self.valeur > self.critere.valeur_maxi:
                raise ValidationError({
                    'valeur': f'La note doit être comprise entre {self.critere.valeur_mini} et {self.critere.valeur_maxi}.'
                })

    @property
    def date_notation(self):
        return self.notation.date_notation

    @property
    def notateur(self):
        return self.notation.notateur

    @property
    def conducteur(self):
        return self.notation.conducteur
    
    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        unique_together = ['notation', 'critere']
        ordering = ['critere__nom']
