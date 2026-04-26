import streamlit as st
import requests
import base64
from PIL import Image
import io
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

API_BASE = "http://localhost:8000"

st.set_page_config(
    page_title="ArogyaAI",
    page_icon=None,
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    .main { background: #f0f4f8; }
    .card {
        background: white;
        border-radius: 16px;
        padding: 2rem;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08);
        margin-bottom: 1.5rem;
        cursor: pointer;
        transition: transform 0.2s, box-shadow 0.2s;
    }
    .card:hover { transform: translateY(-4px); box-shadow: 0 8px 30px rgba(0,0,0,0.12); }
    .card-title { font-size: 1.4rem; font-weight: 700; color: #1a202c; }
    .card-desc { color: #718096; margin-top: 0.3rem; }
    .chat-bubble-user {
        background: #4299e1; color: white;
        border-radius: 18px 18px 4px 18px;
        padding: 0.7rem 1rem; margin: 0.4rem 0;
        max-width: 75%; margin-left: auto; text-align: right;
    }
    .chat-bubble-ai {
        background: #edf2f7; color: #2d3748;
        border-radius: 18px 18px 18px 4px;
        padding: 0.7rem 1rem; margin: 0.4rem 0;
        max-width: 75%;
    }
    .header-title {
        font-size: 2.5rem; font-weight: 800;
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .section-header {
        font-size: 1.8rem; font-weight: 700; color: #2d3748; margin-bottom: 1rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

if "page" not in st.session_state:
    st.session_state.page = "home"
if "symptoms_history" not in st.session_state:
    st.session_state.symptoms_history = []
if "reports_history" not in st.session_state:
    st.session_state.reports_history = []
if "medicines_history" not in st.session_state:
    st.session_state.medicines_history = []

def call_api(endpoint: str, payload: dict) -> str:
    try:
        resp = requests.post(f"{API_BASE}{endpoint}", json=payload, timeout=60)
        if resp.status_code == 429:
            return "Gemini API quota exceeded. Please wait a minute and try again."
        resp.raise_for_status()
        return resp.json().get("answer") or str(resp.json())
    except requests.exceptions.ConnectionError:
        return "Cannot connect to backend. Make sure the FastAPI server is running on port 8000."
    except Exception as e:
        return f"Error: {str(e)}"


def render_chat(history: list):
    for msg in history:
        if msg["role"] == "user":
            st.markdown(f'<div class="chat-bubble-user">You: {msg["content"]}</div>', unsafe_allow_html=True)
        else:
            st.markdown(f'<div class="chat-bubble-ai">ArogyaAI: {msg["content"]}</div>', unsafe_allow_html=True)


def home_page():
    st.markdown('<div class="header-title">ArogyaAI</div>', unsafe_allow_html=True)
    st.markdown("**Your AI-powered health companion** — ask about symptoms, understand reports, or find medicines.")
    st.markdown("---")
    st.markdown("### Choose a service")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """<div class="card">
                <div class="card-title">Symptom Checker</div>
                <div class="card-desc">Describe your symptoms and get AI-powered insights based on medical knowledge.</div>
            </div>""",
            unsafe_allow_html=True,
        )
        if st.button("Open Symptom Checker", key="btn_symptoms", use_container_width=True):
            st.session_state.page = "symptoms"
            st.rerun()

    with col2:
        st.markdown(
            """<div class="card">
                <div class="card-title">Report and Prescription</div>
                <div class="card-desc">Upload or describe your medical report or prescription and get it explained in plain language.</div>
            </div>""",
            unsafe_allow_html=True,
        )
        if st.button("Open Report Analyzer", key="btn_reports", use_container_width=True):
            st.session_state.page = "reports"
            st.rerun()

    with col3:
        st.markdown(
            """<div class="card">
                <div class="card-title">Medicine Advisor</div>
                <div class="card-desc">Describe your condition and get a 2-3 day OTC medicine course with FDA-verified information.</div>
            </div>""",
            unsafe_allow_html=True,
        )
        if st.button("Open Medicine Advisor", key="btn_medicines", use_container_width=True):
            st.session_state.page = "medicines"
            st.rerun()


# ── SYMPTOMS PAGE 
def symptoms_page():
    if st.button("Back to Home"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown('<div class="section-header">Symptom Checker</div>', unsafe_allow_html=True)
    st.caption("Describe your symptoms and get AI-powered insights from our medical knowledge base.")

    render_chat(st.session_state.symptoms_history)

    with st.form("symptoms_form", clear_on_submit=True):
        user_input = st.text_area("Describe your symptoms...", placeholder="e.g. I have a headache, fever and sore throat since 2 days", height=80)
        submitted = st.form_submit_button("Send", use_container_width=True)

    if submitted and user_input.strip():
        st.session_state.symptoms_history.append({"role": "user", "content": user_input})
        with st.spinner("Analyzing symptoms..."):
            answer = call_api("/symptoms/chat", {"query": user_input})
        st.session_state.symptoms_history.append({"role": "ai", "content": answer})
        st.rerun()

    if st.button("Clear Chat", key="clear_sym"):
        st.session_state.symptoms_history = []
        st.rerun()


# ── REPORTS PAGE 
def reports_page():
    if st.button("Back to Home"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown('<div class="section-header">Report and Prescription Analyzer</div>', unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["Text Query", "Image Analysis"])

    with tab1:
        st.caption("Ask about your report or describe what you see in your prescription.")
        render_chat(st.session_state.reports_history)

        with st.form("reports_form", clear_on_submit=True):
            user_input = st.text_area(
                "Ask about your report...",
                placeholder="e.g. My report shows HbA1c 7.2%, what does this mean?",
                height=80,
            )
            submitted = st.form_submit_button("Send", use_container_width=True)

        if submitted and user_input.strip():
            st.session_state.reports_history.append({"role": "user", "content": user_input})
            with st.spinner("Analyzing report..."):
                answer = call_api("/reports/chat", {"query": user_input})
            st.session_state.reports_history.append({"role": "ai", "content": answer})
            st.rerun()

        if st.button("Clear Chat", key="clear_rep"):
            st.session_state.reports_history = []
            st.rerun()

    with tab2:
        st.caption("Upload a photo of your prescription or report and ask a question about it.")
        uploaded_img = st.file_uploader("Upload prescription or report image", type=["jpg", "jpeg", "png"])
        img_query = st.text_input("What would you like to know?", placeholder="What medicines are prescribed and what are they for?")

        if uploaded_img:
            img = Image.open(uploaded_img)
            st.image(img, caption="Uploaded image", use_container_width=True)

        if st.button("Analyze Image") and uploaded_img and img_query:
            with st.spinner("Analyzing image with AI vision..."):
                img_bytes = uploaded_img.getvalue()
                b64 = base64.b64encode(img_bytes).decode("utf-8")
                try:
                    resp = requests.post(
                        f"{API_BASE}/reports/analyze-image",
                        json={"query": img_query, "image_base64": b64},
                        timeout=60,
                    )
                    resp.raise_for_status()
                    answer = resp.json().get("answer", "No response")
                except Exception as e:
                    answer = f"Error: {str(e)}"
            st.markdown("**AI Analysis:**")
            st.markdown(answer)


# ── MEDICINES PAGE 
def medicines_page():
    if st.button("Back to Home"):
        st.session_state.page = "home"
        st.rerun()

    st.markdown('<div class="section-header">Medicine Advisor</div>', unsafe_allow_html=True)
    st.caption("Describe your condition and get a short OTC medicine course with FDA-verified details.")
    st.warning("For informational purposes only. Always consult a licensed doctor before taking any medicine.")

    render_chat(st.session_state.medicines_history)

    with st.form("medicines_form", clear_on_submit=True):
        user_input = st.text_area(
            "Describe your condition...",
            placeholder="e.g. I have mild cold, runny nose and slight fever since yesterday",
            height=80,
        )
        submitted = st.form_submit_button("Get Recommendations", use_container_width=True)

    if submitted and user_input.strip():
        st.session_state.medicines_history.append({"role": "user", "content": user_input})
        with st.spinner("Finding medicine recommendations..."):
            try:
                resp = requests.post(f"{API_BASE}/medicines/suggest", json={"symptoms": user_input}, timeout=60)
                resp.raise_for_status()
                data = resp.json()
                recs = data.get("recommendations", [])
                answer_parts = []
                for med in recs:
                    answer_parts.append(
                        f"**{med.get('name', 'Unknown')}**\n"
                        f"- Dosage: {med.get('dosage', 'N/A')}\n"
                        f"- Duration: {med.get('duration', '2-3 days')}\n"
                        f"- Note: {med.get('note', '')}\n"
                        f"- FDA Purpose: {med.get('fda_info', {}).get('purpose', 'N/A')}"
                    )
                answer = "\n\n".join(answer_parts) + f"\n\n_{data.get('disclaimer', '')}_"
            except requests.exceptions.ConnectionError:
                answer = "Cannot connect to backend. Make sure the FastAPI server is running."
            except Exception as e:
                answer = f"Error: {str(e)}"
        st.session_state.medicines_history.append({"role": "ai", "content": answer})
        st.rerun()

    if st.button("Clear Chat", key="clear_med"):
        st.session_state.medicines_history = []
        st.rerun()

    with st.expander("Search a specific drug in FDA database"):
        drug_name = st.text_input("Drug name", placeholder="e.g. Ibuprofen")
        if st.button("Search FDA") and drug_name:
            with st.spinner("Searching..."):
                try:
                    r = requests.get(f"{API_BASE}/medicines/search", params={"drug_name": drug_name}, timeout=15)
                    r.raise_for_status()
                    st.json(r.json())
                except Exception as e:
                    st.error(str(e))


# ── Router 
page = st.session_state.page
if page == "home":
    home_page()
elif page == "symptoms":
    symptoms_page()
elif page == "reports":
    reports_page()
elif page == "medicines":
    medicines_page()
