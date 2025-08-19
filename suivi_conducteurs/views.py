# suivi_conducteurs/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.db.models import Avg, Sum, Count, Q
from django.http import JsonResponse
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import Notation, Note, CritereNotation, Conducteur, Notateur
from .forms import ConducteurNotationForm
import json

def accueil(request):
    """Vue d'accueil avec statistiques générales"""
    context = {
        'nb_conducteurs': Conducteur.objects.filter(salactif=True).count(),
        'nb_notateurs': Notateur.objects.count(),
        'nb_notations': Notation.objects.count(),
        'derniere_notation': Notation.objects.first(),
    }
    return render(request, 'suivi_conducteurs/accueil.html', context)

def creer_notation(request):
    """Vue pour créer une nouvelle notation"""
    if request.method == 'POST':
        form = ConducteurNotationForm(request.POST)
        if form.is_valid():
            try:
                notation, notes = form.save()
                messages.success(
                    request, 
                    f'Notation créée avec succès pour {notation.conducteur.nom_complet}. '
                    f'{len(notes)} notes enregistrées.'
                )
                return redirect('notation_detail', notation_id=notation.id)
            except ValidationError as e:
                messages.error(request, f'Erreur lors de la sauvegarde : {e}')
            except Exception as e:
                messages.error(request, f'Une erreur inattendue s\'est produite : {e}')
    else:
        form = ConducteurNotationForm()
    
    # Récupérer les critères pour l'affichage
    criteres = CritereNotation.objects.filter(actif=True).order_by('nom')
    
    context = {
        'form': form,
        'criteres': criteres,
        'title': 'Nouvelle notation'
    }
    return render(request, 'suivi_conducteurs/creer_notation.html', context)

def notation_detail(request, notation_id):
    """Vue de détail d'une notation"""
    notation = get_object_or_404(Notation, id=notation_id)
    notes = Note.objects.filter(notation=notation).select_related('critere')
    
    # Calculer le score et enrichir les notes avec le pourcentage
    score = calculer_score_notation(notation)
    notes_enrichies = []
    for note in notes:
        note_data = {
            'note': note,
            'pourcentage': (note.valeur / note.critere.valeur_maxi * 100) if note.valeur else 0
        }
        notes_enrichies.append(note_data)
    
    context = {
        'notation': notation,
        'notes': notes,
        'notes_enrichies': notes_enrichies,
        'score': score,
        'title': f'Notation du {notation.date_notation}'
    }
    return render(request, 'suivi_conducteurs/notation_detail.html', context)

def liste_notations(request):
    """Vue listant toutes les notations avec filtres"""
    notations = Notation.objects.select_related('conducteur', 'notateur').order_by('-date_notation')
    
    # Filtres
    conducteur_id = request.GET.get('conducteur')
    notateur_id = request.GET.get('notateur')
    
    if conducteur_id:
        notations = notations.filter(conducteur_id=conducteur_id)
    if notateur_id:
        notations = notations.filter(notateur_id=notateur_id)
    
    # Calculer les scores pour chaque notation
    notations_avec_scores = []
    for notation in notations:
        score = calculer_score_notation(notation)
        notations_avec_scores.append({
            'notation': notation,
            'score': score
        })
    
    context = {
        'notations_avec_scores': notations_avec_scores,
        'conducteurs': Conducteur.objects.filter(salactif=True).order_by('salnom'),
        'notateurs': Notateur.objects.all().order_by('nom'),
        'conducteur_selectionne': conducteur_id,
        'notateur_selectionne': notateur_id,
        'title': 'Toutes les notations'
    }
    return render(request, 'suivi_conducteurs/liste_notations.html', context)

def tableau_bord_conducteur(request, conducteur_id):
    """Tableau de bord pour un conducteur spécifique"""
    conducteur = get_object_or_404(Conducteur, salid=conducteur_id)
    notations = Notation.objects.filter(conducteur=conducteur).order_by('-date_notation')
    
    # Calcul des statistiques
    scores = []
    evolution_scores = []
    
    for notation in notations:
        score = calculer_score_notation(notation)
        scores.append(score)
        evolution_scores.append({
            'date': notation.date_notation.strftime('%Y-%m-%d'),
            'score': score
        })
    
    # Moyennes par critère
    moyennes_criteres = {}
    criteres = CritereNotation.objects.filter(actif=True)
    
    for critere in criteres:
        notes_critere = Note.objects.filter(
            notation__conducteur=conducteur,
            critere=critere
        ).exclude(valeur__isnull=True)
        
        if notes_critere.exists():
            moyenne = notes_critere.aggregate(Avg('valeur'))['valeur__avg']
            moyennes_criteres[critere.nom] = round(moyenne, 2)
    
    context = {
        'conducteur': conducteur,
        'notations': notations[:10],  # 10 dernières notations
        'nb_notations': notations.count(),
        'score_moyen': round(sum(scores) / len(scores), 2) if scores else 0,
        'score_dernier': scores[0] if scores else 0,
        'moyennes_criteres': moyennes_criteres,
        'evolution_scores_json': json.dumps(evolution_scores),
        'title': f'Tableau de bord - {conducteur.nom_complet}'
    }
    return render(request, 'suivi_conducteurs/tableau_bord_conducteur.html', context)

def calculer_score_notation(notation):
    """Calcule le score d'une notation (0-100)"""
    notes = Note.objects.filter(notation=notation).exclude(valeur__isnull=True)
    
    if not notes.exists():
        return 0
    
    somme_notes = notes.aggregate(Sum('valeur'))['valeur__sum']
    somme_max = sum(note.critere.valeur_maxi for note in notes)
    
    if somme_max == 0:
        return 0
    
    score = (somme_notes / somme_max) * 100
    return round(score, 2)

def api_conducteurs(request):
    """API pour récupérer la liste des conducteurs actifs"""
    conducteurs = Conducteur.objects.filter(salactif=True).values(
        'salid', 'salnom', 'salnom2', 'salsocid__socnom'
    ).order_by('salnom')
    
    return JsonResponse(list(conducteurs), safe=False)

def statistiques_globales(request):
    """Vue des statistiques globales"""
    
    # Top 10 des conducteurs
    top_conducteurs = []
    conducteurs = Conducteur.objects.filter(salactif=True)
    
    for conducteur in conducteurs:
        notations = Notation.objects.filter(conducteur=conducteur)
        if notations.exists():
            scores = [calculer_score_notation(notation) for notation in notations]
            score_moyen = sum(scores) / len(scores)
            top_conducteurs.append({
                'conducteur': conducteur,
                'score_moyen': round(score_moyen, 2),
                'nb_notations': len(scores)
            })
    
    top_conducteurs.sort(key=lambda x: x['score_moyen'], reverse=True)
    
    context = {
        'top_conducteurs': top_conducteurs[:10],
        'nb_total_notations': Notation.objects.count(),
        'nb_conducteurs_notes': len([c for c in top_conducteurs if c['nb_notations'] > 0]),
        'title': 'Statistiques globales'
    }
    return render(request, 'suivi_conducteurs/statistiques.html', context)
