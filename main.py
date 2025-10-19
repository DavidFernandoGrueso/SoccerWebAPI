from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import List
from database import get_db_connection
from fastapi.middleware.cors import CORSMiddleware
from routers import equipos, ligas



app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # o ["http://localhost:4200"] si quieres restringirlo
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(equipos.router)
app.include_router(ligas.router)

# -------------------
# Modelos
# -------------------
class Usuario(BaseModel):
    nombre: str
    email: str
    
class LoginRequest(BaseModel):   
    email: str
    nombre: str

class Producto(BaseModel):
    nombre: str
    precio: float
    equipo_id: int
    descripcion: str
    imagenes: List[str] = []  # por defecto lista vacía

class Equipo(BaseModel):
    nombre: str
    ciudad: str
    fundacion: int
    estadio: str

# -------------------
# Rutas Usuarios
# -------------------
@app.post("/usuarios")
def crear_usuario(usuario: Usuario):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        sql = "INSERT INTO usuarios (nombre, email) VALUES (%s, %s)"
        val = (usuario.nombre, usuario.email)
        cursor.execute(sql, val)
        db.commit()
        return {"id": cursor.lastrowid, **usuario.dict()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        db.close()

@app.get("/usuarios")
def listar_usuarios():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM usuarios")
        return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        db.close()

# -------------------
# Rutas Productos
# -------------------
@app.get("/productos")
def listar_productos():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT p.id, p.nombre, p.precio, p.descripcion, i.url
            FROM productos p
            LEFT JOIN imagenes i ON p.id = i.producto_id
        """)
        rows = cursor.fetchall()

        # Agrupar imágenes por producto
        productos = {}
        for row in rows:
            if row["id"] not in productos:
                productos[row["id"]] = {
                    "id": row["id"],
                    "nombre": row["nombre"],
                    "precio": row["precio"],
                    "descripcion": row["descripcion"],
                    "imagenes": []
                }
            if row["url"]:
                productos[row["id"]]["imagenes"].append(row["url"])

        return list(productos.values())
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        db.close()

@app.post("/productos")
def crear_producto(producto: Producto):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        sql = "INSERT INTO productos (nombre, precio, equipo_id, descripcion) VALUES (%s, %s, %s, %s)"
        val = (producto.nombre, producto.precio, producto.equipo_id, producto.descripcion)
        cursor.execute(sql, val)
        producto_id = cursor.lastrowid

        # Insertar imágenes
        if producto.imagenes:
            for url in producto.imagenes:
                cursor.execute("INSERT INTO imagenes (producto_id, url) VALUES (%s, %s)", (producto_id, url))

        db.commit()
        return {"id": producto_id, **producto.dict()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        db.close()

# -------------------
# Rutas Equipos
# -------------------
@app.post("/equipos")
def crear_equipo(equipo: Equipo):
    db = get_db_connection()
    cursor = db.cursor()
    try:
        sql = "INSERT INTO equipos (nombre, ciudad, fundacion, estadio) VALUES (%s, %s, %s, %s)"
        val = (equipo.nombre, equipo.ciudad, equipo.fundacion, equipo.estadio)
        cursor.execute(sql, val)
        db.commit()
        return {"id": cursor.lastrowid, **equipo.dict()}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        db.close()

@app.get("/equipos")
def listar_equipos():
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    try:
        cursor.execute("SELECT * FROM equipos")
        return cursor.fetchall()
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        cursor.close()
        db.close()


# -------------------
# Rutas Login
# -------------------

@app.post("/login")
def login(request: LoginRequest):
    db = get_db_connection()
    cursor = db.cursor(dictionary=True)
    try:
        sql = "SELECT * FROM usuarios WHERE email = %s AND nombre = %s"
        cursor.execute(sql, (request.email, request.nombre))
        user = cursor.fetchone()

        if user:
            # aquí luego puedes devolver un JWT real
            return {"message": "Login exitoso", "user": user, "token": "fake-jwt-token"}
        else:
            raise HTTPException(status_code=401, detail="Credenciales inválidas")
    finally:
        cursor.close()
        db.close()