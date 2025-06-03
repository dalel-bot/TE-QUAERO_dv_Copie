
from flask import Flask, render_template, request, jsonify
import json
import random

app = Flask(__name__)

# Base de données des questions psychotechniques basées sur le modèle RIASEC
questions_psychotechniques = [
    # Questions démographiques de base
    {
        "id": 1,
        "question": "Tu es:",
        "options": ["Un homme", "Une femme"],
        "type": "demographic"
    },
    {
        "id": 2,
        "question": "Quelle est ta tranche d'âge?",
        "options": ["12-15 ans", "16–19 ans", "20–25 ans", "26-35 ans"],
        "type": "demographic"
    },
    {
        "id": 3,
        "question": "Quel est ton niveau d'études actuel?",
        "options": ["Primaire", "Collège", "Lycée", "Université", "Formation professionnelle", "Déjà diplômé"],
        "type": "education"
    },
    {
        "id": 4,
        "question": "Quelle est ta zone géographique (ville)?",
        "options": [
            "Tunis", "Sfax", "Sousse", "Monastir", "Nabeul", "Ariana", 
            "Ben Arous", "La Manouba", "Bizerte", "Gabès", "Kairouan",
            "Mahdia", "Gafsa", "Kasserine", "Sidi Bouzid", "Béja", 
            "Jendouba", "Le Kef", "Siliana", "Zaghouan", "Médenine", 
            "Tataouine", "Kébili", "Tozeur"
        ],
        "type": "geographic"
    },
    
    # 1. Questions sur la personnalité et les centres d'intérêts
    {
        "id": 5,
        "question": "Qu'est-ce qui te passionne ? (ex : sport, art, technologie, animaux, etc.)",
        "options": ["Sport et activités physiques", "Art et créativité", "Technologie et sciences", "Animaux et nature", "Relations humaines et communication", "Commerce et entreprise"],
        "type": "personality"
    },
    {
        "id": 6,
        "question": "Quels sont tes loisirs ou activités préférées ?",
        "options": ["Lecture et écriture", "Jeux vidéo et informatique", "Activités manuelles et bricolage", "Musique et spectacles", "Sport et compétition", "Voyages et découvertes"],
        "type": "interests"
    },
    {
        "id": 7,
        "question": "Préfères-tu travailler seul ou en équipe ?",
        "options": ["Seul(e), de manière autonome", "En petite équipe (2-5 personnes)", "En grande équipe (6+ personnes)", "Alternance entre seul et en équipe"],
        "type": "work_style"
    },
    {
        "id": 8,
        "question": "Es-tu plutôt créatif, logique, manuel, ou social ?",
        "options": ["Créatif(ve) et imaginatif(ve)", "Logique et analytique", "Manuel(le) et pratique", "Social(e) et communicatif(ve)", "Organisé(e) et méthodique"],
        "type": "riasec"
    },
    {
        "id": 9,
        "question": "Qu'est-ce qui te fait vibrer dans la vie ?",
        "options": ["Créer quelque chose de nouveau", "Aider les autres", "Résoudre des problèmes complexes", "Découvrir et apprendre", "Diriger et organiser", "Construire de mes mains"],
        "type": "motivation"
    },
    
    # 2. Questions sur les compétences et les matières scolaires
    {
        "id": 10,
        "question": "Quelles sont les matières que tu préfères à l'école ? Celles dans lesquelles tu réussis le mieux ?",
        "options": ["Mathématiques et sciences", "Langues et littérature", "Arts et design", "Sport et éducation physique", "Histoire et géographie", "Informatique et technologie"],
        "type": "subjects"
    },
    {
        "id": 11,
        "question": "As-tu des compétences particulières (ex : langues, informatique, organisation, communication) ?",
        "options": ["Langues étrangères", "Informatique et programmation", "Communication et présentation", "Organisation et gestion", "Arts et créativité", "Techniques manuelles"],
        "type": "skills"
    },
    {
        "id": 12,
        "question": "As-tu déjà eu des expériences (stages, bénévolat, jobs) qui t'ont plu ou déplu ?",
        "options": ["Oui, stage dans le domaine qui m'intéresse", "Oui, job d'été très enrichissant", "Oui, bénévolat associatif passionnant", "Oui, mais expérience décevante", "Non, aucune expérience", "Oui, aide familiale"],
        "type": "experience"
    },
    
    # 3. Questions sur les aspirations et les valeurs
    {
        "id": 13,
        "question": "Où te vois-tu dans cinq ou dix ans ?",
        "options": ["Dans un emploi stable avec sécurité", "En tant qu'entrepreneur", "Dans un métier créatif et libre", "Aidant les autres et la société", "Voyageant pour le travail", "Dirigeant une équipe ou entreprise"],
        "type": "aspirations"
    },
    {
        "id": 14,
        "question": "Qu'est-ce que « réussir ta vie » signifie pour toi ?",
        "options": ["Avoir un bon salaire et sécurité financière", "Être utile à la société", "Avoir du temps libre et équilibre", "Être reconnu dans son domaine", "Avoir une famille épanouie", "Créer quelque chose d'impactant"],
        "type": "values"
    },
    {
        "id": 15,
        "question": "Préfères-tu avoir un métier stable, créatif, utile à la société, bien payé, ou autre ?",
        "options": ["Stable avec horaires réguliers", "Créatif avec liberté", "Utile à la société", "Bien rémunéré", "Avec beaucoup de contacts", "Technique et spécialisé"],
        "type": "job_preference"
    },
    {
        "id": 16,
        "question": "Qu'est-ce qui te manque dans tes expériences actuelles ou passées ?",
        "options": ["Plus de créativité", "Plus de contact humain", "Plus de défis techniques", "Plus d'autonomie", "Plus de reconnaissance", "Plus de sens/utilité"],
        "type": "missing_elements"
    },
    
    # 4. Questions sur les préférences d'environnement de travail
    {
        "id": 17,
        "question": "Préfères-tu travailler en intérieur ou en extérieur ?",
        "options": ["En intérieur, dans un bureau", "En extérieur, dans la nature", "Alternance intérieur/extérieur", "Dans un atelier ou laboratoire", "À domicile", "En déplacement constant"],
        "type": "environment"
    },
    {
        "id": 18,
        "question": "Aimes-tu le contact avec le public ou préfères-tu un travail plus discret ?",
        "options": ["J'adore le contact avec le public", "J'aime bien de temps en temps", "Je préfère un travail discret", "Peu importe", "Seulement avec des collègues"],
        "type": "social_contact"
    },
    {
        "id": 19,
        "question": "Es-tu prêt à étudier longtemps ou préfères-tu une formation courte ?",
        "options": ["Formation courte (1-2 ans max)", "Formation moyenne (3-4 ans)", "Études longues (5 ans et plus)", "Formation en alternance", "Auto-formation", "Peu importe la durée"],
        "type": "study_duration"
    },
    {
        "id": 20,
        "question": "Peux-tu envisager de travailler loin de chez toi ?",
        "options": ["Oui, n'importe où en Tunisie", "Oui, dans ma région", "Seulement dans ma ville", "À l'étranger aussi", "Non, proche de chez moi"],
        "type": "mobility"
    },
    
    # 5. Questions sur la mobilité et les contraintes personnelles
    {
        "id": 21,
        "question": "Es-tu prêt à déménager pour tes études ou ton futur métier ?",
        "options": ["Oui, sans problème", "Oui, mais dans la région", "Seulement pour des études", "Seulement pour un emploi exceptionnel", "Non, je préfère rester"],
        "type": "relocation"
    },
    {
        "id": 22,
        "question": "As-tu des contraintes personnelles à prendre en compte (mobilité, santé, famille) ?",
        "options": ["Aucune contrainte particulière", "Contraintes familiales", "Contraintes de santé", "Contraintes financières", "Contraintes de transport", "Autres contraintes"],
        "type": "constraints"
    },
    
    # 6. Questions inspirées du modèle RIASEC
    {
        "id": 23,
        "question": "Aimes-tu résoudre des problèmes concrets ?",
        "options": ["Oui, j'adore les défis techniques", "Parfois, selon le problème", "Non, je préfère les idées abstraites", "Seulement en équipe"],
        "type": "riasec_realistic"
    },
    {
        "id": 24,
        "question": "Es-tu attiré par l'expression artistique ?",
        "options": ["Oui, c'est ma passion", "J'aime apprécier l'art", "Un peu, en loisir", "Non, pas du tout"],
        "type": "riasec_artistic"
    },
    {
        "id": 25,
        "question": "Te sens-tu à l'aise pour diriger ou convaincre les autres ?",
        "options": ["Oui, c'est naturel chez moi", "Parfois, selon le contexte", "Non, je préfère suivre", "J'aimerais apprendre"],
        "type": "riasec_enterprising"
    },
    
    # Questions additionnelles pour identifier les centres d'intérêt
    {
        "id": 26,
        "question": "Qu'aimes-tu faire pendant ton temps libre ?",
        "options": ["Activités créatives (dessin, musique, écriture)", "Activités sportives ou physiques", "Jeux et technologies", "Lecture et apprentissage", "Sorties et socialisation", "Bricolage et construction"],
        "type": "free_time"
    },
    {
        "id": 27,
        "question": "Quelles tâches te donnent de l'énergie (et lesquelles t'ennuient) ?",
        "options": ["Créer et innover", "Analyser et résoudre", "Aider et conseiller", "Organiser et planifier", "Construire et réparer", "Diriger et décider"],
        "type": "energizing_tasks"
    },
    {
        "id": 28,
        "question": "Si tu pouvais passer une journée dans n'importe quel métier, lequel choisirais-tu ?",
        "options": ["Médecin ou infirmier", "Ingénieur ou développeur", "Artiste ou designer", "Entrepreneur ou manager", "Enseignant ou formateur", "Technicien ou artisan"],
        "type": "dream_job"
    }
]

# Base de données des métiers
metiers_database = {
    "informatique": [
        {"nom": "Développeur Web", "description": "Création de sites et applications web", "niveau": "Bac+2/3"},
        {"nom": "Analyste de données", "description": "Analyse et interprétation des données", "niveau": "Bac+3/5"},
        {"nom": "Administrateur système", "description": "Gestion des systèmes informatiques", "niveau": "Bac+2/3"}
    ],
    "social": [
        {"nom": "Psychologue", "description": "Accompagnement psychologique", "niveau": "Bac+5"},
        {"nom": "Travailleur social", "description": "Aide aux personnes en difficulté", "niveau": "Bac+3"},
        {"nom": "Éducateur spécialisé", "description": "Accompagnement éducatif", "niveau": "Bac+3"}
    ],
    "créatif": [
        {"nom": "Designer graphique", "description": "Création visuelle et graphique", "niveau": "Bac+2/3"},
        {"nom": "Architecte", "description": "Conception de bâtiments", "niveau": "Bac+5"},
        {"nom": "Photographe", "description": "Prise de photos professionnelles", "niveau": "Formation courte"}
    ],
    "technique": [
        {"nom": "Ingénieur mécanique", "description": "Conception de machines", "niveau": "Bac+5"},
        {"nom": "Technicien maintenance", "description": "Réparation d'équipements", "niveau": "Bac+2"},
        {"nom": "Électricien", "description": "Installation électrique", "niveau": "CAP/BEP"}
    ]
}

# Base de données des formations
formations_database = {
    "informatique": [
        {"nom": "BTS Informatique", "durée": "2 ans", "lieu": "Tunis, Sfax"},
        {"nom": "Licence en Informatique", "durée": "3 ans", "lieu": "Universités publiques"},
        {"nom": "Formation Développement Web", "durée": "6 mois", "lieu": "Centres privés"}
    ],
    "social": [
        {"nom": "Licence en Psychologie", "durée": "3 ans", "lieu": "Universités publiques"},
        {"nom": "DUT Carrières Sociales", "durée": "2 ans", "lieu": "IUT Tunisie"},
        {"nom": "Formation Travail Social", "durée": "1 an", "lieu": "Instituts spécialisés"}
    ]
}

# Base de données des offres d'emploi
offres_emploi = [
    {"titre": "Développeur Junior", "entreprise": "TechTunisia", "lieu": "Tunis", "type": "CDI"},
    {"titre": "Assistant Social", "entreprise": "ONG Espoir", "lieu": "Sfax", "type": "CDD"},
    {"titre": "Designer UI/UX", "entreprise": "Creative Agency", "lieu": "Sousse", "type": "Freelance"},
    {"titre": "Technicien IT", "entreprise": "InfoServices", "lieu": "Monastir", "type": "CDI"}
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
    if len(responses) >= 28:
        profil['passion'] = questions_psychotechniques[4]['options'][responses[4]] if responses[4] < len(questions_psychotechniques[4]['options']) else None
        profil['style_travail'] = questions_psychotechniques[6]['options'][responses[6]] if responses[6] < len(questions_psychotechniques[6]['options']) else None
        profil['personnalite'] = questions_psychotechniques[7]['options'][responses[7]] if responses[7] < len(questions_psychotechniques[7]['options']) else None
        profil['aspirations'] = questions_psychotechniques[12]['options'][responses[12]] if responses[12] < len(questions_psychotechniques[12]['options']) else None
        profil['valeurs'] = questions_psychotechniques[13]['options'][responses[13]] if responses[13] < len(questions_psychotechniques[13]['options']) else None
        profil['mobilite'] = questions_psychotechniques[19]['options'][responses[19]] if responses[19] < len(questions_psychotechniques[19]['options']) else None
    
    # Analyse RIASEC et recommandations
    scores_riasec = {
        'realistic': 0,
        'investigative': 0,
        'artistic': 0,
        'social': 0,
        'enterprising': 0,
        'conventional': 0
    }
    
    # Calculer les scores RIASEC basés sur les réponses
    if len(responses) >= 28:
        # Question 5 (passion)
        passion_map = {
            0: 'realistic',    # Sport
            1: 'artistic',     # Art
            2: 'investigative', # Technologie
            3: 'realistic',    # Animaux/nature
            4: 'social',       # Relations humaines
            5: 'enterprising'  # Commerce
        }
        if responses[4] in passion_map:
            scores_riasec[passion_map[responses[4]]] += 2
        
        # Question 8 (personnalité)
        personality_map = {
            0: 'artistic',     # Créatif
            1: 'investigative', # Logique
            2: 'realistic',    # Manuel
            3: 'social',       # Social
            4: 'conventional'  # Organisé
        }
        if responses[7] in personality_map:
            scores_riasec[personality_map[responses[7]]] += 2
        
        # Question 9 (ce qui fait vibrer)
        vibration_map = {
            0: 'artistic',     # Créer
            1: 'social',       # Aider
            2: 'investigative', # Résoudre
            3: 'investigative', # Découvrir
            4: 'enterprising',  # Diriger
            5: 'realistic'     # Construire
        }
        if responses[8] in vibration_map:
            scores_riasec[vibration_map[responses[8]]] += 2
        
        # Question 23 (problèmes concrets) - Réaliste
        if responses[22] == 0:  # "Oui, j'adore les défis techniques"
            scores_riasec['realistic'] += 2
        
        # Question 24 (expression artistique) - Artistique
        if responses[23] == 0:  # "Oui, c'est ma passion"
            scores_riasec['artistic'] += 2
        
        # Question 25 (diriger/convaincre) - Entreprenant
        if responses[24] == 0:  # "Oui, c'est naturel chez moi"
            scores_riasec['enterprising'] += 2
        
        # Question 27 (tâches énergisantes)
        energy_map = {
            0: 'artistic',     # Créer
            1: 'investigative', # Analyser
            2: 'social',       # Aider
            3: 'conventional', # Organiser
            4: 'realistic',    # Construire
            5: 'enterprising'  # Diriger
        }
        if responses[26] in energy_map:
            scores_riasec[energy_map[responses[26]]] += 2
        
        # Question 28 (métier d'un jour)
        dream_map = {
            0: 'social',       # Médecin
            1: 'investigative', # Ingénieur
            2: 'artistic',     # Artiste
            3: 'enterprising', # Entrepreneur
            4: 'social',       # Enseignant
            5: 'realistic'     # Technicien
        }
        if responses[27] in dream_map:
            scores_riasec[dream_map[responses[27]]] += 3  # Plus de poids pour cette question
    
    # Déterminer le profil RIASEC dominant
    profil_dominant = max(scores_riasec.items(), key=lambda x: x[1])[0]
    
    # Mapper les profils RIASEC vers les domaines
    riasec_to_domain = {
        'realistic': 'technique',
        'investigative': 'informatique',
        'artistic': 'créatif',
        'social': 'social',
        'enterprising': 'informatique',  # Peut inclure entrepreneuriat
        'conventional': 'technique'
    }
    
    domaine_recommande = riasec_to_domain.get(profil_dominant, 'général')
    metiers_recommandes = metiers_database.get(domaine_recommande, [])
    formations_recommandees = formations_database.get(domaine_recommande, formations_database.get('informatique', []))
    
    # Message personnalisé basé sur l'analyse
    message = f"Profil analysé: {profil['genre']} de {profil['age']}, niveau {profil['education']}, basé(e) à {profil['ville']}. "
    message += f"Profil RIASEC dominant: {profil_dominant.title()}. "
    if profil['passion']:
        message += f"Passionné(e) par: {profil['passion']}."
    
    return jsonify({
        'profil': profil,
        'riasec_scores': scores_riasec,
        'profil_dominant': profil_dominant,
        'domaine': domaine_recommande,
        'metiers': metiers_recommandes,
        'formations': formations_recommandees,
        'message': message,
        'conseils': generer_conseils_personnalises(profil_dominant, profil)
    })

def generer_conseils_personnalises(profil_dominant, profil):
    conseils = {
        'realistic': [
            "Vous êtes fait(e) pour les métiers concrets et techniques",
            "Considérez les formations en ingénierie ou métiers techniques",
            "Les stages pratiques vous conviendraient parfaitement"
        ],
        'investigative': [
            "Votre esprit analytique est votre force",
            "Les domaines scientifiques et technologiques vous attendent",
            "Pensez aux études supérieures en sciences ou informatique"
        ],
        'artistic': [
            "Votre créativité est un atout majeur",
            "Explorez les métiers du design, de l'art et de la communication",
            "Les formations artistiques correspondent à votre profil"
        ],
        'social': [
            "Vous excellez dans les relations humaines",
            "Les métiers d'aide et d'accompagnement vous correspondent",
            "Considérez les formations en psychologie ou travail social"
        ],
        'enterprising': [
            "Vous avez l'âme d'un leader",
            "Les métiers du commerce et de la gestion vous attendent",
            "Pensez aux formations en business ou entrepreneuriat"
        ],
        'conventional': [
            "Votre sens de l'organisation est remarquable",
            "Les métiers administratifs et de gestion vous correspondent",
            "Explorez les formations en comptabilité ou administration"
        ]
    }
    
    return conseils.get(profil_dominant, ["Continuez à explorer vos intérêts pour affiner votre orientation"])

@app.route('/api/chat', methods=['POST'])
def chat_bot():
    message = request.json.get('message', '').lower()
    
    # Réponses avec options interactives
    if any(keyword in message for keyword in ['bonjour', 'salut', 'hello']):
        return jsonify({
            'response': 'Bonjour! 👋 Je suis votre assistant d\'orientation professionnelle. Comment puis-je vous aider aujourd\'hui?',
            'quick_replies': [
                'Découvrir mon métier idéal',
                'Voir les formations',
                'Chercher un emploi',
                'Comment ça marche?'
            ]
        })
    
    elif any(keyword in message for keyword in ['métier', 'profession', 'carrière', 'travail']):
        return jsonify({
            'response': 'Excellent choix! 🎯 Pour vous aider à trouver votre métier idéal, j\'ai plusieurs options:',
            'quick_replies': [
                'Faire le test psychotechnique',
                'Explorer par domaine',
                'Voir des exemples de métiers',
                'Retour au menu'
            ],
            'suggestions': [
                {'text': 'Test psychotechnique', 'action': '/questionnaire'},
                {'text': 'Domaines disponibles', 'data': list(metiers_database.keys())}
            ]
        })
    
    elif any(keyword in message for keyword in ['formation', 'étude', 'université', 'école']):
        return jsonify({
            'response': 'Parfait! 🎓 Voici les formations disponibles en Tunisie:',
            'quick_replies': [
                'Formations en informatique',
                'Formations sociales',
                'Toutes les formations',
                'Retour au menu'
            ],
            'suggestions': [
                {'text': 'Voir toutes les formations', 'action': '/formations'}
            ]
        })
    
    elif any(keyword in message for keyword in ['emploi', 'job', 'recrutement', 'offre']):
        return jsonify({
            'response': 'Super! 💼 Je peux vous aider à trouver des opportunités d\'emploi:',
            'quick_replies': [
                'Offres récentes',
                'Par domaine',
                'Par ville',
                'Conseils CV'
            ],
            'suggestions': [
                {'text': 'Voir toutes les offres', 'action': '/emplois'}
            ]
        })
    
    elif 'informatique' in message:
        metiers = metiers_database.get('informatique', [])
        formations = formations_database.get('informatique', [])
        response = f"🖥️ **Domaine Informatique:**\n\n**Métiers populaires:**\n"
        for metier in metiers[:3]:
            response += f"• {metier['nom']}: {metier['description']}\n"
        response += f"\n**Formations disponibles:**\n"
        for formation in formations[:2]:
            response += f"• {formation['nom']} ({formation['durée']})\n"
        
        return jsonify({
            'response': response,
            'quick_replies': [
                'Plus de détails',
                'Autres domaines',
                'Faire le test',
                'Retour au menu'
            ]
        })
    
    elif any(keyword in message for keyword in ['âge', 'age', 'ans']):
        return jsonify({
            'response': 'Notre portail s\'adresse aux jeunes Tunisiens de 12 à 35 ans. 👨‍🎓👩‍🎓 Quel est votre âge?',
            'quick_replies': [
                '12-18 ans (Lycéen)',
                '19-25 ans (Étudiant)',
                '26-35 ans (Professionnel)',
                'Préfère ne pas dire'
            ]
        })
    
    elif any(keyword in message for keyword in ['comment', 'aide', 'help', 'marche']):
        return jsonify({
            'response': '''🚀 **Comment utiliser notre portail:**

1. **Test Psychotechnique** - Découvrez vos aptitudes
2. **Chatbot** - Posez vos questions (c'est moi!)
3. **Formations** - Explorez les options d'études
4. **Emplois** - Trouvez des opportunités

Que voulez-vous faire en premier?''',
            'quick_replies': [
                'Commencer le test',
                'Explorer les métiers',
                'Voir les formations',
                'Chercher un emploi'
            ]
        })
    
    elif any(keyword in message for keyword in ['test', 'questionnaire', 'psychotechnique']):
        return jsonify({
            'response': 'Excellent! 📋 Le test psychotechnique vous aidera à identifier vos préférences et aptitudes professionnelles. Il ne prend que quelques minutes.',
            'quick_replies': [
                'Commencer maintenant',
                'En savoir plus',
                'Voir un exemple',
                'Retour au menu'
            ],
            'suggestions': [
                {'text': 'Commencer le test', 'action': '/questionnaire'}
            ]
        })
    
    else:
        return jsonify({
            'response': 'Je ne suis pas sûr de comprendre. 🤔 Voici ce que je peux faire pour vous:',
            'quick_replies': [
                'Trouver mon métier',
                'Voir les formations',
                'Offres d\'emploi',
                'Comment ça marche?'
            ]
        })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
