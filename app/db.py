from .config import Config
import mysql.connector
import bcrypt
from mysql.connector import Error
from mysql.connector.pooling import PooledMySQLConnection
from mysql.connector.abstracts import MySQLConnectionAbstract

type Base = PooledMySQLConnection | MySQLConnectionAbstract

class DB:
    @staticmethod
    def get_db()->Base:
        config = Config("config.json")
        host = config.get("DB_HOST")
        user = config.get("DB_USER")
        password = config.get("DB_PASSWORD")
        database = config.get("DB_NAME")

        return mysql.connector.connect(
            host=host,
            user=user,
            password=password,
            database=database
        )

    @staticmethod
    def check_email_used(email: str) -> bool:
        connection : Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        checkEmail = "SELECT id FROM utilisateur WHERE mail = %s"
        cursor.execute(checkEmail, (email,))
        res = cursor.fetchone()

        cursor.close()
        connection.close()
        return res

    @staticmethod
    def password_hash(mdpClair: str)-> str:
        return bcrypt.hashpw(mdpClair.encode(), bcrypt.gensalt())

    @staticmethod
    def password_verify(mdpClair:str, mdpHash:str)->bool:
        return bcrypt.checkpw(mdpClair.encode(), mdpHash.encode())

    @staticmethod
    def inscription(nom: str, prenom: str, mail:str, password: str, ville: str, rue: str, code_postal: str, tel: str) -> dict[str, str]:
        if(DB.check_email_used(mail)):
            return {
                "message": "L'email renseigné est déja utilisé.",
                "type": "danger"
            }

        connection : Base = DB.get_db()
        cursor = connection.cursor()

        passwordHash= DB.password_hash(password)
        inser = "INSERT INTO utilisateur (nom, prenom, mail, motDePasse, ville, rue, codePostal, telephone) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)"
        try:
            params=(nom, prenom, mail, passwordHash, ville, rue, code_postal, tel)
            cursor.execute(inser, params)
            connection.commit()
            message = {
                "message": "Votre compte a été crée, veuillez vous y connecter",
                "type": "success"
            }
        except Error as e:
            connection.rollback()
            message = {
                "message": f"Erreur lors de la création de l'utilisateur : {e}",
                "type": "danger"
            }
        finally:
            cursor.close()
            connection.close()
        
        return message

    @staticmethod
    def connexion(email:str, mdpClair:str) -> tuple[str, str] | dict[str, str | int]:
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        recupHash = "SELECT motDePasse FROM utilisateur WHERE mail=%s"
        cursor.execute(recupHash, (email,))
        mdpHash=cursor.fetchone()
        if mdpHash is None or (not DB.password_verify(mdpClair, mdpHash["motDePasse"])):
            return ("Identifiants incorrects.", "danger")
        
        recupInfos = "SELECT * FROM utilisateur WHERE mail=%s"
        cursor.execute(recupInfos, (email,))
        infos=cursor.fetchone()
        return infos

    @staticmethod
    def updateProfil(id:int, nom:str, prenom:str, ville:str, rue:str, codePostal:str, tel:str):
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        update="UPDATE utilisateur SET nom=%s, prenom=%s, ville=%s, rue=%s, codePostal=%s, telephone=%s WHERE id=%s"
        cursor.execute(update, (nom, prenom, ville, rue, codePostal, tel, id,))
        connection.commit()

    @staticmethod
    def lister_animations():
        connection: Base = DB.get_db()
        cursor = connection.cursor(dictionary=True)
        query = "SELECT * FROM animation"
        try:
            cursor.execute(query)
            animations = cursor.fetchall()
            return animations
        except Error as e:
            connection.rollback()
            print("exception", e)
        finally:
            cursor.close()