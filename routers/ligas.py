from fastapi import APIRouter
from database import get_db_connection

router = APIRouter(prefix="/ligas", tags=["Ligas"])

@router.get("/")
def listar_ligas():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT l.id, l.nombre AS liga, p.nombre AS pais, c.nombre AS continente, l.bandera
        FROM ligas l
        JOIN paises p ON l.pais_id = p.id
        JOIN continentes c ON p.continente_id = c.id
    """)
    ligas = cursor.fetchall()
    cursor.close()
    conn.close()
    return ligas
