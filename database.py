
import sqlite3
import json
from datetime import datetime
import os

class DatabaseManager:
    def __init__(self, db_path='orientation_db.sqlite'):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialiser la base de données avec les tables nécessaires"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Table pour les utilisateurs et leurs réponses
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_responses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE,
                responses TEXT,  -- JSON des réponses
                chat_history TEXT,  -- JSON de l'historique du chat
                analysis_result TEXT,  -- JSON du résultat d'analyse
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                user_info TEXT  -- JSON des infos utilisateur (nom, email, etc.)
            )
        ''')
        
        # Table pour les statistiques et analytics
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS user_stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT,
                dominant_profile TEXT,
                recommended_domain TEXT,
                age_group TEXT,
                location TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_user_responses(self, session_id, responses, analysis_result=None, user_info=None):
        """Sauvegarder les réponses d'un utilisateur"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT OR REPLACE INTO user_responses 
            (session_id, responses, analysis_result, user_info, updated_at)
            VALUES (?, ?, ?, ?, ?)
        ''', (
            session_id,
            json.dumps(responses),
            json.dumps(analysis_result) if analysis_result else None,
            json.dumps(user_info) if user_info else None,
            datetime.now().isoformat()
        ))
        
        conn.commit()
        conn.close()
    
    def save_chat_history(self, session_id, chat_history):
        """Sauvegarder l'historique du chat"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE user_responses 
            SET chat_history = ?, updated_at = ?
            WHERE session_id = ?
        ''', (
            json.dumps(chat_history),
            datetime.now().isoformat(),
            session_id
        ))
        
        conn.commit()
        conn.close()
    
    def save_user_stats(self, session_id, dominant_profile, recommended_domain, age_group, location):
        """Sauvegarder les statistiques utilisateur"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO user_stats 
            (session_id, dominant_profile, recommended_domain, age_group, location)
            VALUES (?, ?, ?, ?, ?)
        ''', (session_id, dominant_profile, recommended_domain, age_group, location))
        
        conn.commit()
        conn.close()
    
    def get_user_data(self, session_id):
        """Récupérer les données d'un utilisateur"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT responses, chat_history, analysis_result, user_info
            FROM user_responses 
            WHERE session_id = ?
        ''', (session_id,))
        
        result = cursor.fetchone()
        conn.close()
        
        if result:
            return {
                'responses': json.loads(result[0]) if result[0] else None,
                'chat_history': json.loads(result[1]) if result[1] else None,
                'analysis_result': json.loads(result[2]) if result[2] else None,
                'user_info': json.loads(result[3]) if result[3] else None
            }
        return None
    
    def get_statistics(self):
        """Obtenir des statistiques globales"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Statistiques par profil dominant
        cursor.execute('''
            SELECT dominant_profile, COUNT(*) as count
            FROM user_stats 
            GROUP BY dominant_profile
            ORDER BY count DESC
        ''')
        profile_stats = cursor.fetchall()
        
        # Statistiques par domaine recommandé
        cursor.execute('''
            SELECT recommended_domain, COUNT(*) as count
            FROM user_stats 
            GROUP BY recommended_domain
            ORDER BY count DESC
        ''')
        domain_stats = cursor.fetchall()
        
        # Statistiques par tranche d'âge
        cursor.execute('''
            SELECT age_group, COUNT(*) as count
            FROM user_stats 
            GROUP BY age_group
            ORDER BY count DESC
        ''')
        age_stats = cursor.fetchall()
        
        conn.close()
        
        return {
            'profile_stats': profile_stats,
            'domain_stats': domain_stats,
            'age_stats': age_stats
        }
