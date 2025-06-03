
from flask import Flask, render_template, request, jsonify
import json
import random

app = Flask(__name__)

# Base de données des questions psychotechniques
questions_psychotechniques = [
    {
        "id": 1,
        "question": "Préférez-vous travailler avec des données et des chiffres ou avec des personnes?",
        "options": ["Données et chiffres", "Personnes", "Les deux", "Ni l'un ni l'autre"],
        "domaines": ["informatique", "finance", "social", "créatif"]
    },
    {
        "id": 2,
        "question": "Dans quel environnement préférez-vous travailler?",
        "options": ["Bureau", "Extérieur", "Laboratoire", "Atelier"],
        "domaines": ["administratif", "agriculture", "scientifique", "technique"]
    },
    {
        "id": 3,
        "question": "Quel type d'activité vous motive le plus?",
        "options": ["Résoudre des problèmes", "Créer quelque chose", "Aider les autres", "Analyser des informations"],
        "domaines": ["technique", "créatif", "social", "analytique"]
    },
    {
        "id": 4,
        "question": "Comment préférez-vous apprendre?",
        "options": ["En pratiquant", "En lisant", "En écoutant", "En observant"],
        "domaines": ["manuel", "théorique", "auditif", "visuel"]
    },
    {
        "id": 5,
        "question": "Quel est votre niveau de tolérance au stress?",
        "options": ["Très élevé", "Élevé", "Modéré", "Faible"],
        "domaines": ["urgence", "commercial", "routine", "créatif"]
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
    
    # Analyse simple basée sur les réponses
    domaines_score = {}
    
    for i, response in enumerate(responses):
        if i < len(questions_psychotechniques):
            question = questions_psychotechniques[i]
            option_index = response
            if 0 <= option_index < len(question['domaines']):
                domaine = question['domaines'][option_index]
                domaines_score[domaine] = domaines_score.get(domaine, 0) + 1
    
    # Trouver le domaine avec le plus haut score
    if domaines_score:
        domaine_recommande = max(domaines_score, key=domaines_score.get)
        metiers_recommandes = metiers_database.get(domaine_recommande, [])
        formations_recommandees = formations_database.get(domaine_recommande, [])
    else:
        domaine_recommande = "général"
        metiers_recommandes = []
        formations_recommandees = []
    
    return jsonify({
        'domaine': domaine_recommande,
        'metiers': metiers_recommandes,
        'formations': formations_recommandees,
        'score': domaines_score
    })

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
