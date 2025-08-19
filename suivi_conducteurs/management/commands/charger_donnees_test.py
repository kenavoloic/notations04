from django.core.management.base import BaseCommand
from django.db import transaction
from suivi_conducteurs.models import (
    Societe, Service, Conducteur, Notateur, 
    CritereNotation, Notation, Note
)
from datetime import date, timedelta
import random

class Command(BaseCommand):
    help = "Charge des données de test pour l'application suivi_conducteurs"

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Supprime toutes les données existantes avant de charger les nouvelles',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Suppression des données existantes...')
            Note.objects.all().delete()
            Notation.objects.all().delete()
            CritereNotation.objects.all().delete()
            Notateur.objects.all().delete()
            Conducteur.objects.all().delete()
            Service.objects.all().delete()
            Societe.objects.all().delete()

        with transaction.atomic():
            self.create_societes()
            self.create_services()
            self.create_criteres()
            self.create_conducteurs()
            self.create_notateurs()
            self.create_notations()

        self.stdout.write(
            self.style.SUCCESS('Données de test chargées avec succès!')
        )

    def create_societes(self):
        """Créer des sociétés de test"""
        societes_data = [
            {'socid': 1, 'soccode': 'TRANS01', 'socnom': 'Bordeaux Transport', 'soccp': '33000', 'socvillib1': 'Bordeaux'},
            {'socid': 2, 'soccode': 'RAPID02', 'socnom': 'Libourne Logistique', 'soccp': '33500', 'socvillib1': 'Libourne'},
            {'socid': 3, 'soccode': 'SPEED03', 'socnom': 'Transports Maritime', 'soccp': '33120', 'socvillib1': 'Arcachon'},
            {'socid': 4, 'soccode': 'CARGO04', 'socnom': 'Mérignac International', 'soccp': '33700', 'socvillib1': 'Mérignac'},
            {'socid': 5, 'soccode': 'FRET05', 'socnom': 'Pessac Transport', 'soccp': '33600', 'socvillib1': 'Pessac'},
        ]

        # societes_data = [
        #     {'socid': 1, 'soccode': 'TRANS01', 'socnom': 'Transport Express', 'soccp': '75001', 'socvillib1': 'Paris'},
        #     {'socid': 2, 'soccode': 'RAPID02', 'socnom': 'Rapid Logistique', 'soccp': '69001', 'socvillib1': 'Lyon'},
        #     {'socid': 3, 'soccode': 'SPEED03', 'socnom': 'Speed Delivery', 'soccp': '13001', 'socvillib1': 'Marseille'},
        #     {'socid': 4, 'soccode': 'CARGO04', 'socnom': 'Cargo International', 'soccp': '31000', 'socvillib1': 'Toulouse'},
        #     {'socid': 5, 'soccode': 'FRET05', 'socnom': 'Fret et Transport', 'soccp': '44000', 'socvillib1': 'Nantes'},
        # ]

        for data in societes_data:
            societe, created = Societe.objects.get_or_create(
                socid=data['socid'],
                defaults=data
            )
            if created:
                self.stdout.write(f'Société créée: {societe.socnom}')

    def create_services(self):
        """Créer des services"""
        services_data = [
            'Exploitation',
            'Qualité',
            'Commercial',
            'Direction',
            'Ressources Humaines',
        ]

        for nom in services_data:
            service, created = Service.objects.get_or_create(nom=nom)
            if created:
                self.stdout.write(f'Service créé: {service.nom}')

    def create_criteres(self):
        """Créer les 7 critères de notation"""
        criteres_data = [
            'Respect des horaires',
            'Entretien du véhicule', 
            'Communication',
            'Respect des horaires de travail (ODM)',
            'Remplissage des CMR',
            'Avis client',
            'Comportement interne',
        ]

        for nom in criteres_data:
            critere, created = CritereNotation.objects.get_or_create(
                nom=nom,
                defaults={
                    'valeur_mini': 1,
                    'valeur_maxi': 10,
                    'actif': True
                }
            )
            if created:
                self.stdout.write(f'Critère créé: {critere.nom}')

    def create_conducteurs(self):
        """Créer des conducteurs de test"""
        conducteurs_data = [
            # Transport Express (socid=1)
            {'salid': 1, 'salnom': 'Martin', 'salnom2': 'Jean', 'salsocid_id': 1, 'interim_p': False},
            {'salid': 2, 'salnom': 'Dubois', 'salnom2': 'Pierre', 'salsocid_id': 1, 'interim_p': False},
            {'salid': 3, 'salnom': 'Bernard', 'salnom2': 'Marie', 'salsocid_id': 1, 'interim_p': True},
            {'salid': 4, 'salnom': 'Petit', 'salnom2': 'Paul', 'salsocid_id': 1, 'interim_p': False},
            
            # Rapid Logistique (socid=2)
            {'salid': 5, 'salnom': 'Moreau', 'salnom2': 'Sophie', 'salsocid_id': 2, 'interim_p': False},
            {'salid': 6, 'salnom': 'Laurent', 'salnom2': 'Michel', 'salsocid_id': 2, 'interim_p': False},
            {'salid': 7, 'salnom': 'Simon', 'salnom2': 'Anne', 'salsocid_id': 2, 'interim_p': True},
            
            # Speed Delivery (socid=3)
            {'salid': 8, 'salnom': 'Garcia', 'salnom2': 'Carlos', 'salsocid_id': 3, 'interim_p': False},
            {'salid': 9, 'salnom': 'Rodriguez', 'salnom2': 'Maria', 'salsocid_id': 3, 'interim_p': False},
            {'salid': 10, 'salnom': 'Lopez', 'salnom2': 'Antonio', 'salsocid_id': 3, 'interim_p': False},
            
            # Cargo International (socid=4)
            {'salid': 11, 'salnom': 'Leroy', 'salnom2': 'François', 'salsocid_id': 4, 'interim_p': False},
            {'salid': 12, 'salnom': 'Roux', 'salnom2': 'Isabelle', 'salsocid_id': 4, 'interim_p': True},
            
            # Fret et Transport (socid=5)
            {'salid': 13, 'salnom': 'Fournier', 'salnom2': 'Julien', 'salsocid_id': 5, 'interim_p': False},
            {'salid': 14, 'salnom': 'Girard', 'salnom2': 'Nathalie', 'salsocid_id': 5, 'interim_p': False},
            {'salid': 15, 'salnom': 'Bonnet', 'salnom2': 'Thierry', 'salsocid_id': 5, 'interim_p': False},
        ]

        for data in conducteurs_data:
            conducteur, created = Conducteur.objects.get_or_create(
                salid=data['salid'],
                defaults=data
            )
            if created:
                self.stdout.write(f'Conducteur créé: {conducteur.nom_complet}')

    def create_notateurs(self):
        """Créer des notateurs de test"""
        notateurs_data = [
            {'nom': 'Dupont', 'prenom': 'Jean-Claude', 'service': 'Exploitation'},
            {'nom': 'Leclerc', 'prenom': 'Sylvie', 'service': 'Qualité'},
            {'nom': 'Marchand', 'prenom': 'Philippe', 'service': 'Commercial'},
            {'nom': 'Rousseau', 'prenom': 'Catherine', 'service': 'Direction'},
            {'nom': 'Giraud', 'prenom': 'Patrick', 'service': 'Exploitation'},
            {'nom': 'Blanchard', 'prenom': 'Valérie', 'service': 'Qualité'},
        ]

        for data in notateurs_data:
            try:
                service = Service.objects.get(nom=data['service'])
                notateur, created = Notateur.objects.get_or_create(
                    nom=data['nom'],
                    prenom=data['prenom'],
                    defaults={'service': service}
                )
                if created:
                    self.stdout.write(f'Notateur créé: {notateur.nom_complet}')
            except Service.DoesNotExist:
                self.stdout.write(f'Service "{data["service"]}" non trouvé, création...')
                service = Service.objects.create(nom=data['service'])
                notateur, created = Notateur.objects.get_or_create(
                    nom=data['nom'],
                    prenom=data['prenom'],
                    defaults={'service': service}
                )
                if created:
                    self.stdout.write(f'Notateur créé: {notateur.nom_complet}')

    def create_notations(self):
        """Créer des notations de test avec des notes réalistes"""
        conducteurs = list(Conducteur.objects.all())
        notateurs = list(Notateur.objects.all())
        criteres = list(CritereNotation.objects.filter(actif=True))
        
        # Générer des notations sur les 3 derniers mois
        start_date = date.today() - timedelta(days=90)
        
        notations_creees = 0
        
        for i in range(150):  # 150 notations de test
            # Date aléatoire dans les 90 derniers jours
            random_days = random.randint(0, 90)
            date_notation = start_date + timedelta(days=random_days)
            
            # Sélection aléatoire du conducteur et notateur
            conducteur = random.choice(conducteurs)
            notateur = random.choice(notateurs)
            
            # Vérifier qu'il n'y a pas déjà une notation pour ce conducteur à cette date par ce notateur
            if Notation.objects.filter(
                conducteur=conducteur, 
                date_notation=date_notation, 
                notateur=notateur
            ).exists():
                continue
            
            # Créer la notation
            notation = Notation.objects.create(
                date_notation=date_notation,
                notateur=notateur,
                conducteur=conducteur
            )
            
            # Générer des notes réalistes pour chaque critère
            # Définir un "niveau" global pour ce conducteur (bon, moyen, faible)
            if conducteur.interim_p:
                # Les intérimaires ont des notes légèrement plus variables
                niveau_base = random.choice([6, 7, 8])
                variation = 2
            else:
                # Les conducteurs permanents ont des notes plus stables
                niveau_base = random.choice([7, 8, 9])
                variation = 1.5
            
            # Générer des notes pour environ 70% des critères (certains critères peuvent ne pas être notés)
            criteres_a_noter = random.sample(criteres, k=random.randint(4, 7))
            
            for critere in criteres_a_noter:
                # Générer une note basée sur le niveau du conducteur avec variation
                note_base = niveau_base + random.uniform(-variation, variation)
                note = max(1, min(10, round(note_base)))
                
                # Quelques ajustements spécifiques par critère
                if critere.nom == 'Communication' and random.random() < 0.1:
                    note = max(1, note - 2)  # 10% de chance d'avoir un problème de communication
                elif critere.nom == 'Avis client' and random.random() < 0.05:
                    note = max(1, note - 3)  # 5% de chance d'avoir un mauvais avis client
                
                Note.objects.create(
                    notation=notation,
                    critere=critere,
                    valeur=note
                )
            
            notations_creees += 1
            
            if notations_creees % 25 == 0:
                self.stdout.write(f'{notations_creees} notations créées...')
        
        self.stdout.write(f'Total: {notations_creees} notations créées avec des notes')
