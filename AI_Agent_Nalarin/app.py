from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from engine import analyze
from coach import coach
import os

st.set_page_config(page_title="Nalarin", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
[data-testid="stHeader"],[data-testid="stToolbar"]{display:none}
[data-testid="stMainBlockContainer"]{max-width:none;padding:0}
[data-testid="stMainBlockContainer"] [data-testid="stVerticalBlock"]{gap:0}
iframe[title*="nalarin"]{width:100%;height:100vh;height:100dvh;display:block;border:0}
</style>""", unsafe_allow_html=True)

ui=components.declare_component("nalarin",path=str(Path(__file__).with_name("frontend")))
key=os.getenv('GROQ_API_KEY')
if not key:
    try:key=st.secrets.get('GROQ_API_KEY')
    except FileNotFoundError:key=None
response=st.session_state.get("response",{})
request=ui(**response,hasCoach=bool(key),key="nalarin_ui",default=None)
if request and request.get("id")!=response.get("id"):
    reply={"id":request["id"]}
    try:
        reply["result"]=analyze(request["q"],request["topic"][:100],request.get("previous","")[:100])
        reply["result"]["coach"]=coach(reply["result"],key,request.get("online") is True)
    except ValueError as exc:
        reply["error"]=str(exc)
    st.session_state.response=reply
    st.rerun()
