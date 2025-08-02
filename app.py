import streamlit as st
import streamlit_authenticator as stauth
import yaml
from yaml.loader import SafeLoader
import os
import sqlite3

def create_table():
    conn = sqlite3.connect(os.path.join('Geai.db'))
    cursor = conn.cursor()
    cursor.execute(
        """
            CREATE TABLE IF NOT EXISTS Usuarios (
            id INTEGER,
            nome TEXT NOT NULL,
            username PRIMARY KEY,
            password TEXT NOT NULL
            )  
        """
    )



pages = {
    'Admin': [
        os.path.join('paginas','home.py'),
        os.path.join('paginas','add.py'),
        os.path.join('paginas','edit.py'),
        os.path.join('paginas','delete.py')
    ]
}

with open('config.yaml') as file:
    config = yaml.load(file, Loader=SafeLoader)

autenticator = stauth.Authenticate(
    config['credentials'],
    config['cookie']['name'],
    config['cookie']['key'],
    config['cookie']['expiry_days']
)

try:
    autenticator.login(captcha=True)
except stauth.exceptions.LoginError as e:
    if "Captcha entered incorrectly" in str(e):
        st.toast("❌ Captcha incorreto. Tente novamente.")
    else:
        st.toast(f"⚠️ {str(e)}")

if st.session_state.get('authentication_status'):
    pg = st.navigation(pages, position='top', expanded=True)
    pg.run()
    autenticator.logout(location='sidebar')
    # st.header(f'Bem vindo *{st.session_state["name"]}*')
    # Dentro do bloco do registro
    try:
        email, name, username, = autenticator.register_user(password_hint=False, captcha=False)

        if email:
            st.success('Usuário registrado com sucesso!')
            senha_registrada = st.session_state.get("Password")
            print(email)
            # Atualiza o dicionário com os dados do novo usuário
            hashed_password = stauth.Hasher([senha_registrada]).generate()[0]
            senha_hash = stauth.Hasher().generate([senha_registrada])[0]
            print(senha_hash)

            config["credentials"]["usernames"][username] = {
                "email": email,
                "first_name": name.split()[0],
                "last_name": " ",
                "password": 'senha_hash',  # Será hash automático
                "logged_in": False,
                "failed_login_attempts": 0,
                "roles": ["viewer"]  # ou outro papel padrão
            }

            # Salva no arquivo
            with open('config.yaml', 'w') as file:  # ou ../config.yaml se necessário
                yaml.dump(config, file, default_flow_style=False, allow_unicode=True)
    except Exception as e:
        st.error(e)

elif st.session_state.get('authentication_status') is False:
    st.toast("🚫 Login inválido. Verifique suas credenciais.")
    
elif st.session_state.get('authentication_status') is None:
    st.toast("📝 Os campos devem ser preenchidos antes de continuar.")