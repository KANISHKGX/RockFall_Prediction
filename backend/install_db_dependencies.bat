@echo off
echo Installing PostgreSQL dependencies...
pip install sqlalchemy==2.0.23
pip install psycopg2-binary==2.9.9
pip install python-dotenv==1.0.0
pip install alembic==1.13.0
echo.
echo ✅ Dependencies installed successfully!
echo.
echo You can now start the backend server with: uvicorn app.main:app --reload --port 8002
pause
