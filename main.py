
from flask import Flask, render_template, request, jsonify
import json
import random
from database import DatabaseManager

app = Flask(__name__)
db = DatabaseManager()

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
    
    # SECTION G: Style de décision (3 questions)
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
        "question": "Quel est ton niveau de confiance en toi pour parler en public?",
        "options": ["Très à l'aise", "Plutôt à l'aise", "Un peu stressé(e)", "Très stressé(e)"],
        "type": "public_speaking",
        "section": "2C. Compétences personnelles"
    },
    {
        "id": 23,
        "question": "Dans une équipe, tu es naturellement:",
        "options": ["Le/la leader qui prend les décisions", "Celui/celle qui propose des idées", "Celui/celle qui fait le lien entre tous", "Celui/celle qui exécute bien les tâches"],
        "type": "team_role",
        "section": "2C. Compétences personnelles"
    },
    {
        "id": 24,
        "question": "Face à un problème compliqué, ta première réaction est:",
        "options": ["Je cherche des infos sur internet", "Je demande conseil autour de moi", "J'essaie plusieurs solutions", "Je prends le temps de réfléchir seul(e)"],
        "type": "problem_solving",
        "section": "2C. Compétences personnelles"
    },
    {
        "id": 25,
        "question": "Quelle est ta relation avec la technologie?",
        "options": ["J'adore et je comprends vite", "J'utilise mais sans plus", "Je me débrouille quand il faut", "J'ai du mal, je préfère éviter"],
        "type": "tech_comfort",
        "section": "2C. Compétences personnelles"
    },
    {
        "id": 26,
        "question": "Qu'est-ce qui te stresse le plus dans l'idée de travailler?",
        "options": ["Ne pas être à la hauteur", "Avoir trop de responsabilités", "Les relations avec les collègues", "La routine et l'ennui", "L'instabilité financière"],
        "type": "work_stress",
        "section": "2C. Préoccupations"
    },
    {
        "id": 27,
        "question": "Dans 5 ans, tu te vois plutôt:",
        "options": ["Expert(e) dans un domaine précis", "Manager d'une équipe", "Entrepreneur(se) indépendant(e)", "En formation continue", "Équilibrant vie pro/perso"],
        "type": "future_vision",
        "section": "2C. Vision d'avenir"
    },
    {
        "id": 28,
        "question": "Ton rapport à l'argent dans le travail:",
        "options": ["C'est la priorité absolue", "Important mais pas tout", "J'ai besoin du minimum vital", "Ce qui compte c'est l'épanouissement"],
        "type": "money_motivation",
        "section": "2C. Valeurs"
    },
    {
        "id": 29,
        "question": "Si tu pouvais apprendre quelque chose de nouveau rapidement:",
        "options": ["Une langue étrangère", "Une compétence technique", "Une compétence artistique", "Une compétence de management", "Une compétence manuelle"],
        "type": "learning_preference",
        "section": "2C. Apprentissage"
    },
    
    # SECTION 3: Formation
    {
        "id": 30,
        "question": "Quelle durée de formation préfères-tu?",
        "options": ["Moins de 6 mois", "6 à 12 mois", "Plus d'un an"],
        "type": "training_duration",
        "section": "3A. Type de formation recherchée"
    },
    {
        "id": 31,
        "question": "Préférence de format:",
        "options": ["Présentiel", "À distance", "Hybride"],
        "type": "training_format",
        "section": "3A. Type de formation recherchée"
    },
    {
        "id": 32,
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
    }
]

# Base de données des métiers - Focus formations professionnelles
metiers_database = {
    "informatique": [
        {"nom": "Technicien informatique", "description": "Réparation et maintenance d'ordinateurs", "niveau": "Formation courte (3-6 mois)"},
        {"nom": "Développeur web junior", "description": "Création de sites web simples", "niveau": "Formation intensive (6-12 mois)"},
        {"nom": "Assistant administratif bureautique", "description": "Gestion administrative avec outils informatiques", "niveau": "Formation courte (3 mois)"}
    ],
    "artisanat": [
        {"nom": "Coiffeur/Coiffeuse", "description": "Coupe et coiffure", "niveau": "CAP/Formation pro (1-2 ans)"},
        {"nom": "Mécanicien auto", "description": "Réparation de véhicules", "niveau": "Formation professionnelle (1-2 ans)"},
        {"nom": "Plombier", "description": "Installation et réparation de plomberie", "niveau": "Apprentissage (1-2 ans)"},
        {"nom": "Pâtissier", "description": "Préparation de pâtisseries", "niveau": "Formation pro (1-2 ans)"}
    ],
    "service": [
        {"nom": "Agent de sécurité", "description": "Surveillance et protection", "niveau": "Formation courte (1-3 mois)"},
        {"nom": "Vendeur/Vendeuse", "description": "Vente en magasin", "niveau": "Formation courte"},
        {"nom": "Serveur/Serveuse", "description": "Service en restauration", "niveau": "Formation courte"},
        {"nom": "Chauffeur professionnel", "description": "Transport de personnes ou marchandises", "niveau": "Permis + formation courte"}
    ],
    "technique": [
        {"nom": "Électricien", "description": "Installation électrique", "niveau": "Formation pro (1-2 ans)"},
        {"nom": "Soudeur", "description": "Assemblage de métaux", "niveau": "Formation pro (6 mois-1 an)"},
        {"nom": "Maçon", "description": "Construction en bâtiment", "niveau": "Apprentissage"},
        {"nom": "Jardinier paysagiste", "description": "Entretien espaces verts", "niveau": "Formation courte"}
    ],
    "textile": [
        {"nom": "Couturier/Couturière", "description": "Confection de vêtements", "niveau": "Formation pro (6 mois-2 ans)"},
        {"nom": "Brodeur/Brodeuse", "description": "Décoration textile traditionnelle", "niveau": "Formation artisanale"},
        {"nom": "Tailleur", "description": "Confection sur mesure", "niveau": "Apprentissage artisanal"}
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
    session_id = request.json.get('session_id', f'session_{random.randint(1000, 9999)}')
    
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
        'mobilite': None,
        'confiance_public': None,
        'role_equipe': None,
        'resolution_probleme': None,
        'tech_comfort': None,
        'stress_travail': None,
        'vision_future': None,
        'rapport_argent': None,
        'apprentissage_pref': None
    }
    
    # Extraire les réponses de base
    if len(responses) >= 5:
        profil['genre'] = questions_psychotechniques[0]['options'][responses[0]] if responses[0] < len(questions_psychotechniques[0]['options']) else None
        profil['age'] = questions_psychotechniques[1]['options'][responses[1]] if responses[1] < len(questions_psychotechniques[1]['options']) else None
        profil['education'] = questions_psychotechniques[2]['options'][responses[2]] if responses[2] < len(questions_psychotechniques[2]['options']) else None
        profil['ville'] = questions_psychotechniques[4]['options'][responses[4]] if responses[4] < len(questions_psychotechniques[4]['options']) else None
    
    # Extraire les nouvelles réponses importantes
    if len(responses) >= 29:
        profil['confiance_public'] = questions_psychotechniques[21]['options'][responses[21]] if responses[21] < len(questions_psychotechniques[21]['options']) else None
        profil['role_equipe'] = questions_psychotechniques[22]['options'][responses[22]] if responses[22] < len(questions_psychotechniques[22]['options']) else None
        profil['resolution_probleme'] = questions_psychotechniques[23]['options'][responses[23]] if responses[23] < len(questions_psychotechniques[23]['options']) else None
        profil['tech_comfort'] = questions_psychotechniques[24]['options'][responses[24]] if responses[24] < len(questions_psychotechniques[24]['options']) else None
        profil['stress_travail'] = questions_psychotechniques[25]['options'][responses[25]] if responses[25] < len(questions_psychotechniques[25]['options']) else None
        profil['vision_future'] = questions_psychotechniques[26]['options'][responses[26]] if responses[26] < len(questions_psychotechniques[26]['options']) else None
        profil['rapport_argent'] = questions_psychotechniques[27]['options'][responses[27]] if responses[27] < len(questions_psychotechniques[27]['options']) else None
        profil['apprentissage_pref'] = questions_psychotechniques[28]['options'][responses[28]] if responses[28] < len(questions_psychotechniques[28]['options']) else None
    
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
    competences_analyse = analyser_competences_avancees(profil)
    recommandations_personnalisees = generer_recommandations_avancees(profil, scores_riasec)
    
    # Déterminer le profil RIASEC dominant
    profil_dominant = max(scores_riasec.items(), key=lambda x: x[1])[0]
    
    # Mapper les profils RIASEC vers les domaines avec analyse avancée
    domaine_recommande = determiner_domaine_intelligent(profil_dominant, profil, competences_analyse)
    metiers_recommandes = get_metiers_personnalises(domaine_recommande, profil, competences_analyse)
    formations_recommandees = get_formations_personnalisees(domaine_recommande, profil)
    
    # Résultat d'analyse complet
    analysis_result = {
        'profil': profil,
        'riasec_scores': scores_riasec,
        'profil_dominant': profil_dominant,
        'style_decision': style_decision,
        'competences_analyse': competences_analyse,
        'domaine': domaine_recommande,
        'metiers': metiers_recommandes,
        'formations': formations_recommandees,
        'recommandations_personnalisees': recommandations_personnalisees,
        'message': generer_message_personnalise(profil, profil_dominant),
        'conseils': generer_conseils_avances(profil_dominant, profil, style_decision, competences_analyse)
    }
    
    # Sauvegarder en base de données
    try:
        db.save_user_responses(session_id, responses, analysis_result)
        age_group = extraire_groupe_age(profil.get('age'))
        db.save_user_stats(session_id, profil_dominant, domaine_recommande, age_group, profil.get('ville'))
    except Exception as e:
        print(f"Erreur sauvegarde: {e}")
    
    return jsonify(analysis_result)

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


def analyser_competences_avancees(profil):
    """Analyser les compétences et traits avancés"""
    competences = {
        'leadership': 0,
        'communication': 0,
        'technique': 0,
        'creativite': 0,
        'analytique': 0,
        'adaptabilite': 0,
        'autonomie': 0
    }
    
    # Analyse du rôle en équipe
    role_equipe = profil.get('role_equipe', '').lower()
    if 'leader' in role_equipe:
        competences['leadership'] += 3
        competences['communication'] += 2
    elif 'idées' in role_equipe:
        competences['creativite'] += 3
        competences['analytique'] += 2
    elif 'lien' in role_equipe:
        competences['communication'] += 3
        competences['adaptabilite'] += 2
    
    # Analyse confiance en public
    confiance = profil.get('confiance_public', '').lower()
    if 'très à l\'aise' in confiance:
        competences['communication'] += 3
        competences['leadership'] += 2
    elif 'plutôt à l\'aise' in confiance:
        competences['communication'] += 2
    
    # Analyse résolution de problèmes
    resolution = profil.get('resolution_probleme', '').lower()
    if 'internet' in resolution:
        competences['technique'] += 2
        competences['autonomie'] += 2
    elif 'conseil' in resolution:
        competences['communication'] += 2
        competences['adaptabilite'] += 1
    elif 'solutions' in resolution:
        competences['analytique'] += 3
        competences['adaptabilite'] += 2
    
    # Analyse rapport technologie
    tech = profil.get('tech_comfort', '').lower()
    if 'adore' in tech:
        competences['technique'] += 3
        competences['analytique'] += 2
    elif 'utilise' in tech:
        competences['technique'] += 1
    
    return competences

def determiner_domaine_intelligent(profil_dominant, profil, competences):
    """Déterminer le domaine avec intelligence artificielle"""
    
    # Base RIASEC
    base_domains = {
        'realistic': 'technique',
        'investigative': 'informatique',
        'artistic': 'artisanat',
        'social': 'service',
        'enterprising': 'service',
        'conventional': 'technique'
    }
    
    base_domain = base_domains.get(profil_dominant, 'service')
    
    # Ajustements basés sur les compétences
    if competences['technique'] >= 5:
        if competences['analytique'] >= 4:
            return 'informatique'
        else:
            return 'technique'
    
    if competences['communication'] >= 5:
        if competences['leadership'] >= 4:
            return 'service'  # Management/commerce
        else:
            return 'service'  # Relation client
    
    if competences['creativite'] >= 5:
        return 'artisanat'
    
    # Ajustements basés sur le profil personnel
    rapport_argent = profil.get('rapport_argent', '').lower()
    if 'priorité' in rapport_argent and base_domain != 'informatique':
        return 'service'  # Commerce/vente
    
    vision_future = profil.get('vision_future', '').lower()
    if 'entrepreneur' in vision_future:
        return 'service'
    elif 'expert' in vision_future:
        return base_domain
    
    return base_domain

def get_metiers_personnalises(domaine, profil, competences):
    """Obtenir des métiers personnalisés selon le profil"""
    base_metiers = metiers_database.get(domaine, [])
    
    # Ajouter des métiers spécialisés selon les compétences
    metiers_supplementaires = []
    
    if competences['leadership'] >= 4:
        metiers_supplementaires.extend([
            {"nom": "Chef d'équipe", "description": "Supervision et coordination d'équipe", "niveau": "Expérience + formation courte"},
            {"nom": "Responsable de magasin", "description": "Gestion commerciale", "niveau": "Formation commerce (6-12 mois)"}
        ])
    
    if competences['communication'] >= 4:
        metiers_supplementaires.extend([
            {"nom": "Conseiller clientèle", "description": "Relation et conseil client", "niveau": "Formation courte (3-6 mois)"},
            {"nom": "Animateur commercial", "description": "Animation points de vente", "niveau": "Formation marketing (6 mois)"}
        ])
    
    if competences['technique'] >= 4 and domaine != 'informatique':
        metiers_supplementaires.append(
            {"nom": "Technicien polyvalent", "description": "Maintenance multi-technique", "niveau": "Formation technique (1-2 ans)"}
        )
    
    # Fusionner et limiter
    tous_metiers = base_metiers + metiers_supplementaires
    return tous_metiers[:6]  # Limiter à 6 métiers

def get_formations_personnalisees(domaine, profil):
    """Obtenir formations personnalisées"""
    base_formations = formations_database.get(domaine, [])
    
    # Ajustement selon la durée préférée
    duree_pref = profil.get('training_duration', '')
    if 'moins' in duree_pref.lower():
        # Prioriser formations courtes
        formations_courtes = [f for f in base_formations if 'mois' in f.get('durée', '') and not 'ans' in f.get('durée', '')]
        return formations_courtes + base_formations[:3]
    
    return base_formations

def generer_message_personnalise(profil, profil_dominant):
    """Générer un message personnalisé"""
    genre = profil.get('genre', 'Utilisateur')
    age = profil.get('age', '')
    ville = profil.get('ville', '')
    
    message = f"Profil analysé: {genre}"
    if age:
        message += f" de {age}"
    if ville:
        message += f", basé(e) à {ville}"
    
    message += f". Votre profil RIASEC dominant est '{profil_dominant.title()}'. "
    
    # Ajouter insight personnel
    stress = profil.get('stress_travail', '')
    if stress:
        if 'hauteur' in stress:
            message += "Vous êtes perfectionniste, c'est un atout ! "
        elif 'routine' in stress:
            message += "Vous aimez la variété, parfait pour certains métiers ! "
    
    return message

def generer_recommandations_avancees(profil, scores_riasec):
    """Générer des recommandations avancées"""
    recommandations = []
    
    # Top 2 profils RIASEC
    top_profiles = sorted(scores_riasec.items(), key=lambda x: x[1], reverse=True)[:2]
    
    for profile, score in top_profiles:
        if score >= 3:
            if profile == 'realistic':
                recommandations.append("Vous excellez dans le concret et le technique")
            elif profile == 'investigative':
                recommandations.append("Votre esprit analytique est votre force")
            elif profile == 'artistic':
                recommandations.append("Votre créativité vous distingue")
            elif profile == 'social':
                recommandations.append("Vous avez un don pour les relations humaines")
            elif profile == 'enterprising':
                recommandations.append("Vous avez l'âme d'un entrepreneur")
            elif profile == 'conventional':
                recommandations.append("Votre organisation est remarquable")
    
    # Recommandations basées sur les stress
    stress = profil.get('stress_travail', '').lower()
    if 'routine' in stress:
        recommandations.append("Cherchez des métiers avec de la variété")
    elif 'relations' in stress:
        recommandations.append("Privilégiez le travail autonome")
    
    return recommandations

def generer_conseils_avances(profil_dominant, profil, style_decision, competences):
    """Générer des conseils avancés"""
    conseils = generer_conseils_personnalises(profil_dominant, profil, style_decision)
    
    # Conseils basés sur les compétences dominantes
    comp_dominante = max(competences.items(), key=lambda x: x[1])
    
    if comp_dominante[0] == 'leadership' and comp_dominante[1] >= 4:
        conseils.append("Votre leadership naturel est un atout majeur - visez des postes à responsabilités")
    elif comp_dominante[0] == 'technique' and comp_dominante[1] >= 4:
        conseils.append("Vos compétences techniques sont excellentes - spécialisez-vous davantage")
    elif comp_dominante[0] == 'communication' and comp_dominante[1] >= 4:
        conseils.append("Votre aisance relationnelle ouvre beaucoup de portes")
    
    # Conseil sur la formation
    duree_pref = profil.get('training_duration', '')
    if 'moins' in duree_pref.lower():
        conseils.append("Les formations courtes et intensives vous conviennent parfaitement")
    
    return conseils

def extraire_groupe_age(age_str):
    """Extraire le groupe d'âge pour les stats"""
    if not age_str:
        return 'non_specifie'
    
    age_str = age_str.lower()
    if '16-19' in age_str:
        return '16-19'
    elif '20-25' in age_str:
        return '20-25'
    elif '25+' in age_str:
        return '25+'
    
    return 'non_specifie'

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
    
    return scores_riasec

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

@app.route('/api/chat', methods=['POST'])
def chat_bot():
    message = request.json.get('message', '').lower()
    session_id = request.json.get('session_id', 'default')
    
    # Charger l'historique existant
    user_data = db.get_user_data(session_id)
    if user_data and user_data['chat_history']:
        # Restaurer la session si elle existe
        stored_session = user_data['chat_history']
        if session_id not in user_sessions:
            user_sessions[session_id] = stored_session
    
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
        return jsonify({
            'response': 'Salut ! 😊 Je suis là pour t\'aider à trouver le métier qui te correspond. On discute tranquillement ensemble ?',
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
            'response': f'{age_comment} Et côté études, où en es-tu actuellement ?',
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
        
        return jsonify({
            'response': f'''Excellent, merci pour cette discussion ! 🎯

D\'après ce que tu m\'as dit, je pense que tu aimerais beaucoup ces métiers :

🔥 **Mes recommandations pour toi :**
{analysis['recommendations']}

🎓 **Formations qui pourraient te convenir :**
{analysis['formations']}

💡 **Mon conseil :**
{analysis['conseil']}

Tu veux qu\'on parle d\'un métier en particulier ? Ou tu as d\'autres questions ?''',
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
    
    # Cas par défaut
    else:
        response_data = {
            'response': 'Ahla ! 😊 Ana sahbek fi orientation. T7eb nhkiw bech nla9iw métier mte3ek ideal ?',
            'quick_replies': [
                'Yalla bina !',
                'Hetha illi yo3jebni',
                'Aamla mech !',
                'Kifeh ya3mel ?'
            ]
        }
    
    # Sauvegarder l'historique après chaque interaction
    try:
        db.save_chat_history(session_id, user_sessions.get(session_id, {}))
    except Exception as e:
        print(f"Erreur sauvegarde chat: {e}")
    
    return jsonify(response_data)

def analyze_conversation_profile(answers):
    """Analyser le profil basé sur la conversation - Focus formations professionnelles"""
    recommendations = ""
    formations = ""
    conseil = ""
    
    # Analyser les passions et personnalité
    passion = answers.get('passion', '').lower()
    personnalite = answers.get('personnalite', '').lower()
    matieres = answers.get('matieres', '').lower()
    
    if 'techno' in passion or 'science' in passion or 'info' in matieres:
        recommendations = "• Technicien informatique\n• Développeur web junior\n• Assistant bureautique"
        formations = "• Centres ANETI - Formation informatique (3-6 mois)\n• Gomycode - Développement web (6 mois)\n• Formation bureautique (3 mois)"
        conseil = "Tech tal7a9 barcha ! Formations 9sira bech tla9i khdma b sur3a."
    
    elif 'art' in passion or 'créativ' in personnalite or 'arts' in matieres or 'manuel' in personnalite:
        recommendations = "• Couturier/Couturière\n• Coiffeur/Coiffeuse\n• Artisan créatif"
        formations = "• Formation Couture (1-2 ans)\n• CAP Coiffure (1-2 ans)\n• Centres artisanaux"
        conseil = "Ydayk créatives houma atout ! Artisanat fi Tounes fih foras behin."
    
    elif 'gens' in passion or 'social' in personnalite or 'nas' in passion:
        recommendations = "• Vendeur/Vendeuse\n• Serveur/Serveuse\n• Agent d'accueil"
        formations = "• Formation Vente (3-6 mois)\n• Formation Service client\n• ANETI - Relations clientèle"
        conseil = "Na7iytek social parfait lil métiers service ! Secteur illi tal9a fih khdma."
    
    elif 'sport' in passion or '7araka' in passion:
        recommendations = "• Coach sportif privé\n• Vendeur articles sport\n• Agent sécurité"
        formations = "• Formation coaching (6 mois)\n• Formation vente spécialisée\n• Formation agent sécurité (1-3 mois)"
        conseil = "Ta9tek sportive t9eder t7ellek bibben ! Ibda b formation 9sira."
    
    elif 'techno' in passion or 'manuel' in personnalite or 'ydayya' in passion:
        recommendations = "• Électricien\n• Plombier\n• Mécanicien auto"
        formations = "• Formation Électricité (1-2 ans)\n• Formation Plomberie (6 mois-1 an)\n• CNFCPP - Mécanique (1-2 ans)"
        conseil = "Métiers techniques matloubiin barcha ! Bech tkoun 3andek khdma garantie ba3ed formation."
    
    else:
        recommendations = "• Agent de sécurité\n• Vendeur\n• Chauffeur professionnel"
        formations = "• Formation sécurité (1-3 mois)\n• Formation vente (3-6 mois)\n• Permis transport (1 mois)"
        conseil = "Bech nla9iw m3a ba3edhna ! Ibda b formation 9sira bech tjarreb illi yo3jbek."
    
    return {
        'recommendations': recommendations,
        'formations': formations,
        'conseil': conseil
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
