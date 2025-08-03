from app import create_app
from app.models import init_db
from flask_jwt_extended import JWTManager
import os
from dotenv import load_dotenv

load_dotenv()

init_db()
app = create_app()
app.config['JWT_SECRET_KEY'] = os.getenv('SECRET_KEY')
jwt = JWTManager(app)

if __name__ == "__main__":
    app.run(debug=os.getenv('DEBUG'), port=5000)
