import sqlite3
import json
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional
import logging

from config.settings import settings

logger = logging.getLogger(__name__)

class MemoryDatabase:
    """SQLite database for storing visual memories."""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or settings.DATABASE_PATH
        self.initialize_database()
    
    def initialize_database(self):
        """Initialize the database and create tables if they don't exist."""
        try:
            # Ensure database directory exists
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
            
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Create memories table
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS memories (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        image_path TEXT NOT NULL,
                        timestamp DATETIME NOT NULL,
                        scene_description TEXT,
                        objects_detected TEXT,  -- JSON array of objects
                        context_info TEXT,      -- JSON object with context
                        embedding_path TEXT,    -- Path to vector embedding
                        created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create queries table for search history
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS queries (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        query_text TEXT NOT NULL,
                        results_count INTEGER,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                
                # Create indexes for better performance
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_memories_timestamp 
                    ON memories(timestamp)
                ''')
                
                cursor.execute('''
                    CREATE INDEX IF NOT EXISTS idx_memories_objects 
                    ON memories(objects_detected)
                ''')
                
                conn.commit()
                logger.info(f"Database initialized: {self.db_path}")
                
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
            raise
    
    def add_memory(self, image_path: str, timestamp: datetime, 
                   scene_description: str, objects_detected: List[str],
                   context_info: Dict[str, Any], embedding_path: str = None) -> int:
        """Add a new memory to the database."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO memories 
                    (image_path, timestamp, scene_description, objects_detected, 
                     context_info, embedding_path)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    image_path,
                    timestamp.isoformat(),
                    scene_description,
                    json.dumps(objects_detected),
                    json.dumps(context_info),
                    embedding_path
                ))
                
                memory_id = cursor.lastrowid
                conn.commit()
                logger.info(f"Memory added with ID: {memory_id}")
                return memory_id
                
        except Exception as e:
            logger.error(f"Error adding memory: {e}")
            raise
    
    def get_memory(self, memory_id: int) -> Optional[Dict[str, Any]]:
        """Retrieve a specific memory by ID."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM memories WHERE id = ?
                ''', (memory_id,))
                
                row = cursor.fetchone()
                if row:
                    return self._row_to_dict(row)
                return None
                
        except Exception as e:
            logger.error(f"Error retrieving memory {memory_id}: {e}")
            return None
    
    def search_memories(self, query: str = None, start_date: datetime = None, 
                       end_date: datetime = None, objects: List[str] = None,
                       limit: int = 50) -> List[Dict[str, Any]]:
        """Search memories based on various criteria."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Build query conditions
                conditions = []
                params = []
                
                if query:
                    conditions.append("""
                        (scene_description LIKE ? OR objects_detected LIKE ?)
                    """)
                    params.extend([f"%{query}%", f"%{query}%"])
                
                if start_date:
                    conditions.append("timestamp >= ?")
                    params.append(start_date.isoformat())
                
                if end_date:
                    conditions.append("timestamp <= ?")
                    params.append(end_date.isoformat())
                
                if objects:
                    # Search for any of the specified objects
                    object_conditions = []
                    for obj in objects:
                        object_conditions.append("objects_detected LIKE ?")
                        params.append(f"%{obj}%")
                    conditions.append(f"({' OR '.join(object_conditions)})")
                
                # Build final query
                where_clause = " AND ".join(conditions) if conditions else "1=1"
                sql = f'''
                    SELECT * FROM memories 
                    WHERE {where_clause}
                    ORDER BY timestamp DESC
                    LIMIT ?
                '''
                params.append(limit)
                
                cursor.execute(sql, params)
                rows = cursor.fetchall()
                
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error searching memories: {e}")
            return []
    
    def get_recent_memories(self, limit: int = 10) -> List[Dict[str, Any]]:
        """Get the most recent memories."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM memories 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (limit,))
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row) for row in rows]
                
        except Exception as e:
            logger.error(f"Error getting recent memories: {e}")
            return []
    
    def get_memories_by_date_range(self, start_date: datetime, 
                                  end_date: datetime) -> List[Dict[str, Any]]:
        """Get memories within a specific date range."""
        return self.search_memories(
            start_date=start_date,
            end_date=end_date
        )
    
    def get_memories_by_objects(self, objects: List[str]) -> List[Dict[str, Any]]:
        """Get memories that contain specific objects."""
        return self.search_memories(objects=objects)
    
    def add_query_log(self, query_text: str, results_count: int):
        """Log a search query for analytics."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO queries (query_text, results_count)
                    VALUES (?, ?)
                ''', (query_text, results_count))
                
                conn.commit()
                
        except Exception as e:
            logger.error(f"Error logging query: {e}")
    
    def get_query_history(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent query history."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM queries 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (limit,))
                
                rows = cursor.fetchall()
                return [self._row_to_dict(row, table='queries') for row in rows]
                
        except Exception as e:
            logger.error(f"Error getting query history: {e}")
            return []
    
    def _row_to_dict(self, row: tuple, table: str = 'memories') -> Dict[str, Any]:
        """Convert database row to dictionary."""
        if table == 'memories':
            return {
                'id': row[0],
                'image_path': row[1],
                'timestamp': datetime.fromisoformat(row[2]),
                'scene_description': row[3],
                'objects_detected': json.loads(row[4]) if row[4] else [],
                'context_info': json.loads(row[5]) if row[5] else {},
                'embedding_path': row[6],
                'created_at': datetime.fromisoformat(row[7])
            }
        elif table == 'queries':
            return {
                'id': row[0],
                'query_text': row[1],
                'results_count': row[2],
                'timestamp': datetime.fromisoformat(row[3])
            }
        return {}
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics."""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                
                # Total memories
                cursor.execute('SELECT COUNT(*) FROM memories')
                total_memories = cursor.fetchone()[0]
                
                # Memories today
                today = datetime.now().date().isoformat()
                cursor.execute('''
                    SELECT COUNT(*) FROM memories 
                    WHERE DATE(timestamp) = ?
                ''', (today,))
                memories_today = cursor.fetchone()[0]
                
                # Most common objects
                cursor.execute('''
                    SELECT objects_detected FROM memories 
                    WHERE objects_detected IS NOT NULL
                ''')
                all_objects = []
                for row in cursor.fetchall():
                    objects = json.loads(row[0])
                    all_objects.extend(objects)
                
                from collections import Counter
                object_counts = Counter(all_objects)
                most_common_objects = object_counts.most_common(10)
                
                return {
                    'total_memories': total_memories,
                    'memories_today': memories_today,
                    'most_common_objects': most_common_objects
                }
                
        except Exception as e:
            logger.error(f"Error getting statistics: {e}")
            return {} 