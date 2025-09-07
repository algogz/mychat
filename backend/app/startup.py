from app.database import create_tables

def init_app():
    """Initialize the application"""
    print("Creating database tables...")
    create_tables()
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_app()
