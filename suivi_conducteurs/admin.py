from django.contrib import admin
from django.db.models import Avg, Count
from django.utils.html import format_html
from .models import Societe, Service, Conducteur, Notateur, CritereNotation, Notation, Note

@admin.register(Societe)
class SocieteAdmin(admin.ModelAdmin):
    list_display = ['socid', 'soccode', 'socnom', 'soccp', 'socvillib1', 'socactif']
    list_filter = ['socactif', 'soccp']
    search_fields = ['soccode', 'socnom', 'socvillib1']
    ordering = ['socnom']
    list_editable = ['socactif']

@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ['nom', 'created_at', 'nb_notateurs']
    search_fields = ['nom']
    ordering = ['nom']
    
    def nb_notateurs(self, obj):
        return obj.notateur_set.count()
    nb_notateurs.short_description = 'Nb notateurs'

@admin.register(Conducteur)
class ConducteurAdmin(admin.ModelAdmin):
    list_display = ['salid', 'nom_complet', 'societe', 'salactif', 'interim_p', 'nb_notations', 'score_derniere_notation']
    list_filter = ['salactif', 'interim_p', 'salsocid']
    search_fields = ['salnom', 'salnom2', 'salsocid__socnom']
    ordering = ['salnom', 'salnom2']
    list_editable = ['salactif']
    
    def societe(self, obj):
        return obj.salsocid.socnom
    societe.short_description = 'Société'
    
    def nb_notations(self, obj):
        return obj.notation_set.count()
    nb_notations.short_description = 'Nb notations'
    
    def score_derniere_notation(self, obj):
        # Récupérer la dernière notation du conducteur
        derniere_notation = obj.notation_set.order_by('-date_notation').first()
        
        if not derniere_notation:
            return '-'
        
        # Calculer le score de cette notation
        notes = derniere_notation.notes.exclude(valeur__isnull=True)
        if not notes.exists():
            return 'Pas de notes'
        
        somme_notes = sum(note.valeur for note in notes)
        somme_max = sum(note.critere.valeur_maxi for note in notes)
        
        if somme_max == 0:
            return '-'
        
        score = (somme_notes / somme_max) * 100
        return f'{score:.1f}%'
    
    score_derniere_notation.short_description = 'Dernière notation'

@admin.register(Notateur)
class NotateurAdmin(admin.ModelAdmin):
    list_display = ['nom_complet', 'service', 'nb_notations']
    list_filter = ['service']
    search_fields = ['nom', 'prenom']
    ordering = ['nom', 'prenom']
    
    def nb_notations(self, obj):
        return obj.notation_set.count()
    nb_notations.short_description = 'Nb notations'

@admin.register(CritereNotation)
class CritereNotationAdmin(admin.ModelAdmin):
    list_display = ['nom', 'valeur_mini', 'valeur_maxi', 'actif', 'created_at', 'nb_notes']
    list_filter = ['actif']
    search_fields = ['nom']
    ordering = ['nom']
    list_editable = ['actif']
    
    def nb_notes(self, obj):
        return obj.note_set.count()
    nb_notes.short_description = 'Nb notes'

class NoteInline(admin.TabularInline):
    model = Note
    extra = 0
    fields = ['critere', 'valeur']
    readonly_fields = ['created_at']

@admin.register(Notation)
class NotationAdmin(admin.ModelAdmin):
    list_display = ['date_notation', 'conducteur', 'notateur', 'nb_notes', 'score', 'created_at']
    list_filter = ['date_notation', 'notateur__service', 'conducteur__salsocid']
    search_fields = ['conducteur__salnom', 'conducteur__salnom2', 'notateur__nom', 'notateur__prenom']
    ordering = ['-date_notation']
    date_hierarchy = 'date_notation'
    inlines = [NoteInline]
    
    def nb_notes(self, obj):
        return obj.notes.count()
    nb_notes.short_description = 'Nb notes'
    
    def score(self, obj):
        notes = obj.notes.exclude(valeur__isnull=True)
        if not notes.exists():
            return '-'
        
        somme_notes = sum(note.valeur for note in notes)
        somme_max = sum(note.critere.valeur_maxi for note in notes)
        
        if somme_max == 0:
            return '-'
        
        score_val = (somme_notes / somme_max) * 100
        return f'{score_val:.1f}%'
    score.short_description = 'Score'

@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ['notation', 'critere', 'valeur', 'created_at']
    list_filter = ['critere', 'notation__date_notation', 'valeur']
    search_fields = ['notation__conducteur__salnom', 'notation__conducteur__salnom2', 'critere__nom']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'
    
    def get_queryset(self, request):
        return super().get_queryset(request).select_related(
            'notation__conducteur', 'notation__notateur', 'critere'
        )

# Configuration de l'admin
admin.site.site_header = "Suivi des Conducteurs"
admin.site.site_title = "Suivi Conducteurs"
admin.site.index_title = "Gestion du suivi des conducteurs"
