
from flask import Flask, render_template, request, jsonify
import json
import random
import uuid
import sqlite3
from datetime import datetime
from database import save_candidate_response, get_candidate_history, update_statistics, save_chatbot_conversation, get_chatbot_history, save_chatbot_profile_analysis

app = Flask(__name__)

# Base de données des métiers mise à jour selon le référentiel RTMC
# Source: https://rtmc.emploi.nat.tn/ - Réseau Tunisien du Marché de l'Emploi

# Base de données des questions psychotechniques basées sur le modèle RIASEC enrichi
questions_psychotechniques = [
    # SECTION A: Données de base
    {
        "id": 1,
        "question": "Tu es:",
        "options": ["Un homme", "Une femme"],
        "type": "demographic",
        "section": "A. Données de base"
    },
    {
        "id": 2,
        "question": "Quelle est ta tranche d'âge?",
        "options": ["16–19 ans", "20–25 ans", "25+ ans"],
        "type": "demographic",
        "section": "A. Données de base"
    },
    {
        "id": 3,
        "question": "Quel est ton niveau d'études?",
        "options": ["Primaire", "Collège", "Lycée", "Université", "Formation professionnelle"],
        "type": "education",
        "section": "A. Données de base"
    },
    {
        "id": 4,
        "question": "As-tu déjà travaillé?",
        "options": ["Oui, dans un domaine spécifique", "Oui, sans qualification", "Non"],
        "type": "experience",
        "section": "A. Données de base"
    },
    {
        "id": 5,
        "question": "Quelle est ta zone géographique (ville)?",
        "options": [
            "Ariana", "Gafsa", "Béja", "Le Kef", "Bizerte", "Gabès", 
            "Jendouba", "Kasserine", "Médenine", "Kébili", "La Manouba", 
            "Mahdia", "Sidi Bouzid", "Monastir", "Ben Arous", "Nabeul", 
            "Tataouine", "Siliana", "Sousse", "Kairouan", "Tozeur", 
            "Tunis", "Sfax", "Zaghouan"
        ],
        "type": "geographic",
        "section": "A. Données de base"
    },
    
    # SECTION B: Objectifs
    {
        "id": 6,
        "question": "Que cherches-tu aujourd'hui?",
        "options": [
            "Trouver un emploi rapidement", 
            "Créer mon entreprise ou projet", 
            "Changer de voie professionnelle (reconversion)", 
            "Continuer mes études ou me spécialiser", 
            "Travailler à l'étranger", 
            "Passer le Permis", 
            "Je ne sais pas",
            "Un peu de tout"
        ],
        "type": "objectives",
        "section": "B. Tes objectifs"
    },
    {
        "id": 7,
        "question": "Quelle importance donnes-tu à la stabilité d'un métier?",
        "options": ["Très importante", "Moyenne", "Peu importante"],
        "type": "stability",
        "section": "B. Tes objectifs"
    },
    {
        "id": 8,
        "question": "Serais-tu prêt(e) à déménager pour une opportunité professionnelle?",
        "options": ["Oui", "Non", "Peut-être"],
        "type": "mobility",
        "section": "B. Tes objectifs"
    },
    
    # SECTION C: Profil de personnalité RIASEC (choix multiple)
    {
        "id": 9,
        "question": "Choisis 2 affirmations qui te ressemblent le plus:",
        "options": [
            "J'aime construire, réparer et utiliser mes mains", 
            "J'aime comprendre, observer et résoudre des problèmes", 
            "J'aime créer, imaginer, dessiner et m'exprimer", 
            "J'aime aider, soigner et écouter ou transmettre", 
            "J'aime convaincre, décider et prendre des initiatives", 
            "J'aime organiser, planifier et classer ou gérer"
        ],
        "type": "riasec_core",
        "section": "C. Ton profil de personnalité",
        "multiple": True,
        "max_choices": 2
    },
    
    # SECTION D: Motivations personnelles
    {
        "id": 10,
        "question": "Qu'est-ce qui est le plus important pour toi dans un métier?",
        "options": [
            "Être utile aux autres", 
            "Gagner un bon revenu", 
            "Avoir de la liberté", 
            "Avoir de la stabilité", 
            "Pouvoir évoluer", 
            "Être dans un environnement motivant"
        ],
        "type": "motivations",
        "section": "D. Tes motivations personnelles"
    },
    
    # SECTION E: Préférences de travail
    {
        "id": 11,
        "question": "Tu préfères travailler:",
        "options": ["En équipe", "En autonomie", "Peu importe"],
        "type": "work_style",
        "section": "E. Préférences"
    },
    {
        "id": 12,
        "question": "Tu es plus à l'aise:",
        "options": [
            "Debout, en mouvement", 
            "Devant un écran", 
            "En contact avec des gens", 
            "En manipulant des outils", 
            "En déplacement"
        ],
        "type": "work_position",
        "section": "E. Préférences"
    },
    {
        "id": 13,
        "question": "Tu préfères:",
        "options": ["Des tâches variées", "Une routine claire", "Des objectifs à atteindre"],
        "type": "task_preference",
        "section": "E. Préférences"
    },
    {
        "id": 14,
        "question": "Selon RIASEC, tu préfères:",
        "options": [
            "Travailler avec tes mains, réparer, construire", 
            "Résoudre des problèmes, analyser", 
            "Créer, dessiner, imaginer", 
            "Aider les autres, enseigner", 
            "Convaincre, diriger, entreprendre", 
            "Organiser, gérer des données, classer"
        ],
        "type": "riasec_preference",
        "section": "E. Préférences"
    },
    
    # SECTION F: Intérêts (choix multiples)
    {
        "id": 15,
        "question": "Tes centres d'intérêts (tu peux cocher plusieurs cases):",
        "options": [
            "Sport collectif", 
            "Sport individuel", 
            "Dessin et art", 
            "Musique", 
            "Randonnée et camping", 
            "Jeux vidéo", 
            "Bricolage", 
            "Jardinage ou nature", 
            "Réseaux sociaux ou création de contenu", 
            "Lecture ou écriture", 
            "Aider les autres ou faire du bénévolat"
        ],
        "type": "interests",
        "section": "F. Intérêts",
        "multiple": True,
        "max_choices": 5
    },
    
    # SECTION G: Style de décision et PNL (questions enrichies)
    {
        "id": 16,
        "question": "Quand tu dois faire un choix important, tu...",
        "options": [
            "Te demandes : 'Qu'est-ce que j'ai vraiment envie de faire ?' (Authentique)", 
            "Fais une liste des avantages et inconvénients (Rationnel)", 
            "Prends une décision sur le moment, sans trop y penser (Spontané)", 
            "Choisis ce qui a du sens pour toi, ce qui peut aider les autres (Engagé)", 
            "Penses à ce qui te fait rêver ou t'inspire (Inspiré)", 
            "Demandes à tes proches ce qu'ils en pensent, puis tu suis (Transporté)", 
            "Choisis ce qui vient le plus vite, sans trop te compliquer (Opportun)"
        ],
        "type": "decision_style_1",
        "section": "G. Comment tu prends tes décisions"
    },
    # NOUVELLES QUESTIONS PNL
    {
        "id": 34,
        "question": "PNL - Canal sensoriel dominant: Comment préfères-tu apprendre quelque chose de nouveau?",
        "options": [
            "En voyant des images, schémas, vidéos (Visuel)",
            "En écoutant des explications, discussions (Auditif)", 
            "En pratiquant, touchant, manipulant (Kinesthésique)",
            "En lisant et prenant des notes (Lecture/Écriture)"
        ],
        "type": "pnl_learning_style",
        "section": "H. Style d'apprentissage PNL"
    },
    {
        "id": 35,
        "question": "PNL - Stratégie de motivation: Qu'est-ce qui te motive le plus dans un travail?",
        "options": [
            "Éviter les problèmes et échecs (Évitement)",
            "Atteindre des objectifs et réussir (Recherche)",
            "Les deux selon le contexte (Mixte)"
        ],
        "type": "pnl_motivation_strategy",
        "section": "H. Stratégies mentales PNL"
    },
    {
        "id": 36,
        "question": "PNL - Référence interne/externe: Pour évaluer ta performance au travail, tu préfères...",
        "options": [
            "Te fier à ton propre jugement (Référence interne)",
            "Avoir des retours et avis des autres (Référence externe)",
            "Combiner les deux approches (Mixte)"
        ],
        "type": "pnl_reference_system",
        "section": "H. Système de référence PNL"
    },
    {
        "id": 37,
        "question": "PNL - Gestion du temps: Comment tu organises tes activités?",
        "options": [
            "Je planifie dans le temps (Dans le temps)",
            "Je me projette et supervise (À travers le temps)",
            "Je m'adapte selon les situations (Flexible)"
        ],
        "type": "pnl_time_management",
        "section": "H. Gestion temporelle PNL"
    },
    {
        "id": 38,
        "question": "PNL - Focus attentionnel: Au travail, tu es plutôt...",
        "options": [
            "Concentré sur une seule tâche à la fois (Mono-focus)",
            "Capable de gérer plusieurs tâches simultanément (Multi-focus)",
            "Ça dépend de la situation (Adaptable)"
        ],
        "type": "pnl_attention_focus",
        "section": "H. Focus attentionnel PNL"
    },
    {
        "id": 39,
        "question": "PNL - Relation aux détails: Quand tu travailles sur un projet...",
        "options": [
            "Tu aimes avoir une vision globale d'abord (Global)",
            "Tu préfères commencer par les détails (Spécifique)",
            "Tu alternes entre les deux (Équilibré)"
        ],
        "type": "pnl_detail_level",
        "section": "H. Niveau de détail PNL"
    },
    {
        "id": 40,
        "question": "PNL - Communication: Ton style de communication naturel est...",
        "options": [
            "Direct et franc (Assertif)",
            "Diplomatique et nuancé (Coopératif)",
            "Ça dépend de la personne (Adaptable)"
        ],
        "type": "pnl_communication_style",
        "section": "H. Style communication PNL"
    },
    {
        "id": 41,
        "question": "PNL - Métaprogrammes: Face à un changement, tu...",
        "options": [
            "T'adaptes facilement et cherches les opportunités",
            "Préfères la stabilité et analyses les risques",
            "Alternes selon le contexte"
        ],
        "type": "pnl_change_adaptation",
        "section": "I. Métaprogrammes PNL"
    },
    {
        "id": 42,
        "question": "PNL - Orientation temporelle: Quand tu prends une décision...",
        "options": [
            "Tu penses aux leçons du passé",
            "Tu te concentres sur le présent",
            "Tu te projettes dans le futur",
            "Tu combines les trois perspectives"
        ],
        "type": "pnl_temporal_orientation",
        "section": "I. Orientation temporelle PNL"
    },
    {
        "id": 43,
        "question": "PNL - Mode de traitement: Pour résoudre un problème...",
        "options": [
            "Tu décomposes en étapes logiques (Séquentiel)",
            "Tu vois l'ensemble d'un coup (Aléatoire)",
            "Tu utilises les deux approches"
        ],
        "type": "pnl_processing_mode",
        "section": "I. Mode traitement PNL"
    },
    {
        "id": 44,
        "question": "PNL - Relation aux autres: Au travail, tu préfères...",
        "options": [
            "Collaborer et partager (Similitudes)",
            "Te distinguer et innover (Différences)",
            "Équilibrer les deux (Mixte)"
        ],
        "type": "pnl_relationship_pattern",
        "section": "I. Relations interpersonnelles PNL"
    },
    {
        "id": 45,
        "question": "PNL - Gestion des émotions: Sous pression, tu...",
        "options": [
            "Restes calme et rationnel",
            "Utilises l'émotion comme moteur",
            "Cherches du soutien émotionnel",
            "T'isoles pour réfléchir"
        ],
        "type": "pnl_emotional_management",
        "section": "I. Gestion émotionnelle PNL"
    },
    {
        "id": 46,
        "question": "PNL - Perception de l'autorité: Face à un chef/responsable...",
        "options": [
            "Tu respectes naturellement l'autorité",
            "Tu questionnes et débats les décisions",
            "Tu t'adaptes selon la personne",
            "Tu préfères l'égalité"
        ],
        "type": "pnl_authority_perception",
        "section": "I. Perception autorité PNL"
    },
    {
        "id": 47,
        "question": "PNL - Stratégie d'influence: Pour convaincre quelqu'un...",
        "options": [
            "Tu utilises des faits et de la logique",
            "Tu fais appel aux émotions",
            "Tu montres l'exemple",
            "Tu adaptes selon la personne"
        ],
        "type": "pnl_influence_strategy",
        "section": "I. Stratégies influence PNL"
    },
    {
        "id": 48,
        "question": "PNL - Rapport au risque: Face à une opportunité risquée...",
        "options": [
            "Tu l'évites par prudence",
            "Tu l'évalues méthodiquement",
            "Tu fonçes si ça t'inspire",
            "Tu demandes conseil"
        ],
        "type": "pnl_risk_attitude",
        "section": "I. Attitude face au risque PNL"
    },
    {
        "id": 49,
        "question": "PNL - Organisation mentale: Tes pensées sont plutôt...",
        "options": [
            "Structurées et ordonnées",
            "Créatives et en associations",
            "Pratiques et orientées action",
            "Variables selon l'humeur"
        ],
        "type": "pnl_mental_organization",
        "section": "I. Organisation mentale PNL"
    },
    {
        "id": 50,
        "question": "PNL - Ancrage des apprentissages: Tu retiens mieux quand...",
        "options": [
            "Tu écris et prends des notes",
            "Tu répètes à voix haute",
            "Tu pratiques immédiatement",
            "Tu associes à des images/histoires"
        ],
        "type": "pnl_learning_anchoring",
        "section": "I. Ancrage apprentissages PNL"
    },
    {
        "id": 17,
        "question": "Quand quelqu'un te propose une formation ou un travail, tu...",
        "options": [
            "Te demandes si ça va te ressembler et te plaire (Authentique)", 
            "Cherches des infos avant d'accepter (Rationnel)", 
            "Acceptes direct, 'on verra après' (Spontané)", 
            "Veux savoir à quoi ça va servir, à qui ça profite (Engagé)", 
            "Imagines déjà ce que tu pourrais devenir (Inspiré)", 
            "Te dis : 'Si tout le monde dit que c'est bien, c'est peut-être bien' (Transporté)", 
            "Acceptes si c'est rapide, pratique, sans prise de tête (Opportun)"
        ],
        "type": "decision_style_2",
        "section": "G. Comment tu prends tes décisions"
    },
    {
        "id": 18,
        "question": "Le plus souvent, ce qui t'aide à choisir, c'est...",
        "options": [
            "Ton ressenti, ton intuition (Authentique)", 
            "Ce qui est logique, clair, organisé (Rationnel)", 
            "Ton envie du moment (Spontané)", 
            "Ce qui est utile ou te fait avancer dans la vie (Engagé)", 
            "Ce qui t'inspire ou te fait rêver (Inspiré)", 
            "Ce que les autres ont déjà fait ou conseillé (Transporté)", 
            "Ce qui est le plus simple ou rapide (Opportun)"
        ],
        "type": "decision_style_3",
        "section": "G. Comment tu prends tes décisions"
    },
    
    # SECTION 2: Découvrir les métiers
    {
        "id": 19,
        "question": "Tes domaines préférés (choisis jusqu'à 3):",
        "options": [
            "Agriculture / Environnement", 
            "BTP / Construction / Maintenance", 
            "Tourisme / Hôtellerie / Restauration", 
            "Informatique / Nouvelles technologies / Télécommunication", 
            "Artisanat / Mode / Design", 
            "Santé / Social / Aide à la personne", 
            "Transport / Logistique", 
            "Industrie / Énergie", 
            "Commerce / Vente / Marketing", 
            "Administration / Comptabilité / Gestion", 
            "Enseignement / Formation / Langues", 
            "Information / Média / Communication"
        ],
        "type": "domains",
        "section": "2A. Tes domaines préférés",
        "multiple": True,
        "max_choices": 3
    },
    {
        "id": 20,
        "question": "Dans la vie de tous les jours, tu préfères:",
        "options": [
            "Planifier / organiser / gérer", 
            "Écouter / Conseiller les autres", 
            "Agir / créer / produire", 
            "Bricoler / fabriquer / réparer"
        ],
        "type": "daily_preference",
        "section": "2A. Découvrir les métiers"
    },
    {
        "id": 21,
        "question": "L'environnement de travail qui te correspond le mieux:",
        "options": [
            "À l'extérieur", 
            "Dans un bureau", 
            "Dans une usine", 
            "Dans un atelier", 
            "Dans un laboratoire", 
            "Dans une boutique", 
            "À domicile"
        ],
        "type": "work_environment",
        "section": "2B. Environnement de travail"
    },
    
    # NOUVELLES QUESTIONS IMPORTANTES
    {
        "id": 22,
        "question": "Comment gères-tu le stress et la pression?",
        "options": [
            "Je reste calme et réfléchi", 
            "Je demande de l'aide", 
            "Je m'organise mieux", 
            "J'ai du mal à gérer",
            "Ça me motive"
        ],
        "type": "stress_management",
        "section": "2C. Gestion du stress"
    },
    {
        "id": 23,
        "question": "Quelle est ta principale source de motivation?",
        "options": [
            "Réussir financièrement",
            "Aider les autres", 
            "Être reconnu(e)",
            "Apprendre constamment",
            "Avoir du temps libre",
            "Créer quelque chose"
        ],
        "type": "main_motivation",
        "section": "2C. Motivations profondes"
    },
    {
        "id": 24,
        "question": "Ton niveau de confiance en toi pour apprendre un nouveau métier:",
        "options": [
            "Très confiant(e)", 
            "Plutôt confiant(e)", 
            "Moyennement confiant(e)", 
            "Pas très confiant(e)",
            "Ça dépend du domaine"
        ],
        "type": "self_confidence",
        "section": "2C. Confiance en soi"
    },
    {
        "id": 25,
        "question": "Quel type d'horaires préfères-tu?",
        "options": [
            "Horaires fixes (9h-17h)", 
            "Horaires flexibles", 
            "Travail de nuit", 
            "Week-ends inclus",
            "Temps partiel"
        ],
        "type": "schedule_preference",
        "section": "2C. Préférences horaires"
    },
    {
        "id": 26,
        "question": "Ton rapport à l'autorité:",
        "options": [
            "J'aime recevoir des directives claires",
            "Je préfère l'autonomie", 
            "J'aime diriger les autres", 
            "Je fonctionne bien en équipe égalitaire",
            "Ça dépend du contexte"
        ],
        "type": "authority_relationship", 
        "section": "2C. Relation à l'autorité"
    },
    
    # SECTION 3: Formation - Questions réorganisées
    {
        "id": 27,
        "question": "Quelle durée de formation préfères-tu?",
        "options": ["Moins de 6 mois", "6 à 12 mois", "Plus d'un an"],
        "type": "training_duration",
        "section": "3A. Type de formation recherchée"
    },
    {
        "id": 28,
        "question": "Préférence de format:",
        "options": ["Présentiel", "À distance", "Hybride"],
        "type": "training_format",
        "section": "3A. Type de formation recherchée"
    },
    {
        "id": 29,
        "question": "Tes compétences actuelles à valoriser (choix multiples):",
        "options": [
            "Informatique", 
            "Langues", 
            "Travail manuel / artistique", 
            "Communication", 
            "Calcul", 
            "Organisation"
        ],
        "type": "current_skills",
        "section": "3B. Compétences actuelles",
        "multiple": True,
        "max_choices": 4
    },
    
    # SECTION 4: Questions sur l'emploi et le marché du travail
    {
        "id": 30,
        "question": "Accepterais-tu un stage non rémunéré pour acquérir de l'expérience?",
        "options": ["Oui, sans problème", "Seulement si c'est court", "Non, j'ai besoin d'un revenu", "Ça dépend du domaine"],
        "type": "internship_acceptance",
        "section": "4A. Acceptation stage"
    },
    {
        "id": 31,
        "question": "Ton niveau en français:",
        "options": ["Excellent", "Bon", "Moyen", "Faible"],
        "type": "french_level",
        "section": "4B. Compétences linguistiques"
    },
    {
        "id": 32,
        "question": "Ton niveau en arabe:",
        "options": ["Excellent", "Bon", "Moyen", "Faible"],
        "type": "arabic_level", 
        "section": "4B. Compétences linguistiques"
    },
    {
        "id": 33,
        "question": "Ton niveau en anglais:",
        "options": ["Excellent", "Bon", "Moyen", "Faible"],
        "type": "english_level",
        "section": "4B. Compétences linguistiques"
    }
]

# Base de données des métiers - Basée sur RTMC (https://rtmc.emploi.nat.tn/)
metiers_database = {
    "informatique": [
        {"nom": "Technicien en informatique", "description": "Maintenance et réparation des équipements informatiques", "niveau": "BTP/CAP Informatique", "secteur": "Technologies de l'information", "rtmc_code": "INF001"},
        {"nom": "Développeur web", "description": "Conception et développement de sites internet", "niveau": "BTS/Licence professionnelle", "secteur": "Technologies de l'information", "rtmc_code": "INF002"},
        {"nom": "Technicien réseau", "description": "Installation et maintenance des réseaux informatiques", "niveau": "BTS Réseaux", "secteur": "Télécommunications", "rtmc_code": "INF003"},
        {"nom": "Assistant bureautique", "description": "Soutien administratif avec outils informatiques", "niveau": "Formation courte (3-6 mois)", "secteur": "Administration", "rtmc_code": "ADM001"},
        {"nom": "Opérateur de saisie", "description": "Saisie et traitement de données informatiques", "niveau": "Formation de base", "secteur": "Services aux entreprises", "rtmc_code": "SER001"}
    ],
    "artisanat": [
        {"nom": "Coiffeur/Coiffeuse", "description": "Coupe, coiffage et soins capillaires", "niveau": "CAP Coiffure", "secteur": "Services à la personne", "rtmc_code": "ART001"},
        {"nom": "Mécanicien automobile", "description": "Réparation et entretien de véhicules", "niveau": "CAP/BEP Mécanique", "secteur": "Transport et maintenance", "rtmc_code": "TRA001"},
        {"nom": "Plombier", "description": "Installation et réparation de canalisations", "niveau": "CAP Plomberie", "secteur": "Bâtiment et travaux publics", "rtmc_code": "BTP001"},
        {"nom": "Pâtissier", "description": "Préparation de pâtisseries et desserts", "niveau": "CAP Pâtisserie", "secteur": "Hôtellerie-restauration", "rtmc_code": "HOR001"},
        {"nom": "Menuisier", "description": "Fabrication et montage d'ouvrages en bois", "niveau": "CAP Menuiserie", "secteur": "Artisanat du bois", "rtmc_code": "ART002"},
        {"nom": "Maroquinier", "description": "Confection d'articles en cuir", "niveau": "Formation artisanale", "secteur": "Artisanat traditionnel", "rtmc_code": "ART003"}
    ],
    "service": [
        {"nom": "Agent de sécurité", "description": "Surveillance et protection des biens et personnes", "niveau": "Formation agréée (3 mois)", "secteur": "Sécurité privée", "rtmc_code": "SEC001"},
        {"nom": "Vendeur/Vendeuse", "description": "Vente de produits en magasin", "niveau": "Formation courte", "secteur": "Commerce de détail", "rtmc_code": "COM001"},
        {"nom": "Serveur/Serveuse", "description": "Service en salle de restaurant", "niveau": "Formation courte", "secteur": "Hôtellerie-restauration", "rtmc_code": "HOR002"},
        {"nom": "Chauffeur de taxi", "description": "Transport de personnes en taxi", "niveau": "Permis transport + carte professionnelle", "secteur": "Transport de personnes", "rtmc_code": "TRA002"},
        {"nom": "Agent d'accueil", "description": "Accueil et orientation du public", "niveau": "Formation courte", "secteur": "Services aux entreprises", "rtmc_code": "SER002"},
        {"nom": "Femme de ménage", "description": "Nettoyage et entretien des locaux", "niveau": "Aucun diplôme requis", "secteur": "Services aux particuliers", "rtmc_code": "SER003"}
    ],
    "technique": [
        {"nom": "Électricien du bâtiment", "description": "Installation électrique résidentielle et tertiaire", "niveau": "CAP Électricité", "secteur": "Bâtiment et travaux publics", "rtmc_code": "BTP002"},
        {"nom": "Soudeur", "description": "Assemblage de pièces métalliques par soudage", "niveau": "CAP Soudure", "secteur": "Métallurgie et sidérurgie", "rtmc_code": "IND001"},
        {"nom": "Maçon", "description": "Construction de murs et structures en béton", "niveau": "CAP Maçonnerie", "secteur": "Bâtiment et travaux publics", "rtmc_code": "BTP003"},
        {"nom": "Peintre en bâtiment", "description": "Application de peintures et revêtements", "niveau": "CAP Peinture", "secteur": "Bâtiment et travaux publics", "rtmc_code": "BTP004"},
        {"nom": "Jardinier-paysagiste", "description": "Création et entretien d'espaces verts", "niveau": "CAP Espaces verts", "secteur": "Agriculture et espaces verts", "rtmc_code": "AGR001"},
        {"nom": "Carreleur", "description": "Pose de carrelages et revêtements sols/murs", "niveau": "CAP Carrelage", "secteur": "Bâtiment et travaux publics", "rtmc_code": "BTP005"}
    ],
    "textile": [
        {"nom": "Couturier/Couturière", "description": "Confection de vêtements sur mesure", "niveau": "CAP Couture", "secteur": "Textile et habillement", "rtmc_code": "TEX001"},
        {"nom": "Modéliste", "description": "Création de patrons et modèles de vêtements", "niveau": "BTS Mode et textile", "secteur": "Textile et habillement", "rtmc_code": "TEX002"},
        {"nom": "Brodeur/Brodeuse", "description": "Décoration textile par broderie traditionnelle", "niveau": "Formation artisanale", "secteur": "Artisanat traditionnel", "rtmc_code": "ART004"},
        {"nom": "Opérateur de confection", "description": "Assemblage industriel de vêtements", "niveau": "Formation courte", "secteur": "Industrie textile", "rtmc_code": "TEX003"}
    ],
    "agriculture": [
        {"nom": "Ouvrier agricole", "description": "Travaux de culture et d'élevage", "niveau": "Formation de base", "secteur": "Agriculture", "rtmc_code": "AGR002"},
        {"nom": "Apiculteur", "description": "Élevage d'abeilles et production de miel", "niveau": "Formation spécialisée", "secteur": "Agriculture", "rtmc_code": "AGR003"},
        {"nom": "Berger", "description": "Élevage et garde de troupeaux", "niveau": "Formation pratique", "secteur": "Élevage", "rtmc_code": "AGR004"}
    ],
    "social": [
        {"nom": "Aide à domicile", "description": "Assistance aux personnes âgées ou dépendantes", "niveau": "Formation courte", "secteur": "Services à la personne", "rtmc_code": "SOC001"},
        {"nom": "Garde d'enfants", "description": "Surveillance et animation d'enfants", "niveau": "Formation courte", "secteur": "Services à la personne", "rtmc_code": "SOC002"},
        {"nom": "Assistant social", "description": "Accompagnement social des familles", "niveau": "Diplôme universitaire", "secteur": "Action sociale", "rtmc_code": "SOC003"}
    ]
}

# Base de données des formations professionnelles en Tunisie
formations_database = {
    "informatique": [
        {"nom": "Centres ANETI - Informatique de base", "durée": "3-6 mois", "lieu": "Tunis, Sfax, Sousse"},
        {"nom": "Gomycode - Développement Web", "durée": "6 mois", "lieu": "Tunis, Sfax"},
        {"nom": "Re:Coded - Programmation", "durée": "8 mois", "lieu": "Tunis"}
    ],
    "artisanat": [
        {"nom": "Centres de Formation Professionnelle - Coiffure", "durée": "1-2 ans", "lieu": "Toutes les régions"},
        {"nom": "CNFCPP - Mécanique Auto", "durée": "1-2 ans", "lieu": "Tunis, Sfax, Gabès"},
        {"nom": "Centres sectoriels - Pâtisserie", "durée": "1 an", "lieu": "Principales villes"},
        {"nom": "Formation Plomberie", "durée": "6 mois-1 an", "lieu": "Centres régionaux"}
    ],
    "service": [
        {"nom": "Formation Agent Sécurité", "durée": "1-3 mois", "lieu": "Centres agréés"},
        {"nom": "Formation Vente et Commerce", "durée": "3-6 mois", "lieu": "ANETI, centres privés"},
        {"nom": "Permis Transport Public", "durée": "1 mois", "lieu": "Auto-écoles agréées"}
    ],
    "technique": [
        {"nom": "CNFCPP - Électricité Bâtiment", "durée": "1-2 ans", "lieu": "Centres régionaux"},
        {"nom": "Formation Soudure", "durée": "6 mois-1 an", "lieu": "Centres techniques"},
        {"nom": "Formation BTP", "durée": "6 mois-2 ans", "lieu": "Centres sectoriels"},
        {"nom": "Jardinage et Paysagisme", "durée": "3-6 mois", "lieu": "Centres agricoles"}
    ],
    "textile": [
        {"nom": "OTD - Confection", "durée": "6 mois-2 ans", "lieu": "Monastir, Sfax, Tunis"},
        {"nom": "Centres artisanaux - Couture", "durée": "1-2 ans", "lieu": "Toutes régions"},
        {"nom": "Formation Broderie traditionnelle", "durée": "6 mois-1 an", "lieu": "Centres patrimoine"}
    ]
}

# Base de données des offres d'emploi - Métiers accessibles sans diplôme universitaire
offres_emploi = [
    {"titre": "Mécanicien auto", "entreprise": "Garage Central", "lieu": "Tunis", "type": "CDI"},
    {"titre": "Coiffeur/Coiffeuse", "entreprise": "Salon Beauté", "lieu": "Sfax", "type": "CDI"},
    {"titre": "Agent de sécurité", "entreprise": "SecuriGuard", "lieu": "Sousse", "type": "CDD"},
    {"titre": "Vendeur magasin", "entreprise": "Magasin Général", "lieu": "Monastir", "type": "CDI"},
    {"titre": "Plombier", "entreprise": "Bâti Services", "lieu": "Nabeul", "type": "Freelance"},
    {"titre": "Couturière", "entreprise": "Atelier Mode", "lieu": "Mahdia", "type": "CDI"},
    {"titre": "Électricien", "entreprise": "ElectroTech", "lieu": "Gabès", "type": "CDI"},
    {"titre": "Serveur", "entreprise": "Restaurant Délice", "lieu": "Bizerte", "type": "CDD"}
]

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/questionnaire')
def questionnaire():
    return render_template('questionnaire.html', questions=questions_psychotechniques)

@app.route('/chat')
def chat():
    return render_template('chat.html')

@app.route('/formations')
def formations():
    return render_template('formations.html', formations=formations_database)

@app.route('/emplois')
def emplois():
    return render_template('emplois.html', offres=offres_emploi)

@app.route('/api/analyze', methods=['POST'])
def analyze_responses():
    responses = request.json.get('responses', [])
    session_id = request.json.get('session_id', str(uuid.uuid4()))
    candidate_info = request.json.get('candidate_info', {})
    
    # Analyser le profil utilisateur de base
    profil = {
        'genre': None,
        'age': None,
        'education': None,
        'ville': None,
        'passion': None,
        'style_travail': None,
        'personnalite': None,
        'aspirations': None,
        'valeurs': None,
        'mobilite': None
    }
    
    # Extraire les réponses de base
    if len(responses) >= 4:
        profil['genre'] = questions_psychotechniques[0]['options'][responses[0]] if responses[0] < len(questions_psychotechniques[0]['options']) else None
        profil['age'] = questions_psychotechniques[1]['options'][responses[1]] if responses[1] < len(questions_psychotechniques[1]['options']) else None
        profil['education'] = questions_psychotechniques[2]['options'][responses[2]] if responses[2] < len(questions_psychotechniques[2]['options']) else None
        profil['ville'] = questions_psychotechniques[3]['options'][responses[3]] if responses[3] < len(questions_psychotechniques[3]['options']) else None
    
    # Extraire les réponses sur la personnalité et les préférences
    if len(responses) >= 21:
        profil['passion'] = questions_psychotechniques[4]['options'][responses[4]] if responses[4] < len(questions_psychotechniques[4]['options']) else None
        profil['style_travail'] = questions_psychotechniques[6]['options'][responses[6]] if responses[6] < len(questions_psychotechniques[6]['options']) else None
        profil['personnalite'] = questions_psychotechniques[7]['options'][responses[7]] if responses[7] < len(questions_psychotechniques[7]['options']) else None
        profil['aspirations'] = questions_psychotechniques[11]['options'][responses[11]] if responses[11] < len(questions_psychotechniques[11]['options']) else None
        profil['valeurs'] = questions_psychotechniques[12]['options'][responses[12]] if responses[12] < len(questions_psychotechniques[12]['options']) else None
        profil['mobilite'] = questions_psychotechniques[17]['options'][responses[17]] if responses[17] < len(questions_psychotechniques[17]['options']) else None
    
    # Analyse RIASEC enrichie et style de décision
    scores_riasec = analyser_riasec_enrichi(responses)
    style_decision = analyser_profil_decision(responses)
    
    # Déterminer le profil RIASEC dominant
    profil_dominant = max(scores_riasec.items(), key=lambda x: x[1])[0]
    
    # Mapper les profils RIASEC vers les domaines RTMC
    riasec_to_rtmc_sectors = {
        'realistic': ['Bâtiment et travaux publics', 'Transport et maintenance', 'Agriculture'],
        'investigative': ['Technologies de l\'information', 'Télécommunications'],
        'artistic': ['Artisanat traditionnel', 'Textile et habillement'],
        'social': ['Services à la personne', 'Action sociale', 'Hôtellerie-restauration'],
        'enterprising': ['Commerce de détail', 'Services aux entreprises'],
        'conventional': ['Administration', 'Services aux entreprises']
    }
    
    # Récupérer les métiers RTMC recommandés
    sectors_rtmc = riasec_to_rtmc_sectors.get(profil_dominant, ['Commerce de détail'])
    metiers_rtmc_recommandes = []
    
    for sector in sectors_rtmc:
        metiers_rtmc_recommandes.extend(get_metiers_by_rtmc_sector(sector))
    
    # Limiter à 5 métiers les plus pertinents
    metiers_rtmc_recommandes = metiers_rtmc_recommandes[:5]
    
    # Garder la compatibilité avec l'ancien système
    domaine_recommande = {
        'realistic': 'technique',
        'investigative': 'informatique',
        'artistic': 'textile',
        'social': 'social',
        'enterprising': 'service',
        'conventional': 'service'
    }.get(profil_dominant, 'service')
    
    formations_recommandees = formations_database.get(domaine_recommande, formations_database.get('informatique', []))
    
    # Message personnalisé avec référence RTMC et TE QUAERO
    message = f"TE QUAERO - Profil analysé selon RTMC: {profil['genre']} de {profil['age']}, niveau {profil['education']}, basé(e) à {profil['ville']}. "
    message += f"Profil RIASEC dominant: {profil_dominant.title()}. "
    if profil['passion']:
        message += f"Passionné(e) par: {profil['passion']}. "
    message += f"Secteurs RTMC recommandés: {', '.join(sectors_rtmc[:2])}."
    
    # Analyser les nouvelles dimensions
    stress_management = analyser_gestion_stress(responses)
    confidence_level = analyser_niveau_confiance(responses)
    motivation_profile = analyser_motivation_profonde(responses)
    language_skills = analyser_competences_linguistiques(responses)
    
    # NOUVELLES ANALYSES PNL
    profil_pnl = analyser_profil_pnl(responses)
    compatibilite_pnl_riasec = analyser_compatibilite_pnl_riasec(profil_pnl, profil_dominant)
    plan_developpement = generer_plan_developpement_pnl(profil_pnl, compatibilite_pnl_riasec)
    
    # Enrichir le message avec les données PNL
    message += f" Profil PNL: Canal {profil_pnl['canal_sensoriel']}, {profil_pnl['strategie_motivation']}, {profil_pnl['systeme_reference']}."
    message += f" Compatibilité PNL-RIASEC: {compatibilite_pnl_riasec['score']}%."
    
    result = {
        'session_id': session_id,
        'profil': profil,
        'riasec_scores': scores_riasec,
        'profil_dominant': profil_dominant,
        'style_decision': style_decision,
        'domaine': domaine_recommande,
        'metiers': metiers_rtmc_recommandes,  # Métiers RTMC
        'metiers_rtmc': metiers_rtmc_recommandes,  # Référence explicite RTMC
        'secteurs_rtmc': sectors_rtmc,
        'formations': formations_recommandees,
        'message': message,
        'conseils': generer_conseils_personnalises_rtmc(profil_dominant, profil, style_decision, sectors_rtmc),
        'stress_management': stress_management,
        'confidence_level': confidence_level,
        'motivation_profile': motivation_profile,
        'language_skills': language_skills,
        'score_total': calculer_score_compatibilite(scores_riasec, profil_dominant),
        'rtmc_reference': f"Analyse basée sur RTMC - https://rtmc.emploi.nat.tn/",
        # NOUVELLES DONNÉES PNL
        'profil_pnl': profil_pnl,
        'compatibilite_pnl_riasec': compatibilite_pnl_riasec,
        'plan_developpement_pnl': plan_developpement,
        'score_pnl_riasec': compatibilite_pnl_riasec['score'],
        'methodologie': 'RIASEC + PNL + RTMC - Analyse psychotechnique enrichie'
    }
    
    # Sauvegarder dans la base de données
    save_candidate_response(session_id, responses, result, candidate_info)
    update_statistics()
    
    return jsonify(result)

def analyser_profil_decision(responses):
    """Analyser le style de décision basé sur les questions 16, 17, 18"""
    styles_decision = {
        'authentique': 0,
        'rationnel': 0,
        'spontane': 0,
        'engage': 0,
        'inspire': 0,
        'transporte': 0,
        'opportun': 0
    }
    
    # Mapper les réponses aux styles
    style_mapping = [
        'authentique', 'rationnel', 'spontane', 'engage', 
        'inspire', 'transporte', 'opportun'
    ]
    
    # Analyser les questions 16, 17, 18 (indices 15, 16, 17)
    for q_index in [15, 16, 17]:
        if q_index < len(responses) and responses[q_index] < len(style_mapping):
            style = style_mapping[responses[q_index]]
            styles_decision[style] += 1
    
    # Trouver le style dominant
    style_dominant = max(styles_decision.items(), key=lambda x: x[1])
    return style_dominant[0] if style_dominant[1] >= 2 else 'mixte'

def analyser_riasec_enrichi(responses):
    """Analyse RIASEC enrichie avec les nouvelles questions"""
    scores_riasec = {
        'realistic': 0,
        'investigative': 0,
        'artistic': 0,
        'social': 0,
        'enterprising': 0,
        'conventional': 0
    }
    
    # Question 9 (profil personnalité - choix multiples)
    if len(responses) > 8:
        riasec_mapping_q9 = {
            0: 'realistic',      # construire, réparer
            1: 'investigative',  # comprendre, résoudre
            2: 'artistic',       # créer, imaginer
            3: 'social',         # aider, soigner
            4: 'enterprising',   # convaincre, décider
            5: 'conventional'    # organiser, planifier
        }
        # Cette question permet choix multiples, donc on additionne
        if responses[8] in riasec_mapping_q9:
            scores_riasec[riasec_mapping_q9[responses[8]]] += 3
    
    # Question 14 (préférence RIASEC)
    if len(responses) > 13:
        riasec_mapping_q14 = {
            0: 'realistic',      # mains, réparer
            1: 'investigative',  # problèmes, analyser
            2: 'artistic',       # créer, dessiner
            3: 'social',         # aider, enseigner
            4: 'enterprising',   # convaincre, diriger
            5: 'conventional'    # organiser, gérer
        }
        if responses[13] in riasec_mapping_q14:
            scores_riasec[riasec_mapping_q14[responses[13]]] += 3
    
    # Question 15 (intérêts - choix multiples)
    if len(responses) > 14:
        interest_mapping = {
            0: 'social',         # sport collectif
            1: 'realistic',      # sport individuel
            2: 'artistic',       # dessin et art
            3: 'artistic',       # musique
            4: 'realistic',      # randonnée
            5: 'investigative',  # jeux vidéo
            6: 'realistic',      # bricolage
            7: 'realistic',      # jardinage
            8: 'enterprising',   # réseaux sociaux
            9: 'artistic',       # lecture/écriture
            10: 'social'         # aider les autres
        }
        if responses[14] in interest_mapping:
            scores_riasec[interest_mapping[responses[14]]] += 1
    
    # Question 19 (domaines préférés)
    if len(responses) > 18:
        domain_mapping = {
            0: 'realistic',      # agriculture
            1: 'realistic',      # BTP
            2: 'social',         # tourisme
            3: 'investigative',  # informatique
            4: 'artistic',       # artisanat
            5: 'social',         # santé/social
            6: 'conventional',   # transport
            7: 'realistic',      # industrie
            8: 'enterprising',   # commerce
            9: 'conventional',   # administration
            10: 'social',        # enseignement
            11: 'artistic'       # média
        }
        if responses[18] in domain_mapping:
            scores_riasec[domain_mapping[responses[18]]] += 2


def generer_conseils_personnalises_rtmc(profil_dominant, profil, style_decision=None, secteurs_rtmc=[]):
    """Générer des conseils personnalisés avec référence RTMC"""
    conseils_base = {
        'realistic': [
            "Selon RTMC, tu es fait(e) pour les métiers techniques et manuels",
            "Les secteurs BTP, transport et agriculture offrent de bonnes opportunités",
            "Formation pratique recommandée selon les standards RTMC"
        ],
        'investigative': [
            "RTMC identifie un fort potentiel dans les technologies",
            "Secteur IT et télécommunications en forte demande selon RTMC",
            "Formations certifiantes technologiques prioritaires"
        ],
        'artistic': [
            "Profil créatif valorisé dans le secteur artisanal tunisien (RTMC)",
            "Textile et artisanat traditionnel : secteurs d'excellence selon RTMC",
            "Formation artistique avec débouchés professionnels identifiés"
        ],
        'social': [
            "RTMC confirme tes aptitudes pour les services à la personne",
            "Secteurs social et hôtellerie en développement constant",
            "Formation relationnelle recommandée selon RTMC"
        ],
        'enterprising': [
            "Potentiel commercial confirmé par l'analyse RTMC",
            "Commerce et services aux entreprises : secteurs porteurs",
            "Formation business et entrepreneuriat selon RTMC"
        ],
        'conventional': [
            "Aptitudes administratives valorisées selon RTMC",
            "Secteur services aux entreprises et administration publique",
            "Formation gestion et organisation selon standards RTMC"
        ]
    }
    
    conseils = conseils_base.get(profil_dominant, ["Continue à explorer selon RTMC"])
    
    # Ajouter conseil spécifique aux secteurs RTMC
    if secteurs_rtmc:
        conseils.append(f"Secteurs RTMC prioritaires pour toi: {', '.join(secteurs_rtmc[:2])}")
    
    return conseils

@app.route('/api/rtmc/search', methods=['POST'])
def search_rtmc_metiers():
    """API pour rechercher dans la base RTMC"""
    query = request.json.get('query', '').lower()
    sector = request.json.get('sector', '')
    
    results = []
    
    # Recherche dans tous les métiers
    for domaine, metiers in metiers_database.items():
        for metier in metiers:
            # Recherche par nom, description ou secteur
            if (query in metier['nom'].lower() or 
                query in metier['description'].lower() or 
                query in metier['secteur'].lower() or
                (sector and sector.lower() in metier['secteur'].lower())):
                
                results.append({
                    'metier': metier,
                    'domaine': domaine,
                    'match_score': calculate_match_score(query, metier)
                })
    
    # Trier par pertinence
    results.sort(key=lambda x: x['match_score'], reverse=True)
    
    return jsonify({
        'results': results[:10],  # Top 10 résultats
        'total': len(results),
        'query': query,
        'rtmc_reference': "https://rtmc.emploi.nat.tn/"
    })

def calculate_match_score(query, metier):
    """Calculer un score de pertinence pour la recherche"""
    score = 0
    query_words = query.split()
    
    for word in query_words:
        if word in metier['nom'].lower():
            score += 10
        if word in metier['description'].lower():
            score += 5
        if word in metier['secteur'].lower():
            score += 3
        if word in metier['niveau'].lower():
            score += 2
    
    return score

@app.route('/api/rtmc/sectors')
def get_rtmc_sectors():
    """Récupérer tous les secteurs RTMC disponibles"""
    sectors = set()
    
    for domaine, metiers in metiers_database.items():
        for metier in metiers:
            sectors.add(metier['secteur'])
    
    return jsonify({
        'sectors': sorted(list(sectors)),
        'total': len(sectors),
        'rtmc_reference': "https://rtmc.emploi.nat.tn/"
    })

@app.route('/api/rtmc/metier/<rtmc_code>')
def get_metier_by_code(rtmc_code):
    """Récupérer un métier spécifique par son code RTMC"""
    
    for domaine, metiers in metiers_database.items():
        for metier in metiers:
            if metier.get('rtmc_code') == rtmc_code:
                # Récupérer les formations associées
                formations_associees = formations_database.get(domaine, [])
                
                return jsonify({
                    'metier': metier,
                    'domaine': domaine,
                    'formations': formations_associees,
                    'rtmc_reference': f"https://rtmc.emploi.nat.tn/ - Code: {rtmc_code}"
                })
    
    return jsonify({'error': 'Métier non trouvé', 'rtmc_code': rtmc_code}), 404


    
    return scores_riasec

def analyser_gestion_stress(responses):
    """Analyser la gestion du stress (question 22)"""
    if len(responses) > 21:
        stress_responses = {
            0: "Excellente gestion du stress",
            1: "Bon esprit d'équipe", 
            2: "Bonnes capacités d'organisation",
            3: "Besoin d'accompagnement",
            4: "Travaille bien sous pression"
        }
        return stress_responses.get(responses[21], "Non évalué")
    return "Non évalué"

def analyser_niveau_confiance(responses):
    """Analyser le niveau de confiance en soi (question 24)"""
    if len(responses) > 23:
        confidence_levels = {
            0: "Très confiant", 1: "Confiant", 2: "Modéré", 
            3: "À développer", 4: "Variable"
        }
        return confidence_levels.get(responses[23], "Non évalué")
    return "Non évalué"

def analyser_motivation_profonde(responses):
    """Analyser la motivation principale (question 23)"""
    if len(responses) > 22:
        motivations = {
            0: "Orienté argent", 1: "Orienté social", 2: "Orienté reconnaissance",
            3: "Orienté apprentissage", 4: "Orienté équilibre", 5: "Orienté création"
        }
        return motivations.get(responses[22], "Non évalué")
    return "Non évalué"

def analyser_competences_linguistiques(responses):
    """Analyser les compétences linguistiques (questions 31-33)"""
    languages = {}
    if len(responses) > 30:
        levels = ["Faible", "Moyen", "Bon", "Excellent"]
        languages['français'] = levels[min(responses[30], 3)] if responses[30] < 4 else "Non évalué"
    if len(responses) > 31:
        levels = ["Faible", "Moyen", "Bon", "Excellent"]
        languages['arabe'] = levels[min(responses[31], 3)] if responses[31] < 4 else "Non évalué"
    if len(responses) > 32:
        levels = ["Faible", "Moyen", "Bon", "Excellent"]
        languages['anglais'] = levels[min(responses[32], 3)] if responses[32] < 4 else "Non évalué"
    return languages

def analyser_profil_pnl(responses):
    """Analyser le profil PNL complet du candidat"""
    profil_pnl = {
        'canal_sensoriel': 'Non évalué',
        'strategie_motivation': 'Non évalué',
        'systeme_reference': 'Non évalué',
        'gestion_temps': 'Non évalué',
        'focus_attention': 'Non évalué',
        'niveau_detail': 'Non évalué',
        'style_communication': 'Non évalué',
        'adaptation_changement': 'Non évalué',
        'orientation_temporelle': 'Non évalué',
        'mode_traitement': 'Non évalué',
        'pattern_relationnel': 'Non évalué',
        'gestion_emotionnelle': 'Non évalué',
        'perception_autorite': 'Non évalué',
        'strategie_influence': 'Non évalué',
        'attitude_risque': 'Non évalué',
        'organisation_mentale': 'Non évalué',
        'ancrage_apprentissage': 'Non évalué'
    }
    
    # Question 34 - Canal sensoriel (index 33)
    if len(responses) > 33:
        canaux = ["Visuel", "Auditif", "Kinesthésique", "Lecture/Écriture"]
        profil_pnl['canal_sensoriel'] = canaux[min(responses[33], 3)]
    
    # Question 35 - Stratégie motivation (index 34)
    if len(responses) > 34:
        strategies = ["Évitement", "Recherche", "Mixte"]
        profil_pnl['strategie_motivation'] = strategies[min(responses[34], 2)]
    
    # Question 36 - Système référence (index 35)
    if len(responses) > 35:
        references = ["Référence interne", "Référence externe", "Mixte"]
        profil_pnl['systeme_reference'] = references[min(responses[35], 2)]
    
    # Question 37 - Gestion temps (index 36)
    if len(responses) > 36:
        temps = ["Dans le temps", "À travers le temps", "Flexible"]
        profil_pnl['gestion_temps'] = temps[min(responses[36], 2)]
    
    # Question 38 - Focus attention (index 37)
    if len(responses) > 37:
        focus = ["Mono-focus", "Multi-focus", "Adaptable"]
        profil_pnl['focus_attention'] = focus[min(responses[37], 2)]
    
    # Question 39 - Niveau détail (index 38)
    if len(responses) > 38:
        details = ["Global", "Spécifique", "Équilibré"]
        profil_pnl['niveau_detail'] = details[min(responses[38], 2)]
    
    # Question 40 - Style communication (index 39)
    if len(responses) > 39:
        styles = ["Assertif", "Coopératif", "Adaptable"]
        profil_pnl['style_communication'] = styles[min(responses[39], 2)]
    
    # Question 41 - Adaptation changement (index 40)
    if len(responses) > 40:
        adaptations = ["Orienté opportunités", "Orienté stabilité", "Adaptatif"]
        profil_pnl['adaptation_changement'] = adaptations[min(responses[40], 2)]
    
    # Question 42 - Orientation temporelle (index 41)
    if len(responses) > 41:
        orientations = ["Orienté passé", "Orienté présent", "Orienté futur", "Multi-temporel"]
        profil_pnl['orientation_temporelle'] = orientations[min(responses[41], 3)]
    
    # Question 43 - Mode traitement (index 42)
    if len(responses) > 42:
        modes = ["Séquentiel", "Aléatoire", "Mixte"]
        profil_pnl['mode_traitement'] = modes[min(responses[42], 2)]
    
    # Question 44 - Pattern relationnel (index 43)
    if len(responses) > 43:
        patterns = ["Similitudes", "Différences", "Mixte"]
        profil_pnl['pattern_relationnel'] = patterns[min(responses[43], 2)]
    
    # Question 45 - Gestion émotionnelle (index 44)
    if len(responses) > 44:
        gestions = ["Rationnel", "Émotionnel", "Recherche soutien", "Introspectif"]
        profil_pnl['gestion_emotionnelle'] = gestions[min(responses[44], 3)]
    
    # Question 46 - Perception autorité (index 45)
    if len(responses) > 45:
        perceptions = ["Respectueux", "Questionneur", "Adaptatif", "Égalitaire"]
        profil_pnl['perception_autorite'] = perceptions[min(responses[45], 3)]
    
    # Question 47 - Stratégie influence (index 46)
    if len(responses) > 46:
        strategies = ["Logique", "Émotionnelle", "Exemplaire", "Adaptative"]
        profil_pnl['strategie_influence'] = strategies[min(responses[46], 3)]
    
    # Question 48 - Attitude risque (index 47)
    if len(responses) > 47:
        attitudes = ["Prudent", "Analytique", "Intuitif", "Consultatif"]
        profil_pnl['attitude_risque'] = attitudes[min(responses[47], 3)]
    
    # Question 49 - Organisation mentale (index 48)
    if len(responses) > 48:
        organisations = ["Structuré", "Créatif", "Pragmatique", "Variable"]
        profil_pnl['organisation_mentale'] = organisations[min(responses[48], 3)]
    
    # Question 50 - Ancrage apprentissage (index 49)
    if len(responses) > 49:
        ancrages = ["Écrit", "Oral", "Kinesthésique", "Visuel-associatif"]
        profil_pnl['ancrage_apprentissage'] = ancrages[min(responses[49], 3)]
    
    return profil_pnl

def analyser_compatibilite_pnl_riasec(profil_pnl, profil_riasec_dominant):
    """Analyser la compatibilité entre profil PNL et RIASEC pour optimiser les recommandations"""
    
    # Matrices de compatibilité PNL x RIASEC enrichies
    compatibilites = {
        'realistic': {
            'canal_optimal': ['Kinesthésique', 'Visuel'],
            'motivation_optimal': ['Recherche', 'Évitement'],
            'reference_optimal': ['Référence interne'],
            'focus_optimal': ['Mono-focus'],
            'detail_optimal': ['Spécifique'],
            'communication_optimal': ['Assertif'],
            'adaptation_optimal': ['Orienté stabilité'],
            'traitement_optimal': ['Séquentiel'],
            'relationnel_optimal': ['Similitudes'],
            'autorite_optimal': ['Respectueux', 'Adaptatif'],
            'risque_optimal': ['Prudent', 'Analytique']
        },
        'investigative': {
            'canal_optimal': ['Lecture/Écriture', 'Visuel'],
            'motivation_optimal': ['Recherche'],
            'reference_optimal': ['Référence interne'],
            'focus_optimal': ['Mono-focus', 'Adaptable'],
            'detail_optimal': ['Spécifique', 'Global'],
            'communication_optimal': ['Adaptable'],
            'adaptation_optimal': ['Orienté opportunités', 'Adaptatif'],
            'traitement_optimal': ['Séquentiel', 'Mixte'],
            'relationnel_optimal': ['Différences', 'Mixte'],
            'autorite_optimal': ['Questionneur', 'Adaptatif'],
            'risque_optimal': ['Analytique']
        },
        'artistic': {
            'canal_optimal': ['Visuel', 'Kinesthésique'],
            'motivation_optimal': ['Recherche'],
            'reference_optimal': ['Référence interne', 'Mixte'],
            'focus_optimal': ['Multi-focus', 'Adaptable'],
            'detail_optimal': ['Global'],
            'communication_optimal': ['Adaptable', 'Coopératif'],
            'adaptation_optimal': ['Orienté opportunités'],
            'traitement_optimal': ['Aléatoire', 'Mixte'],
            'relationnel_optimal': ['Différences'],
            'autorite_optimal': ['Égalitaire', 'Questionneur'],
            'risque_optimal': ['Intuitif']
        },
        'social': {
            'canal_optimal': ['Auditif', 'Kinesthésique'],
            'motivation_optimal': ['Recherche'],
            'reference_optimal': ['Référence externe', 'Mixte'],
            'focus_optimal': ['Multi-focus'],
            'detail_optimal': ['Global', 'Équilibré'],
            'communication_optimal': ['Coopératif', 'Adaptable'],
            'adaptation_optimal': ['Adaptatif'],
            'traitement_optimal': ['Mixte'],
            'relationnel_optimal': ['Similitudes'],
            'autorite_optimal': ['Coopératif', 'Adaptatif'],
            'risque_optimal': ['Consultatif']
        },
        'enterprising': {
            'canal_optimal': ['Auditif', 'Visuel'],
            'motivation_optimal': ['Recherche'],
            'reference_optimal': ['Référence externe'],
            'focus_optimal': ['Multi-focus'],
            'detail_optimal': ['Global'],
            'communication_optimal': ['Assertif', 'Adaptable'],
            'adaptation_optimal': ['Orienté opportunités'],
            'traitement_optimal': ['Aléatoire', 'Mixte'],
            'relationnel_optimal': ['Différences'],
            'autorite_optimal': ['Questionneur', 'Respectueux'],
            'risque_optimal': ['Intuitif', 'Analytique']
        },
        'conventional': {
            'canal_optimal': ['Lecture/Écriture', 'Visuel'],
            'motivation_optimal': ['Évitement', 'Recherche'],
            'reference_optimal': ['Référence externe'],
            'focus_optimal': ['Mono-focus'],
            'detail_optimal': ['Spécifique'],
            'communication_optimal': ['Coopératif'],
            'adaptation_optimal': ['Orienté stabilité'],
            'traitement_optimal': ['Séquentiel'],
            'relationnel_optimal': ['Similitudes'],
            'autorite_optimal': ['Respectueux'],
            'risque_optimal': ['Prudent']
        }
    }
    
    # Calculer le score de compatibilité
    if profil_riasec_dominant not in compatibilites:
        return {'score': 50, 'recommandations': []}
    
    optimal = compatibilites[profil_riasec_dominant]
    score = 0
    total_criteres = 11  # Augmenté pour inclure les nouvelles dimensions
    recommandations = []
    
    # Vérifier chaque critère PNL de base
    if profil_pnl['canal_sensoriel'] in optimal['canal_optimal']:
        score += 1
    else:
        recommandations.append(f"Développer des compétences {optimal['canal_optimal'][0].lower()}")
    
    if profil_pnl['strategie_motivation'] in optimal['motivation_optimal']:
        score += 1
    
    if profil_pnl['systeme_reference'] in optimal['reference_optimal']:
        score += 1
    else:
        recommandations.append(f"Travailler sur {optimal['reference_optimal'][0].lower()}")
    
    if profil_pnl['focus_attention'] in optimal['focus_optimal']:
        score += 1
    
    if profil_pnl['niveau_detail'] in optimal['detail_optimal']:
        score += 1
    
    if profil_pnl['style_communication'] in optimal['communication_optimal']:
        score += 1
    else:
        recommandations.append(f"Développer un style de communication {optimal['communication_optimal'][0].lower()}")
    
    # Vérifier les nouvelles dimensions PNL
    if profil_pnl['adaptation_changement'] in optimal['adaptation_optimal']:
        score += 1
    
    if profil_pnl['mode_traitement'] in optimal['traitement_optimal']:
        score += 1
    
    if profil_pnl['pattern_relationnel'] in optimal['relationnel_optimal']:
        score += 1
    
    if profil_pnl['perception_autorite'] in optimal['autorite_optimal']:
        score += 1
    
    if profil_pnl['attitude_risque'] in optimal['risque_optimal']:
        score += 1
    
    score_pourcentage = int((score / total_criteres) * 100)
    
    return {
        'score': score_pourcentage,
        'recommandations': recommandations,
        'points_forts': score,
        'axes_amelioration': total_criteres - score
    }

def generer_plan_developpement_pnl(profil_pnl, compatibilite):
    """Générer un plan de développement personnel basé sur PNL"""
    plan = {
        'formation_recommandee': [],
        'exercices_pnl': [],
        'strategies_apprentissage': [],
        'conseil_carriere': []
    }
    
    # Recommandations selon canal sensoriel
    canal = profil_pnl['canal_sensoriel']
    if canal == 'Visuel':
        plan['strategies_apprentissage'].extend([
            "Utiliser des schémas et diagrammes lors de l'apprentissage",
            "Demander des supports visuels dans les formations",
            "Créer des mind maps pour organiser les informations"
        ])
    elif canal == 'Auditif':
        plan['strategies_apprentissage'].extend([
            "Participer à des formations avec discussions",
            "Utiliser des podcasts et audio pour apprendre",
            "Expliquer à voix haute ce que tu apprends"
        ])
    elif canal == 'Kinesthésique':
        plan['strategies_apprentissage'].extend([
            "Privilégier les formations pratiques et stages",
            "Apprendre en faisant et manipulant",
            "Prendre des pauses actives pendant l'étude"
        ])
    
    # Recommandations selon stratégie motivation
    if profil_pnl['strategie_motivation'] == 'Évitement':
        plan['conseil_carriere'].append(
            "Choisir des métiers avec sécurité de l'emploi et peu de risques"
        )
    elif profil_pnl['strategie_motivation'] == 'Recherche':
        plan['conseil_carriere'].append(
            "Viser des métiers avec objectifs clairs et opportunités d'avancement"
        )
    
    # Exercices PNL génériques
    plan['exercices_pnl'].extend([
        "Pratiquer la visualisation de réussite professionnelle",
        "Développer l'ancrage de confiance en soi",
        "Travailler sur la reformulation positive des objectifs"
    ])
    
    return plan

def calculer_score_compatibilite(scores_riasec, profil_dominant):
    """Calculer un score de compatibilité sur 100"""
    if not scores_riasec:
        return 50
    
    score_max = max(scores_riasec.values())
    score_total = sum(scores_riasec.values())
    
    if score_total == 0:
        return 50
    
    # Score basé sur la dominance du profil principal
    compatibilite = min(100, int((score_max / score_total) * 100))
    return compatibilite

def get_metiers_by_rtmc_sector(sector_name):
    """Récupérer les métiers par secteur RTMC"""
    metiers_par_secteur = []
    for domaine, metiers in metiers_database.items():
        for metier in metiers:
            if metier.get('secteur', '').lower() == sector_name.lower():
                metiers_par_secteur.append(metier)
    return metiers_par_secteur

def generer_conseils_personnalises(profil_dominant, profil, style_decision=None):
    conseils_base = {
        'realistic': [
            "Tu es fait(e) pour les métiers concrets et techniques",
            "Les formations en BTP, mécanique ou artisanat te conviendraient",
            "Les stages pratiques seront parfaits pour toi"
        ],
        'investigative': [
            "Ton esprit analytique est ta force",
            "Les domaines technologiques et scientifiques t'attendent",
            "Informatique, sciences ou recherche seraient idéaux"
        ],
        'artistic': [
            "Ta créativité est un atout majeur",
            "Explore les métiers du design, art et communication",
            "Les formations artistiques correspondent à ton profil"
        ],
        'social': [
            "Tu excelles dans les relations humaines",
            "Les métiers d'aide et d'accompagnement te correspondent",
            "Formations en social, santé ou enseignement à considérer"
        ],
        'enterprising': [
            "Tu as l'âme d'un leader",
            "Les métiers du commerce et de la gestion t'attendent",
            "Business, vente ou entrepreneuriat seraient parfaits"
        ],
        'conventional': [
            "Ton sens de l'organisation est remarquable",
            "Les métiers administratifs et de gestion te correspondent",
            "Comptabilité, administration ou logistique à explorer"
        ]
    }
    
    conseils = conseils_base.get(profil_dominant, ["Continue à explorer tes intérêts"])
    
    # Ajouter conseil basé sur style de décision
    if style_decision:
        style_conseils = {
            'rationnel': "Ton approche logique t'aidera dans les métiers techniques",
            'authentique': "Suis ton instinct, il te guidera vers le bon métier",
            'engage': "Cherche un métier qui a du sens pour toi et la société",
            'inspire': "Vise les métiers qui font rêver et inspirent",
            'spontane': "Les métiers variés et dynamiques te conviendront",
            'opportun': "Les formations courtes et pratiques sont faites pour toi"
        }
        if style_decision in style_conseils:
            conseils.append(style_conseils[style_decision])
    
    return conseils

# Session storage pour les conversations
user_sessions = {}

@app.route('/api/profile/analyze/<session_id>')
def get_detailed_profile(session_id):
    """Récupérer le profil détaillé pour l'analyse approfondie"""
    profile_data = get_candidate_history(session_id)
    if profile_data:
        # Enrichir avec des analyses supplémentaires
        enriched_profile = enrich_profile_for_chatbot(profile_data)
        return jsonify({
            'success': True, 
            'profile': enriched_profile,
            'rtmc_reference': 'https://rtmc.emploi.nat.tn/',
            'analysis_date': datetime.now().isoformat()
        })
    else:
        return jsonify({'success': False, 'message': 'Profil non trouvé'})

def enrich_profile_for_chatbot(profile_data):
    """Enrichir le profil avec des analyses supplémentaires pour le chatbot"""
    enriched = profile_data.copy()
    
    # Ajouter des conseils contextuels
    if enriched.get('riasec_scores'):
        dominant_type = max(enriched['riasec_scores'].items(), key=lambda x: x[1])[0]
        enriched['dominant_analysis'] = generate_dominant_analysis(dominant_type)
    
    # Ajouter des recommandations de formations spécifiques
    if enriched.get('recommendations'):
        enriched['formation_paths'] = generate_formation_paths(enriched['recommendations'])
    
    # Ajouter une évaluation de progression
    enriched['progression_evaluation'] = evaluate_progression_potential(enriched)
    
    return enriched

def generate_dominant_analysis(dominant_type):
    """Générer une analyse détaillée du type RIASEC dominant"""
    analyses = {
        'realistic': {
            'description': 'Profil technique et pratique',
            'forces': ['Habileté manuelle', 'Résolution de problèmes concrets', 'Travail indépendant'],
            'secteurs_cles': ['BTP', 'Maintenance', 'Agriculture'],
            'conseils': ['Formations pratiques prioritaires', 'Stages en entreprise recommandés']
        },
        'investigative': {
            'description': 'Profil analytique et scientifique', 
            'forces': ['Analyse logique', 'Résolution de problèmes complexes', 'Recherche'],
            'secteurs_cles': ['IT', 'Sciences', 'R&D'],
            'conseils': ['Formations techniques avancées', 'Certifications spécialisées']
        },
        'artistic': {
            'description': 'Profil créatif et innovant',
            'forces': ['Créativité', 'Expression artistique', 'Innovation'],
            'secteurs_cles': ['Design', 'Artisanat', 'Communication'],
            'conseils': ['Portfolio créatif', 'Formations artistiques']
        },
        'social': {
            'description': 'Profil relationnel et altruiste',
            'forces': ['Communication', 'Empathie', 'Aide aux autres'],
            'secteurs_cles': ['Services à la personne', 'Santé', 'Éducation'],
            'conseils': ['Formations relationnelles', 'Expériences bénévoles']
        },
        'enterprising': {
            'description': 'Profil leader et commercial',
            'forces': ['Leadership', 'Persuasion', 'Gestion'],
            'secteurs_cles': ['Commerce', 'Management', 'Entrepreneuriat'],
            'conseils': ['Formations business', 'Expériences de vente']
        },
        'conventional': {
            'description': 'Profil organisé et méthodique',
            'forces': ['Organisation', 'Précision', 'Gestion administrative'],
            'secteurs_cles': ['Administration', 'Comptabilité', 'Logistique'],
            'conseils': ['Formations bureautiques', 'Certifications administratives']
        }
    }
    return analyses.get(dominant_type, {'description': 'Profil mixte'})

def generate_formation_paths(recommendations):
    """Générer des parcours de formation basés sur les recommandations"""
    paths = []
    for metier in recommendations[:3]:
        sector = metier.get('secteur', '')
        niveau = metier.get('niveau', '')
        
        path = {
            'metier': metier['nom'],
            'duree_formation': extract_duration_from_level(niveau),
            'prerequisites': extract_prerequisites(niveau),
            'centres_formation': get_formation_centers_by_sector(sector),
            'cout_estime': estimate_formation_cost(niveau),
            'debouches': f"Secteur {sector} - Demande: Forte"
        }
        paths.append(path)
    
    return paths

def extract_duration_from_level(niveau):
    """Extraire la durée de formation du niveau"""
    if 'courte' in niveau.lower() or '3 mois' in niveau.lower():
        return '3-6 mois'
    elif 'cap' in niveau.lower() or 'btp' in niveau.lower():
        return '1-2 ans'
    elif 'bts' in niveau.lower():
        return '2 ans'
    elif 'licence' in niveau.lower():
        return '3 ans'
    else:
        return '6 mois - 2 ans'

def extract_prerequisites(niveau):
    """Extraire les prérequis du niveau"""
    if 'aucun' in niveau.lower():
        return 'Aucun diplôme requis'
    elif 'formation de base' in niveau.lower():
        return 'Niveau primaire'
    elif 'cap' in niveau.lower():
        return 'Niveau collège'
    elif 'bts' in niveau.lower():
        return 'Baccalauréat'
    else:
        return 'À définir selon le centre'

def get_formation_centers_by_sector(sector):
    """Obtenir les centres de formation par secteur"""
    centers_map = {
        'Technologies de l\'information': ['ANETI', 'Gomycode', 'Centres privés IT'],
        'Artisanat traditionnel': ['Centres artisanaux régionaux', 'OTD'],
        'Bâtiment et travaux publics': ['CNFCPP', 'Centres sectoriels BTP'],
        'Services à la personne': ['ANETI', 'Centres régionaux'],
        'Commerce de détail': ['ANETI', 'Centres de formation commerciale'],
        'Hôtellerie-restauration': ['Centres spécialisés tourisme', 'ONTT']
    }
    return centers_map.get(sector, ['Centres régionaux', 'ANETI'])

def estimate_formation_cost(niveau):
    """Estimer le coût de formation"""
    if 'courte' in niveau.lower():
        return 'Gratuit (ANETI) - 500 DT (privé)'
    elif 'cap' in niveau.lower():
        return 'Gratuit (public) - 1000-2000 DT (privé)'
    elif 'bts' in niveau.lower():
        return '500-1500 DT (public) - 3000-5000 DT (privé)'
    else:
        return 'Variable selon le centre'

def evaluate_progression_potential(profile):
    """Évaluer le potentiel de progression"""
    score = 0
    recommendations = []
    
    # Évaluer selon les scores RIASEC
    if profile.get('riasec_scores'):
        max_score = max(profile['riasec_scores'].values())
        if max_score >= 4:
            score += 25
            recommendations.append('Profil RIASEC bien défini')
    
    # Évaluer selon le profil PNL
    if profile.get('score_pnl_riasec', 0) >= 70:
        score += 25
        recommendations.append('Excellente compatibilité PNL-RIASEC')
    elif profile.get('score_pnl_riasec', 0) >= 50:
        score += 15
        recommendations.append('Bonne compatibilité PNL-RIASEC')
    
    # Évaluer les compétences linguistiques
    if profile.get('language_skills'):
        good_languages = sum(1 for level in profile['language_skills'].values() if level in ['Bon', 'Excellent'])
        score += min(25, good_languages * 8)
        if good_languages >= 2:
            recommendations.append('Bonnes compétences linguistiques')
    
    # Évaluer la confiance
    if profile.get('confidence_level') in ['Très confiant', 'Confiant']:
        score += 25
        recommendations.append('Bon niveau de confiance en soi')
    
    return {
        'score_total': min(100, score),
        'niveau': 'Excellent' if score >= 80 else 'Bon' if score >= 60 else 'Moyen' if score >= 40 else 'À développer',
        'recommandations': recommendations
    }

@app.route('/api/chat', methods=['POST'])
def api_chat():
    message = request.json.get('message', '').lower()
    session_id = request.json.get('session_id', 'default')
    
    # Vérifier si un profil est disponible pour cette session
    profile_data = get_candidate_history(session_id)
    has_profile = profile_data is not None
    
    # Initialiser la session si elle n'existe pas
    if session_id not in user_sessions:
        user_sessions[session_id] = {
            'step': 0,
            'answers': {},
            'conversation_started': False
        }
    
    session = user_sessions[session_id]
    
    # Démarrage de la conversation
    if any(keyword in message for keyword in ['bonjour', 'salut', 'hello', 'ahla', 'salem']) and not session['conversation_started']:
        session['conversation_started'] = True
        bot_response = 'Salut ! 😊 Je suis TE QUAERO, ton assistant pour trouver le métier qui te correspond. On discute tranquillement ensemble ?'
        
        # Sauvegarder la conversation
        save_chatbot_conversation(session_id, message, bot_response, session['step'], session['answers'])
        
        return jsonify({
            'response': bot_response,
            'quick_replies': [
                'Parfait !',
                'D\'accord',
                'Allons-y',
                'Commençons'
            ]
        })
    
    # Démarrer l'orientation interactive
    elif any(keyword in message for keyword in ['parfait', 'accord', 'allons', 'commençons', 'métier', 'orientation']) and session['step'] == 0:
        session['step'] = 1
        return jsonify({
            'response': 'Super ! 🎉 Première chose, tu es un homme ou une femme ? Juste pour savoir comment m\'adresser à toi.',
            'quick_replies': [
                'Je suis un homme',
                'Je suis une femme',
                'Peu importe'
            ]
        })
    
    # Question 1: Genre
    elif session['step'] == 1:
        if 'homme' in message or 'garçon' in message:
            session['answers']['genre'] = 'homme'
            pronoun = 'mon ami'
        elif 'femme' in message or 'fille' in message:
            session['answers']['genre'] = 'femme'
            pronoun = 'ma amie'
        else:
            pronoun = 'mon ami(e)'
        
        session['step'] = 2
        return jsonify({
            'response': f'Parfait {pronoun} ! Maintenant, quel âge as-tu ? Ça m\'aide à mieux comprendre où tu en es dans ton parcours.',
            'quick_replies': [
                '12-15 ans',
                '16-19 ans', 
                '20-25 ans',
                '26-35 ans'
            ]
        })
    
    # Question 2: Âge
    elif session['step'] == 2:
        session['answers']['age'] = message
        session['step'] = 3
        
        if '12-15' in message or '16-19' in message:
            age_comment = "D\'accord, tu es encore au collège/lycée ! C\'est le bon moment pour réfléchir à ton avenir."
        elif '20-25' in message:
            age_comment = "Super, tu es dans l\'âge des études ou du premier travail !"
        else:
            age_comment = "Parfait, tu as déjà de l\'expérience dans la vie, ça va nous aider !"
        
        return jsonify({
            'response': f'{age_comment} Et côté études, où en es-tu actuellement ? TE QUAERO s\'adapte à ton niveau !',
            'quick_replies': [
                'Collège',
                'Lycée', 
                'Université',
                'Formation pro',
                'Déjà diplômé(e)'
            ]
        })
    
    # Question 3: Études
    elif session['step'] == 3:
        session['answers']['education'] = message
        session['step'] = 4
        return jsonify({
            'response': 'Cool ! Et tu habites dans quelle ville ? Ça m\'aide à te proposer des choses près de chez toi.',
            'quick_replies': [
                'Tunis',
                'Sfax',
                'Sousse', 
                'Monastir',
                'Autre ville'
            ]
        })
    
    # Question 4: Ville
    elif session['step'] == 4:
        session['answers']['ville'] = message
        session['step'] = 5
        return jsonify({
            'response': 'Parfait ! Maintenant, dis-moi franchement : qu\'est-ce qui te passionne vraiment ? Qu\'est-ce que tu aimes faire ?',
            'quick_replies': [
                'Sport et mouvement',
                'Art et créativité',
                'Technologie et sciences',
                'Animaux et nature',
                'Parler avec les gens',
                'Business et commerce'
            ]
        })
    
    # Question 5: Passions
    elif session['step'] == 5:
        session['answers']['passion'] = message
        session['step'] = 6
        
        passion_response = ""
        if 'sport' in message:
            passion_response = "Ah un(e) sportif(ve) ! J'adore ça. "
        elif 'art' in message or 'créativ' in message:
            passion_response = "Une âme d'artiste ! Super. "
        elif 'techno' in message or 'science' in message:
            passion_response = "Un(e) passionné(e) de tech ! Excellent. "
        elif 'animaux' in message or 'nature' in message:
            passion_response = "Tu aimes la nature, c'est beau ! "
        elif 'gens' in message or 'parler' in message:
            passion_response = "Tu es sociable, c'est top ! "
        elif 'business' in message:
            passion_response = "L'esprit entrepreneur, j'aime ! "
        
        return jsonify({
            'response': f'{passion_response}Et sinon, dans ton temps libre, qu\'est-ce que tu aimes faire ? Quels sont tes hobbies, tes activités préférées ?',
            'quick_replies': [
                'Lecture et écriture',
                'Jeux vidéo et PC',
                'Travail manuel',
                'Musique et spectacles',
                'Sport et compétition',
                'Voyage et découverte'
            ]
        })
    
    # Question 6: Loisirs
    elif session['step'] == 6:
        session['answers']['loisirs'] = message
        session['step'] = 7
        return jsonify({
            'response': 'Cool ! Question importante : tu préfères travailler comment ? Seul(e) tranquille, ou plutôt avec d\'autres personnes ?',
            'quick_replies': [
                'Seul(e), tranquille',
                'Avec une petite équipe',
                'Avec une grande équipe',
                'Ça dépend du projet'
            ]
        })
    
    # Question 7: Style de travail
    elif session['step'] == 7:
        session['answers']['style_travail'] = message
        session['step'] = 8
        return jsonify({
            'response': 'OK ! Et si tu devais te décrire, tu dirais que tu es plutôt comment ?',
            'quick_replies': [
                'Créatif(ve) et imaginatif(ve)',
                'Logique et qui analyse',
                'Manuel(le) et pratique',
                'Social(e) et qui communique',
                'Organisé(e) et méthodique'
            ]
        })
    
    # Question 8: Personnalité
    elif session['step'] == 8:
        session['answers']['personnalite'] = message
        session['step'] = 9
        return jsonify({
            'response': 'Super ! À l\'école, c\'est quoi tes matières préférées ? Celles où tu kiffes vraiment ?',
            'quick_replies': [
                'Maths et sciences',
                'Langues et littérature',
                'Arts et design',
                'Sport et EPS',
                'Histoire et géo',
                'Info et techno'
            ]
        })
    
    # Question 9: Matières
    elif session['step'] == 9:
        session['answers']['matieres'] = message
        session['step'] = 10
        return jsonify({
            'response': 'Nickel ! F 5-10 snin jeyyin, tchouf rou7ek win ? Chnowa illi ykoun top bnesbalek ?',
            'quick_replies': [
                'Khdma stable w sûre',
                'Na3mel charika mte3i',
                'Métier créatif w libre',
                'Nsa3ed nas',
                'Nsafer f khdma',
                'Ndirigir équipe'
            ]
        })
    
    # Question 10: Aspirations
    elif session['step'] == 10:
        session['answers']['aspirations'] = message
        session['step'] = 11
        return jsonify({
            'response': 'Cool ! So2al akhir : bnesbalek, naja7 f 7ayetek ya3ni chnowa concretement ?',
            'quick_replies': [
                'Salaire behi',
                'Nkoun mufid lil mojtama3',
                'Na3mel wa9t libre',
                'Ykolliw 3layya',
                'Équilibre vie pro/perso',
                'Na5le9 7aja jdida'
            ]
        })
    
    # Analyse finale
    elif session['step'] == 11:
        session['answers']['valeurs'] = message
        session['step'] = 12
        
        # Analyser le profil
        analysis = analyze_conversation_profile(session['answers'])
        
        # Sauvegarder l'analyse complète dans la base de données
        save_chatbot_profile_analysis(session_id, session['answers'])
        
        bot_response = f'''Excellent, merci pour cette discussion ! 🎯

D\'après ce que tu m\'as dit, je pense que tu aimerais beaucoup ces métiers :

🔥 **Mes recommandations pour toi :**
{analysis['recommendations']}

🎓 **Formations qui pourraient te convenir :**
{analysis['formations']}

💡 **Mon conseil :**
{analysis['conseil']}

Tu veux qu\'on parle d\'un métier en particulier ? Ou tu as d\'autres questions ?'''
        
        # Sauvegarder cette conversation finale
        save_chatbot_conversation(session_id, message, bot_response, session['step'], session['answers'])
        
        return jsonify({
            'response': bot_response,
            'quick_replies': [
                'Parle-moi du premier métier',
                'Comment y arriver ?',
                'Donne-moi d\'autres idées',
                'Recommencer le test'
            ]
        })
    
    # Gestion post-analyse
    elif session['step'] >= 12:
        if 'awel métier' in message or 'premier métier' in message:
            return jsonify({
                'response': 'Bech n9ollek detail 3al awel métier illi 9otlek 3lih. Yalla !',
                'quick_replies': ['Cool !', '9olli kollech', 'Ena nesma3']
            })
        elif 'jedid' in message or 'recommencer' in message:
            user_sessions[session_id] = {'step': 0, 'answers': {}, 'conversation_started': False}
            return jsonify({
                'response': 'Makech mochkla ! Yalla na3mloulha men jedid. Ahla ! 😊',
                'quick_replies': ['Ahla !', 'Salem', 'Bonjour']
            })
        else:
            return jsonify({
                'response': 'Cool ! Chnowa okhor t7eb ta3ref ? Ana hna bech nsa3dek !',
                'quick_replies': [
                    'Nchouf métiers okhra',
                    'Nhki 3al formations',
                    'Nasayeh lil naja7',
                    'Na3melha men jedid'
                ]
            })
    
    # Gestion des questions sur le profil existant
    elif has_profile and any(keyword in message for keyword in ['profil', 'mon test', 'mes résultats', 'riasec', 'pnl']):
        if 'explique' in message or 'profil' in message:
            dominant = max(profile_data['riasec_scores'].items(), key=lambda x: x[1])[0] if profile_data.get('riasec_scores') else 'Non défini'
            pnl_score = profile_data.get('score_pnl_riasec', 'Non calculé')
            
            return jsonify({
                'response': f'''🎯 **Ton Profil Complet TE QUAERO:**

📊 **RIASEC Dominant:** {dominant.title()}
🧠 **Score PNL-RIASEC:** {pnl_score}%
⭐ **Métiers RTMC recommandés:** {len(profile_data.get('recommendations', []))} métiers identifiés

🎓 **Canal d'apprentissage PNL:** {profile_data.get('profil_pnl', {}).get('canal_sensoriel', 'Non évalué')}

Tu veux que je détaille un aspect spécifique ?''',
                'quick_replies': [
                    'Mes points forts',
                    'Mes métiers RTMC',
                    'Comment m\'améliorer',
                    'Plan de formation'
                ]
            })
        
        elif 'points forts' in message or 'forces' in message:
            if profile_data.get('riasec_scores'):
                dominant = max(profile_data['riasec_scores'].items(), key=lambda x: x[1])[0]
                analysis = generate_dominant_analysis(dominant)
                
                return jsonify({
                    'response': f'''💪 **Tes Points Forts selon TE QUAERO:**

🎯 **Profil:** {analysis['description']}

⭐ **Tes forces principales:**
{chr(10).join(f"• {force}" for force in analysis['forces'])}

🚀 **Secteurs qui te correspondent:**
{chr(10).join(f"• {secteur}" for secteur in analysis['secteurs_cles'])}

Ces atouts font de toi un(e) candidat(e) idéal(e) pour ces domaines !''',
                    'quick_replies': [
                        'Comment les développer ?',
                        'Formations recommandées',
                        'Métiers spécifiques',
                        'Conseils pratiques'
                    ]
                })
        
        elif 'métiers' in message or 'rtmc' in message:
            metiers = profile_data.get('recommendations', [])[:3]
            if metiers:
                metiers_text = '\n'.join([f"• **{m['nom']}** ({m.get('rtmc_code', 'N/A')})\n  {m['description']}\n  Niveau: {m['niveau']}" for m in metiers])
                
                return jsonify({
                    'response': f'''🏢 **Tes Métiers RTMC Recommandés:**

{metiers_text}

🌐 **Référence:** rtmc.emploi.nat.tn
Ces métiers correspondent parfaitement à ton profil analysé !''',
                    'quick_replies': [
                        'Formations pour ces métiers',
                        'Salaires et débouchés',
                        'Comment postuler',
                        'Autres métiers similaires'
                    ]
                })
        
        elif 'améliorer' in message or 'développer' in message:
            compatibilite = profile_data.get('compatibilite_pnl_riasec', {})
            recommandations = compatibilite.get('recommandations', [])
            
            if recommandations:
                recommandations_text = '\n'.join(f"• {rec}" for rec in recommandations[:3])
                return jsonify({
                    'response': f'''🔧 **Plan d'Amélioration Personnalisé:**

📈 **Score actuel:** {profile_data.get('score_pnl_riasec', 'N/A')}%

🎯 **Recommandations prioritaires:**
{recommandations_text}

💡 En travaillant ces points, tu optimiseras ton potentiel professionnel !''',
                    'quick_replies': [
                        'Exercices pratiques',
                        'Formations spécifiques',
                        'Coaching personnel',
                        'Suivi progression'
                    ]
                })
        
        elif 'formation' in message or 'plan' in message:
            if profile_data.get('plan_developpement_pnl'):
                plan = profile_data['plan_developpement_pnl']
                strategies = plan.get('strategies_apprentissage', [])[:2]
                conseils = plan.get('conseil_carriere', [])[:2]
                
                return jsonify({
                    'response': f'''📚 **Ton Plan de Formation PNL Personnalisé:**

🎓 **Stratégies d'apprentissage optimales:**
{chr(10).join(f"• {s}" for s in strategies)}

💼 **Conseils carrière:**
{chr(10).join(f"• {c}" for c in conseils)}

Ce plan est calibré selon ton profil PNL unique !''',
                    'quick_replies': [
                        'Centres de formation',
                        'Durées et coûts',
                        'Financement possible',
                        'Commencer maintenant'
                    ]
                })
    
    # Cas par défaut
    else:
        if has_profile:
            return jsonify({
                'response': '''👋 Salut ! Je vois que tu as déjà passé le test TE QUAERO ! 

🎯 Je connais ton profil complet (RIASEC + PNL) et je peux te donner des conseils ultra-personnalisés.

Qu'est-ce qui t'intéresse le plus ?''',
                'quick_replies': [
                    'Explique-moi mon profil',
                    'Mes métiers recommandés',
                    'Plan de formation',
                    'Comment m\'améliorer'
                ]
            })
        else:
            return jsonify({
                'response': 'Ahla ! 😊 Ana TE QUAERO, sahbek fi orientation. T7eb nhkiw bech nla9iw métier mte3ek ideal ?',
                'quick_replies': [
                    'Yalla bina !',
                    'Hetha illi yo3jebni',
                    'Aamla mech !',
                    'Kifeh ya3mel ?'
                ]
            })

def analyze_conversation_profile(answers):
    """Analyser le profil basé sur la conversation avec référence RTMC"""
    recommendations = ""
    formations = ""
    conseil = ""
    rtmc_codes = []
    
    # Analyser les passions et personnalité
    passion = answers.get('passion', '').lower()
    personnalite = answers.get('personnalite', '').lower()
    matieres = answers.get('matieres', '').lower()
    
    if 'techno' in passion or 'science' in passion or 'info' in matieres:
        metiers_rtmc = get_metiers_by_rtmc_sector("Technologies de l'information")
        recommendations = format_rtmc_recommendations(metiers_rtmc[:3])
        rtmc_codes = [m['rtmc_code'] for m in metiers_rtmc[:3]]
        formations = "• Centres ANETI - Formation informatique (3-6 mois)\n• Gomycode - Développement web (6 mois)\n• Formation bureautique (3 mois)"
        conseil = "Tech tal7a9 barcha selon RTMC ! Formations 9sira bech tla9i khdma b sur3a."
    
    elif 'art' in passion or 'créativ' in personnalite or 'arts' in matieres or 'manuel' in personnalite:
        metiers_rtmc = get_metiers_by_rtmc_sector("Artisanat traditionnel") + get_metiers_by_rtmc_sector("Services à la personne")
        recommendations = format_rtmc_recommendations(metiers_rtmc[:3])
        rtmc_codes = [m['rtmc_code'] for m in metiers_rtmc[:3]]
        formations = "• Formation Couture (1-2 ans)\n• CAP Coiffure (1-2 ans)\n• Centres artisanaux"
        conseil = "Ydayk créatives houma atout selon RTMC ! Artisanat fi Tounes fih foras behin."
    
    elif 'gens' in passion or 'social' in personnalite or 'nas' in passion:
        metiers_rtmc = get_metiers_by_rtmc_sector("Commerce de détail") + get_metiers_by_rtmc_sector("Hôtellerie-restauration")
        recommendations = format_rtmc_recommendations(metiers_rtmc[:3])
        rtmc_codes = [m['rtmc_code'] for m in metiers_rtmc[:3]]
        formations = "• Formation Vente (3-6 mois)\n• Formation Service client\n• ANETI - Relations clientèle"
        conseil = "Na7iytek social parfait lil métiers service selon RTMC ! Secteur illi tal9a fih khdma."
    
    elif 'sport' in passion or '7araka' in passion:
        metiers_rtmc = get_metiers_by_rtmc_sector("Sécurité privée") + get_metiers_by_rtmc_sector("Commerce de détail")
        recommendations = format_rtmc_recommendations(metiers_rtmc[:3])
        rtmc_codes = [m['rtmc_code'] for m in metiers_rtmc[:3]]
        formations = "• Formation coaching (6 mois)\n• Formation vente spécialisée\n• Formation agent sécurité (1-3 mois)"
        conseil = "Ta9tek sportive t9eder t7ellek bibben selon RTMC ! Ibda b formation 9sira."
    
    elif 'techno' in passion or 'manuel' in personnalite or 'ydayya' in passion:
        metiers_rtmc = get_metiers_by_rtmc_sector("Bâtiment et travaux publics") + get_metiers_by_rtmc_sector("Transport et maintenance")
        recommendations = format_rtmc_recommendations(metiers_rtmc[:3])
        rtmc_codes = [m['rtmc_code'] for m in metiers_rtmc[:3]]
        formations = "• Formation Électricité (1-2 ans)\n• Formation Plomberie (6 mois-1 an)\n• CNFCPP - Mécanique (1-2 ans)"
        conseil = "Métiers techniques matloubiin barcha selon RTMC ! Bech tkoun 3andek khdma garantie ba3ed formation."
    
    else:
        metiers_rtmc = get_metiers_by_rtmc_sector("Sécurité privée") + get_metiers_by_rtmc_sector("Commerce de détail")
        recommendations = format_rtmc_recommendations(metiers_rtmc[:3])
        rtmc_codes = [m['rtmc_code'] for m in metiers_rtmc[:3]]
        formations = "• Formation sécurité (1-3 mois)\n• Formation vente (3-6 mois)\n• Permis transport (1 mois)"
        conseil = "Bech nla9iw m3a ba3edhna selon RTMC ! Ibda b formation 9sira bech tjarreb illi yo3jbek."
    
    return {
        'recommendations': recommendations,
        'formations': formations,
        'conseil': conseil,
        'rtmc_codes': rtmc_codes,
        'rtmc_reference': f"Référence RTMC: https://rtmc.emploi.nat.tn/ - Codes: {', '.join(rtmc_codes)}"
    }

def format_rtmc_recommendations(metiers_list):
    """Formater les recommandations avec codes RTMC"""
    formatted = ""
    for metier in metiers_list:
        formatted += f"• {metier['nom']} (Code RTMC: {metier['rtmc_code']})\n"
        formatted += f"  Secteur: {metier['secteur']}\n"
        formatted += f"  Niveau: {metier['niveau']}\n\n"
    return formatted

@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/api/profile/<session_id>')
def get_profile(session_id):
    profile_data = get_candidate_history(session_id)
    if profile_data:
        return jsonify({'success': True, 'profile': profile_data})
    else:
        return jsonify({'success': False, 'message': 'Profil non trouvé'})

@app.route('/api/profile/update', methods=['POST'])
def update_profile():
    session_id = request.json.get('session_id')
    candidate_info = request.json.get('candidate_info', {})
    
    # Mettre à jour les informations du candidat
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            UPDATE candidate_responses 
            SET name = ?, email = ?, phone = ?, updated_at = ?
            WHERE session_id = ?
        ''', (
            candidate_info.get('name', ''),
            candidate_info.get('email', ''),
            candidate_info.get('phone', ''),
            datetime.now().isoformat(),
            session_id
        ))
        conn.commit()
        return jsonify({'success': True})
    except Exception as e:
        print(f"Erreur mise à jour profil: {e}")
        return jsonify({'success': False, 'error': str(e)})
    finally:
        conn.close()

@app.route('/api/chatbot/history/<session_id>')
def get_chatbot_conversation_history(session_id):
    """Récupérer l'historique complet des conversations chatbot"""
    try:
        conversations = get_chatbot_history(session_id)
        profile_data = get_candidate_history(session_id)
        
        return jsonify({
            'success': True,
            'conversations': conversations,
            'profile_linked': profile_data is not None,
            'total_messages': len(conversations),
            'session_id': session_id
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

@app.route('/api/profile/complete/<session_id>')
def get_complete_profile_with_chatbot(session_id):
    """Récupérer le profil complet incluant questionnaire + chatbot"""
    try:
        profile_data = get_candidate_history(session_id)
        chatbot_conversations = get_chatbot_history(session_id)
        
        return jsonify({
            'success': True,
            'profile': profile_data,
            'chatbot_conversations': chatbot_conversations,
            'data_sources': {
                'questionnaire': profile_data is not None,
                'chatbot': len(chatbot_conversations) > 0
            },
            'total_interactions': len(chatbot_conversations) + (1 if profile_data else 0)
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
