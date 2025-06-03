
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
    
    responses = {
        'bonjour': 'Bonjour! Je suis votre assistant pour vous aider à trouver votre métier idéal. Comment puis-je vous aider?',
        'métier': 'Je peux vous aider à découvrir des métiers qui correspondent à votre profil. Avez-vous fait notre questionnaire psychotechnique?',
        'formation': 'Nous avons une base de données de formations disponibles en Tunisie. Quel domaine vous intéresse?',
        'emploi': 'Consultez notre section emplois pour voir les dernières offres disponibles!',
        'age': 'Notre portail s\'adresse aux jeunes de 12 à 35 ans. Quel est votre âge?',
        'aide': 'Je peux vous aider avec: les métiers, les formations, les emplois, et répondre à vos questions sur l\'orientation professionnelle.'
    }
    
    # Recherche de mots-clés dans le message
    for keyword, response in responses.items():
        if keyword in message:
            return jsonify({'response': response})
    
    return jsonify({'response': 'Je ne comprends pas tout à fait. Pouvez-vous reformuler ou me dire si vous cherchez des informations sur les métiers, formations ou emplois?'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
