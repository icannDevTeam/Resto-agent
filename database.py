import psycopg2
from psycopg2.extras import RealDictCursor
import os
from dotenv import load_dotenv

load_dotenv()

class Database:
    def __init__(self):
        self.connection = None
        self.host = os.getenv('DB_HOST', 'localhost')
        self.port = os.getenv('DB_PORT', '5432')
        self.user = os.getenv('DB_USER', 'culinary_user')
        self.password = os.getenv('DB_PASSWORD', 'culinary_pass')
        self.database = os.getenv('DB_NAME', 'culinary_db')
    
    def connect(self):
        """Establish database connection"""
        try:
            self.connection = psycopg2.connect(
                host=self.host,
                port=self.port,
                user=self.user,
                password=self.password,
                database=self.database,
                cursor_factory=RealDictCursor  # This returns dict-like rows
            )
            print(f"✅ Connected to database: {self.database}")
        except psycopg2.Error as e:
            print(f"❌ Database connection error: {e}")
            raise e
    
    def close(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            print("Database connection closed")
    
    def get_cursor(self):
        """Get a database cursor"""
        if not self.connection:
            self.connect()
        return self.connection.cursor()
    
    def commit(self):
        """Commit current transaction"""
        if self.connection:
            self.connection.commit()
    
    def rollback(self):
        """Rollback current transaction"""
        if self.connection:
            self.connection.rollback()

# Global database instance
db = Database()