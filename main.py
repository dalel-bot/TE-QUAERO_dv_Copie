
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
    
    # Questions sur la personnalité et centres d'intérêts
    {
        "id": 5,
        "question": "Qu'est-ce qui te passionne le plus?",
        "options": ["Sport et activités physiques", "Art et créativité", "Technologie et sciences", "Animaux et nature", "Relations humaines et communication", "Commerce et entreprise"],
        "type": "personality"
    },
    {
        "id": 6,
        "question": "Quels sont tes loisirs préférés?",
        "options": ["Lecture et écriture", "Jeux vidéo et informatique", "Activités manuelles et bricolage", "Musique et spectacles", "Sport et compétition", "Voyages et découvertes"],
        "type": "interests"
    },
    {
        "id": 7,
        "question": "Préfères-tu travailler:",
        "options": ["Seul(e), de manière autonome", "En petite équipe", "En grande équipe", "Alternance entre seul et en équipe"],
        "type": "work_style"
    },
    {
        "id": 8,
        "question": "Tu te considères plutôt comme:",
        "options": ["Créatif(ve) et imaginatif(ve)", "Logique et analytique", "Manuel(le) et pratique", "Social(e) et communicatif(ve)", "Organisé(e) et méthodique"],
        "type": "riasec"
    },
    
    # Questions sur les compétences
    {
        "id": 9,
        "question": "Quelles matières préfères-tu à l'école?",
        "options": ["Mathématiques et sciences", "Langues et littérature", "Arts et design", "Sport et éducation physique", "Histoire et géographie", "Informatique et technologie"],
        "type": "subjects"
    },
    {
        "id": 10,
        "question": "As-tu des compétences particulières?",
        "options": ["Langues étrangères", "Informatique et programmation", "Communication et présentation", "Organisation et gestion", "Arts et créativité", "Techniques manuelles"],
        "type": "skills"
    },
    {
        "id": 11,
        "question": "As-tu déjà eu des expériences professionnelles?",
        "options": ["Oui, stage dans le domaine qui m'intéresse", "Oui, job d'été ou saisonnier", "Oui, bénévolat associatif", "Non, aucune expérience", "Oui, aide familiale"],
        "type": "experience"
    },
    
    # Questions sur les aspirations
    {
        "id": 12,
        "question": "Où te vois-tu dans 5-10 ans?",
        "options": ["Dans un emploi stable avec sécurité", "En tant qu'entrepreneur", "Dans un métier créatif", "Aidant les autres", "Voyageant pour le travail", "Dirigeant une équipe"],
        "type": "aspirations"
    },
    {
        "id": 13,
        "question": "Pour toi, réussir sa vie c'est:",
        "options": ["Avoir un bon salaire", "Être utile à la société", "Avoir du temps libre", "Être reconnu dans son domaine", "Avoir un équilibre vie pro/perso", "Créer quelque chose de nouveau"],
        "type": "values"
    },
    {
        "id": 14,
        "question": "Quel type de métier préfères-tu?",
        "options": ["Stable avec horaires réguliers", "Créatif avec liberté", "Utile à la société", "Bien rémunéré", "Avec beaucoup de contacts", "Technique et spécialisé"],
        "type": "job_preference"
    },
    
    # Questions environnement de travail
    {
        "id": 15,
        "question": "Préfères-tu travailler:",
        "options": ["En intérieur, dans un bureau", "En extérieur, dans la nature", "Alternance intérieur/extérieur", "Dans un atelier ou laboratoire", "À domicile", "En déplacement constant"],
        "type": "environment"
    },
    {
        "id": 16,
        "question": "Le contact avec le public:",
        "options": ["J'adore ça, c'est essentiel", "J'aime bien de temps en temps", "Je préfère éviter", "Peu importe", "Seulement avec des collègues"],
        "type": "social_contact"
    },
    {
        "id": 17,
        "question": "Concernant la durée d'études:",
        "options": ["Formation courte (1-2 ans max)", "Formation moyenne (3-4 ans)", "Études longues (5 ans et plus)", "Formation en alternance", "Auto-formation", "Peu importe la durée"],
        "type": "study_duration"
    },
    
    # Questions mobilité
    {
        "id": 18,
        "question": "Es-tu prêt(e) à travailler loin de chez toi?",
        "options": ["Oui, n'importe où en Tunisie", "Oui, dans ma région", "Seulement dans ma ville", "À l'étranger aussi", "Non, proche de chez moi"],
        "type": "mobility"
    },
    
    # Questions RIASEC spécifiques
    {
        "id": 19,
        "question": "Aimes-tu résoudre des problèmes concrets et pratiques?",
        "options": ["Oui, j'adore les défis techniques", "Parfois, selon le problème", "Non, je préfère les idées abstraites", "Seulement en équipe"],
        "type": "riasec_realistic"
    },
    {
        "id": 20,
        "question": "Es-tu attiré(e) par l'expression artistique?",
        "options": ["Oui, c'est ma passion", "J'aime apprécier l'art", "Un peu, en loisir", "Non, pas du tout"],
        "type": "riasec_artistic"
    },
    {
        "id": 21,
        "question": "Te sens-tu à l'aise pour diriger ou convaincre les autres?",
        "options": ["Oui, c'est naturel chez moi", "Parfois, selon le contexte", "Non, je préfère suivre", "J'aimerais apprendre"],
        "type": "riasec_enterprising"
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
    if len(responses) >= 21:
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
        
        # Question 19 (problèmes concrets) - Réaliste
        if responses[18] == 0:  # "Oui, j'adore les défis techniques"
            scores_riasec['realistic'] += 2
        
        # Question 20 (expression artistique) - Artistique
        if responses[19] == 0:  # "Oui, c'est ma passion"
            scores_riasec['artistic'] += 2
        
        # Question 21 (diriger/convaincre) - Entreprenant
        if responses[20] == 0:  # "Oui, c'est naturel chez moi"
            scores_riasec['enterprising'] += 2
    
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

# Session storage pour les conversations
user_sessions = {}

@app.route('/api/chat', methods=['POST'])
def chat_bot():
    message = request.json.get('message', '').lower()
    session_id = request.json.get('session_id', 'default')
    
    # Initialiser la session si elle n'existe pas
    if session_id not in user_sessions:
        user_sessions[session_id] = {
            'step': 0,
            'answers': {},
            'conversation_started': False
        }
    
    session = user_sessions[session_id]
    
    # Démarrage de la conversation
    if any(keyword in message for keyword in ['bonjour', 'salut', 'hello']) and not session['conversation_started']:
        session['conversation_started'] = True
        return jsonify({
            'response': 'Salut ! 😊 Je suis ton assistant d\'orientation. Je vais t\'aider à découvrir quel métier pourrait te plaire. On va discuter comme deux potes, ça te va ?',
            'quick_replies': [
                'Oui, allons-y !',
                'D\'accord, je suis prêt(e)',
                'Parfait !',
                'Commençons'
            ]
        })
    
    # Démarrer l'orientation interactive
    elif any(keyword in message for keyword in ['oui', 'allons', 'accord', 'prêt', 'parfait', 'commençons', 'métier', 'orientation']) and session['step'] == 0:
        session['step'] = 1
        return jsonify({
            'response': 'Cool ! 🎉 Alors, d\'abord dis-moi, tu es un mec ou une fille ? Juste pour que je puisse mieux te parler !',
            'quick_replies': [
                'Je suis un mec',
                'Je suis une fille',
                'Ça change quoi ?'
            ]
        })
    
    # Question 1: Genre
    elif session['step'] == 1:
        if 'mec' in message or 'garçon' in message or 'homme' in message:
            session['answers']['genre'] = 'homme'
            pronoun = 'mec'
        elif 'fille' in message or 'femme' in message:
            session['answers']['genre'] = 'femme'
            pronoun = 'ma belle'
        else:
            pronoun = 'mon pote'
        
        session['step'] = 2
        return jsonify({
            'response': f'Parfait {pronoun} ! Maintenant, quel âge tu as ? Histoire de voir où tu en es dans ton parcours.',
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
            age_comment = "Ah cool, tu es encore au collège/lycée ! Parfait pour réfléchir à ton avenir."
        elif '20-25' in message:
            age_comment = "Super, tu es dans l'âge des études supérieures ou des premiers jobs !"
        else:
            age_comment = "Génial, tu as de l'expérience de vie, ça va nous aider !"
        
        return jsonify({
            'response': f'{age_comment} Et niveau études, tu en es où actuellement ?',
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
            'response': 'Cool ! Et tu habites dans quelle ville ? Ça m\'aidera à te proposer des trucs près de chez toi.',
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
            'response': 'Parfait ! Bon maintenant, dis-moi franchement : qu\'est-ce qui te fait vibrer dans la vie ? Qu\'est-ce qui te passionne vraiment ?',
            'quick_replies': [
                'Le sport et bouger',
                'L\'art et la créativité',
                'La techno et les sciences',
                'Les animaux et la nature',
                'Parler avec les gens',
                'Le business'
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
            'response': f'{passion_response}Et sinon, pendant ton temps libre, qu\'est-ce que tu aimes faire ? Tes hobbies, tes activités préférées ?',
            'quick_replies': [
                'Lire et écrire',
                'Jeux vidéo et ordi',
                'Bricoler avec mes mains',
                'Musique et spectacles',
                'Sport et compét',
                'Voyager et découvrir'
            ]
        })
    
    # Question 6: Loisirs
    elif session['step'] == 6:
        session['answers']['loisirs'] = message
        session['step'] = 7
        return jsonify({
            'response': 'Cool ! Une question importante : tu préfères bosser comment ? Seul(e) dans ton coin, ou plutôt avec d\'autres personnes ?',
            'quick_replies': [
                'Seul(e), tranquille',
                'En petite équipe sympa',
                'En grosse équipe',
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
            'response': 'Nickel ! Dans 5-10 ans, tu te vois où ? Qu\'est-ce qui serait le top pour toi ?',
            'quick_replies': [
                'Job stable et sécurisé',
                'Créer ma boîte',
                'Métier créatif et libre',
                'Aider les autres',
                'Voyager pour le boulot',
                'Diriger une équipe'
            ]
        })
    
    # Question 10: Aspirations
    elif session['step'] == 10:
        session['answers']['aspirations'] = message
        session['step'] = 11
        return jsonify({
            'response': 'Cool ! Dernière question : pour toi, réussir sa vie, ça veut dire quoi concrètement ?',
            'quick_replies': [
                'Avoir un bon salaire',
                'Être utile à la société',
                'Avoir du temps libre',
                'Être reconnu(e)',
                'Équilibre vie pro/perso',
                'Créer quelque chose'
            ]
        })
    
    # Analyse finale
    elif session['step'] == 11:
        session['answers']['valeurs'] = message
        session['step'] = 12
        
        # Analyser le profil
        analysis = analyze_conversation_profile(session['answers'])
        
        return jsonify({
            'response': f'''Waouh, merci pour cette super discussion ! 🎯

D'après ce que tu m'as dit, je pense que tu pourrais vraiment kiffer ces métiers :

🔥 **Mes recommendations pour toi :**
{analysis['recommendations']}

🎓 **Formations qui pourraient t'intéresser :**
{analysis['formations']}

💡 **Mon conseil perso :**
{analysis['conseil']}

Tu veux qu'on discute d'un métier en particulier ? Ou tu as des questions ?''',
            'quick_replies': [
                'Parle-moi du premier métier',
                'Comment faire pour y arriver ?',
                'D\'autres suggestions ?',
                'Recommencer la discussion'
            ]
        })
    
    # Gestion post-analyse
    elif session['step'] >= 12:
        if 'premier métier' in message:
            return jsonify({
                'response': 'Je vais te détailler le premier métier que je t\'ai recommandé. C\'est parti !',
                'quick_replies': ['Cool !', 'Dis-moi tout', 'J\'écoute']
            })
        elif 'recommencer' in message:
            user_sessions[session_id] = {'step': 0, 'answers': {}, 'conversation_started': False}
            return jsonify({
                'response': 'Pas de souci ! On repart de zéro. Salut ! 😊',
                'quick_replies': ['Salut !', 'Hello', 'Bonjour']
            })
        else:
            return jsonify({
                'response': 'Cool ! Qu\'est-ce que tu veux savoir d\'autre ? Je suis là pour t\'aider !',
                'quick_replies': [
                    'Voir d\'autres métiers',
                    'Parler formations',
                    'Conseils pour réussir',
                    'Recommencer'
                ]
            })
    
    # Cas par défaut
    else:
        return jsonify({
            'response': 'Salut ! 😊 Je suis ton pote pour l\'orientation. Tu veux qu\'on discute pour trouver ton métier idéal ?',
            'quick_replies': [
                'Oui, allons-y !',
                'Ça m\'intéresse',
                'Pourquoi pas !',
                'Comment ça marche ?'
            ]
        })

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
        conseil = "La tech recrute ! Les formations courtes te permettront de trouver du travail rapidement."
    
    elif 'art' in passion or 'créativ' in personnalite or 'arts' in matieres or 'manuel' in personnalite:
        recommendations = "• Couturier/Couturière\n• Coiffeur/Coiffeuse\n• Artisan créatif"
        formations = "• Formation Couture (1-2 ans)\n• CAP Coiffure (1-2 ans)\n• Centres artisanaux"
        conseil = "Tes mains créatives sont un atout ! L'artisanat offre de belles opportunités en Tunisie."
    
    elif 'gens' in passion or 'social' in personnalite:
        recommendations = "• Vendeur/Vendeuse\n• Serveur/Serveuse\n• Agent d'accueil"
        formations = "• Formation Vente (3-6 mois)\n• Formation Service client\n• ANETI - Relations clientèle"
        conseil = "Ton côté social est parfait pour les métiers de service ! C'est un secteur qui recrute."
    
    elif 'sport' in passion:
        recommendations = "• Coach sportif privé\n• Vendeur articles sport\n• Agent sécurité"
        formations = "• Formation coaching (6 mois)\n• Formation vente spécialisée\n• Formation agent sécurité (1-3 mois)"
        conseil = "Ton énergie sportive peut t'ouvrir plusieurs portes ! Commence par une formation courte."
    
    elif 'techno' in passion or 'manuel' in personnalite:
        recommendations = "• Électricien\n• Plombier\n• Mécanicien auto"
        formations = "• Formation Électricité (1-2 ans)\n• Formation Plomberie (6 mois-1 an)\n• CNFCPP - Mécanique (1-2 ans)"
        conseil = "Les métiers techniques sont très demandés ! Tu auras du travail garanti après la formation."
    
    else:
        recommendations = "• Agent de sécurité\n• Vendeur\n• Chauffeur professionnel"
        formations = "• Formation sécurité (1-3 mois)\n• Formation vente (3-6 mois)\n• Permis transport (1 mois)"
        conseil = "On va trouver ensemble ! Commence par une formation courte pour tester ce qui te plaît."
    
    return {
        'recommendations': recommendations,
        'formations': formations,
        'conseil': conseil
    }

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
