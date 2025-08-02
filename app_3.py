import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import os
import sqlite3

def conecta_db():
    conn = sqlite3.connect(os.path.join('Geai.db'))
    return conn

def create_table():
    conn = conecta_db()
    cursor = conn.cursor()
    cursor.execute(
        """
            CREATE TABLE IF NOT EXISTS Usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            username UNIQUE,
            password TEXT NOT NULL,
            perfil TEXT NOT NULL DEFAULT 'viewer'
            )  
        """
    )
    conn.close()

def inserir_user(nome, username, password, perfil):
    conn = conecta_db()
    cursor = conn.cursor()
    try:
        cursor.execute(
            """
                INSERT INTO Usuarios 
                (nome,
                username,
                password,
                perfil)
                VALUES (?, ?, ?, ?)
            """, (nome, username, password, perfil)
        )
        conn.commit()
        conn.close()
        st.success('Usuário gravado com Sucesso!')
    except sqlite3.IntegrityError:
        st.error(f'Usuario {username} já cadastrado')
    except Exception as e:
        st.error(f'Não foi possícel cadastrar usuario {e}')
    finally:
        conn.close()

def consulta_user():
    conn =conecta_db()
    cursor = conn.cursor()
    cursor.execute(
        """
            SELECT * FROM Usuarios
        """
    )
    dados = cursor.fetchall()
    return dados
create_table()

users_db = consulta_user()
if len(users_db) == 0:
    inserir_user(nome='Admin', username='admin', password=stauth.Hasher.hash('1012ar1987'), perfil='admin')
    users_db =consulta_user()
credenciais = {
    "usernames": {
        usuario[2]: {
            "name": usuario[1],
            "password": usuario[3],
            "perfil": usuario[4]
        } for usuario in users_db
    }
}


pages = {
    'Usuários': [
        os.path.join('paginas','home.py'),
        os.path.join('paginas','add.py'),
        os.path.join('paginas','edit.py'),
        os.path.join('paginas','delete.py')
    ]
}

autenticator = stauth.Authenticate(credentials=credenciais,cookie_name='meu App', cookie_key='alguma key',cookie_expiry_days=1)

try:
    autenticator.login(captcha=False, max_login_attempts=2)
except stauth.exceptions.LoginError as e:
    if "Captcha entered incorrectly" in str(e):
        st.toast("❌ Captcha incorreto. Tente novamente.")
    else:
        st.toast(f"⚠️ {str(e)}")

if st.session_state.get('authentication_status'):
    perfil_usuario = credenciais['usernames'][st.session_state['username']]['perfil']
    if perfil_usuario == 'admin':
        pg = st.navigation(pages, position='top', expanded=True)
        pg.run()
    else:
        pages = {
            'Usuários': [
                os.path.join('paginas','home.py'),
                os.path.join('paginas','edit.py'),
                os.path.join('paginas','delete.py')
            ]
        }
        pg = st.navigation(pages, position='top', expanded=True)
        pg.run()
    st.header(f'Bem vindo *{st.session_state["name"]}*')
    autenticator.logout('Sair',location='sidebar', use_container_width=True)
    # Dentro do bloco do registro
    

elif st.session_state.get('authentication_status') is False:
    st.toast("🚫 Login inválido. Verifique suas credenciais.")
    
elif st.session_state.get('authentication_status') is None:
    st.toast("📝 Os campos devem ser preenchidos antes de continuar.")