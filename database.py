
import sqlite3
from datetime import datetime
import json

def init_database():
    """Initialiser la base de données"""
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    # Table pour stocker les réponses des candidats
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS candidate_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT UNIQUE,
            name TEXT,
            email TEXT,
            phone TEXT,
            responses JSON,
            riasec_scores JSON,
            recommendations JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Table pour les conversations chatbot
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS chatbot_conversations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT,
            message_user TEXT,
            message_bot TEXT,
            conversation_step INTEGER,
            conversation_data JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (session_id) REFERENCES candidate_responses(session_id)
        )
    ''')
    
    # Table pour les statistiques
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS statistics (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            total_users INTEGER DEFAULT 0,
            most_common_profile TEXT,
            popular_domains JSON,
            age_distribution JSON,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

def save_candidate_response(session_id, responses, analysis_result, candidate_info=None):
    """Sauvegarder les réponses d'un candidat"""
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT OR REPLACE INTO candidate_responses 
            (session_id, name, email, phone, responses, riasec_scores, recommendations, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            session_id,
            candidate_info.get('name', '') if candidate_info else '',
            candidate_info.get('email', '') if candidate_info else '',
            candidate_info.get('phone', '') if candidate_info else '',
            json.dumps(responses),
            json.dumps(analysis_result.get('riasec_scores', {})),
            json.dumps(analysis_result.get('metiers', [])),
            datetime.now().isoformat()
        ))
        conn.commit()
        return True
    except Exception as e:
        print(f"Erreur sauvegarde: {e}")
        return False
    finally:
        conn.close()

def get_candidate_history(session_id):
    """Récupérer l'historique d'un candidat"""
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM candidate_responses WHERE session_id = ?
    ''', (session_id,))
    
    result = cursor.fetchone()
    conn.close()
    
    if result:
        return {
            'id': result[0],
            'session_id': result[1],
            'name': result[2],
            'email': result[3],
            'phone': result[4],
            'responses': json.loads(result[5]) if result[5] else [],
            'riasec_scores': json.loads(result[6]) if result[6] else {},
            'recommendations': json.loads(result[7]) if result[7] else [],
            'created_at': result[8],
            'updated_at': result[9]
        }
    return None

def update_statistics():
    """Mettre à jour les statistiques globales"""
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    # Compter total utilisateurs
    cursor.execute('SELECT COUNT(*) FROM candidate_responses')
    total_users = cursor.fetchone()[0]
    
    # Analyser profils dominants
    cursor.execute('SELECT riasec_scores FROM candidate_responses WHERE riasec_scores IS NOT NULL')
    profiles = cursor.fetchall()
    
    profile_counts = {}
    for profile_data in profiles:
        if profile_data[0]:
            scores = json.loads(profile_data[0])
            dominant = max(scores.items(), key=lambda x: x[1])[0] if scores else 'unknown'
            profile_counts[dominant] = profile_counts.get(dominant, 0) + 1
    
    most_common = max(profile_counts.items(), key=lambda x: x[1])[0] if profile_counts else 'unknown'
    
    # Sauvegarder statistiques
    cursor.execute('''
        INSERT OR REPLACE INTO statistics 
        (id, total_users, most_common_profile, popular_domains, created_at)
        VALUES (1, ?, ?, ?, ?)
    ''', (
        total_users,
        most_common,
        json.dumps(profile_counts),
        datetime.now().isoformat()
    ))
    
    conn.commit()
    conn.close()

def save_chatbot_conversation(session_id, user_message, bot_response, step, conversation_data=None):
    """Sauvegarder une conversation chatbot"""
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO chatbot_conversations 
            (session_id, message_user, message_bot, conversation_step, conversation_data, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            session_id,
            user_message,
            bot_response,
            step,
            json.dumps(conversation_data) if conversation_data else None,
            datetime.now().isoformat()
        ))
        conn.commit()
        return True
    except Exception as e:
        print(f"Erreur sauvegarde conversation: {e}")
        return False
    finally:
        conn.close()

def get_chatbot_history(session_id):
    """Récupérer l'historique des conversations chatbot"""
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT * FROM chatbot_conversations 
        WHERE session_id = ? 
        ORDER BY created_at ASC
    ''', (session_id,))
    
    conversations = cursor.fetchall()
    conn.close()
    
    return [{
        'id': conv[0],
        'session_id': conv[1],
        'user_message': conv[2],
        'bot_response': conv[3],
        'step': conv[4],
        'conversation_data': json.loads(conv[5]) if conv[5] else {},
        'created_at': conv[6]
    } for conv in conversations]

def save_chatbot_profile_analysis(session_id, chatbot_answers):
    """Sauvegarder l'analyse du profil chatbot dans le profil principal"""
    conn = sqlite3.connect('orientation_responses.db')
    cursor = conn.cursor()
    
    try:
        # Vérifier si le candidat existe déjà
        cursor.execute('SELECT id FROM candidate_responses WHERE session_id = ?', (session_id,))
        existing = cursor.fetchone()
        
        # Créer une analyse RIASEC basée sur les réponses chatbot
        chatbot_analysis = analyze_conversation_profile(chatbot_answers)
        
        if existing:
            # Mettre à jour le profil existant avec les données chatbot
            cursor.execute('''
                UPDATE candidate_responses 
                SET recommendations = ?, updated_at = ?
                WHERE session_id = ?
            ''', (
                json.dumps({
                    'chatbot_analysis': chatbot_analysis,
                    'conversation_answers': chatbot_answers,
                    'source': 'chatbot_conversation'
                }),
                datetime.now().isoformat(),
                session_id
            ))
        else:
            # Créer un nouveau profil basé sur le chatbot
            cursor.execute('''
                INSERT INTO candidate_responses 
                (session_id, responses, recommendations, created_at)
                VALUES (?, ?, ?, ?)
            ''', (
                session_id,
                json.dumps({'source': 'chatbot_only'}),
                json.dumps({
                    'chatbot_analysis': chatbot_analysis,
                    'conversation_answers': chatbot_answers,
                    'source': 'chatbot_conversation'
                }),
                datetime.now().isoformat()
            ))
        
        conn.commit()
        return True
    except Exception as e:
        print(f"Erreur sauvegarde analyse chatbot: {e}")
        return False
    finally:
        conn.close()

# Initialiser la base de données au démarrage
init_database()
