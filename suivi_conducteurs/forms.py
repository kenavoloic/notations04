# suivi_conducteurs/forms.py
from django import forms
from django.core.exceptions import ValidationError
from .models import Notation, Note, CritereNotation, Conducteur, Notateur

class NotationForm(forms.ModelForm):
    """Formulaire pour créer une nouvelle session de notation"""
    
    class Meta:
        model = Notation
        fields = ['date_notation', 'notateur', 'conducteur']
        widgets = {
            'date_notation': forms.DateInput(
                attrs={'type': 'date', 'class': 'form-control'}
            ),
            'notateur': forms.Select(attrs={'class': 'form-control'}),
            'conducteur': forms.Select(attrs={'class': 'form-control'}),
        }

class NotesFormSet(forms.BaseFormSet):
    """FormSet personnalisé pour gérer les notes par critère"""
    
    def clean(self):
        """Validation globale du formset"""
        if any(self.errors):
            return
            
        # Vérifier qu'au moins une note est saisie
        notes_saisies = 0
        for form in self.forms:
            if form.cleaned_data and form.cleaned_data.get('valeur'):
                notes_saisies += 1
                
        if notes_saisies == 0:
            raise ValidationError("Au moins une note doit être saisie.")

class NoteForm(forms.ModelForm):
    """Formulaire pour une note individuelle"""
    
    class Meta:
        model = Note
        fields = ['valeur']
        widgets = {
            'valeur': forms.NumberInput(
                attrs={
                    'class': 'form-control note-input',
                    'min': '1',
                    'max': '10',
                    'step': '1',
                    'placeholder': 'Note (1-10)'
                }
            )
        }

    def __init__(self, *args, critere=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.critere = critere
        if critere:
            self.fields['valeur'].widget.attrs.update({
                'min': str(critere.valeur_mini),
                'max': str(critere.valeur_maxi),
            })

class ConducteurNotationForm(forms.Form):
    """Formulaire combiné pour noter un conducteur sur tous les critères"""
    
    date_notation = forms.DateField(
        widget=forms.DateInput(
            attrs={'type': 'date', 'class': 'form-control', 'required': True}
        ),
        label="Date de notation"
    )
    
    notateur = forms.ModelChoiceField(
        queryset=Notateur.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control', 'required': True}),
        label="Notateur"
    )
    
    conducteur = forms.ModelChoiceField(
        queryset=Conducteur.objects.filter(salactif=True),
        widget=forms.Select(attrs={'class': 'form-control', 'required': True}),
        label="Conducteur"
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        
        # Ajouter dynamiquement les champs de notes pour chaque critère actif
        criteres = CritereNotation.objects.filter(actif=True).order_by('nom')
        
        for critere in criteres:
            field_name = f'note_{critere.id}'
            self.fields[field_name] = forms.IntegerField(
                min_value=critere.valeur_mini,
                max_value=critere.valeur_maxi,
                required=False,
                label=f"{critere.nom} ({critere.valeur_mini}-{critere.valeur_maxi})",
                widget=forms.NumberInput(
                    attrs={
                        'class': 'form-control note-input',
                        'min': str(critere.valeur_mini),
                        'max': str(critere.valeur_maxi),
                        'step': '1',
                        'placeholder': f'Note ({critere.valeur_mini}-{critere.valeur_maxi})'
                    }
                )
            )

    def clean(self):
        cleaned_data = super().clean()
        
        # Vérifier qu'au moins une note est saisie
        notes_saisies = []
        for field_name, value in cleaned_data.items():
            if field_name.startswith('note_') and value is not None:
                notes_saisies.append(value)
        
        if not notes_saisies:
            raise ValidationError("Au moins une note doit être saisie.")
            
        return cleaned_data

    def save(self):
        """Sauvegarde la notation et toutes les notes associées"""
        if not self.is_valid():
            return None
            
        # Créer la notation
        notation = Notation.objects.create(
            date_notation=self.cleaned_data['date_notation'],
            notateur=self.cleaned_data['notateur'],
            conducteur=self.cleaned_data['conducteur']
        )
        
        # Créer les notes pour chaque critère
        notes_creees = []
        for field_name, value in self.cleaned_data.items():
            if field_name.startswith('note_') and value is not None:
                critere_id = int(field_name.replace('note_', ''))
                critere = CritereNotation.objects.get(id=critere_id)
                
                note = Note.objects.create(
                    notation=notation,
                    critere=critere,
                    valeur=value
                )
                notes_creees.append(note)
        
        return notation, notes_creees
