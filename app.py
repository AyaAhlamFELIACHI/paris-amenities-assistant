import sys
import asyncio

# Windows : nécessaire pour lancer le serveur MCP comme sous-processus
if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import os
import uuid
import streamlit as st
import streamlit.components.v1 as components
from agent import run_agent

st.title("Assistant des lieux de Paris")
st.caption("Restaurants, cafés, bars, fast-foods et pharmacies (© contributeurs OpenStreetMap)")

if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())
    st.session_state.history = []

for role, content in st.session_state.history:
    with st.chat_message(role):
        st.markdown(content)

question = st.chat_input("Posez votre question")
if question:
    st.session_state.history.append(("user", question))
    with st.chat_message("user"):
        st.markdown(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Je réfléchis..."):
                reponse, etapes = asyncio.run(
                    run_agent(question, st.session_state.thread_id))
            st.markdown(reponse)
            if etapes:
                with st.expander("Outils appelés"):
                    st.write(etapes)
            if any(nom == "make_dashboard" for nom, _ in etapes):
                path = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                                    "assets", "dashboard.html")
                with open(path, encoding="utf-8") as f:
                    components.html(f.read(), height=500)
            st.session_state.history.append(("assistant", reponse))
        except Exception as e:
            st.error(f"Impossible de joindre Ollama ou le serveur MCP : {e}. "
                     "Vérifie qu'Ollama est lancé (icône dans la barre des tâches).")
