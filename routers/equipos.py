from fastapi import APIRouter
from database import get_db_connection

router = APIRouter(prefix="/equipos", tags=["Equipos"])

@router.get("/")
def listar_equipos():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM equipos")
    resultados = cursor.fetchall()
    db.close()
    return resultados
