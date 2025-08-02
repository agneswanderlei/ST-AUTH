import streamlit as st
import yaml
from yaml.loader import SafeLoader
import streamlit_authenticator as stauth
import os

CONFIG_PATH = 'config.yaml'

# 🔄 Função para carregar o arquivo
def load_config():
    with open(CONFIG_PATH) as file:
        return yaml.load(file, Loader=SafeLoader)

# 💾 Função para salvar o arquivo
def save_config(config):
    with open(CONFIG_PATH, 'w') as file:
        yaml.dump(config, file)

# 🔒 Função para hashear senha
def hash_password(password):
    hasher = stauth.Hasher([password])
    hashed_pw = hasher.generate()
    return hashed_pw[0]

config = load_config()
st.title("🧑‍💼 Gerenciador de Usuários")

menu = st.sidebar.radio("Menu", ["Adicionar", "Editar Senha", "Excluir", "Visualizar"])

# ➕ Adicionar usuário
if menu == "Adicionar":
    st.subheader("➕ Adicionar novo usuário")
    username = st.text_input("Nome de usuário")
    nome = st.text_input("Nome completo")
    email = st.text_input("Email")
    senha = st.text_input("Senha", type="password")

    if st.button("Salvar"):
        if username in config["credentials"]["usernames"]:
            st.toast("⚠️ Usuário já existe.")
        else:
            config["credentials"]["usernames"][username] = {
                "email": email,
                "name": nome,
                "password": hash_password(senha)
            }
            save_config(config)
            st.toast("✅ Usuário adicionado com sucesso.")

# 🔐 Editar senha
elif menu == "Editar Senha":
    st.subheader("🔐 Editar senha de usuário")
    usuario = st.selectbox("Selecionar usuário", list(config["credentials"]["usernames"].keys()))
    nova_senha = st.text_input("Nova senha", type="password")

    if st.button("Atualizar"):
        config["credentials"]["usernames"][usuario]["password"] = hash_password(nova_senha)
        save_config(config)
        st.toast("🔁 Senha atualizada com sucesso.")

# ❌ Excluir usuário
elif menu == "Excluir":
    st.subheader("❌ Remover usuário")
    usuario = st.selectbox("Selecionar usuário", list(config["credentials"]["usernames"].keys()))

    if st.button("Excluir"):
        del config["credentials"]["usernames"][usuario]
        save_config(config)
        st.toast(f"🗑️ Usuário '{usuario}' removido.")

# 👀 Visualizar usuários
elif menu == "Visualizar":
    st.subheader("👥 Usuários cadastrados")
    for user, data in config["credentials"]["usernames"].items():
        st.info(f"👤 **{user}** - {data['name']} | {data['email']}")