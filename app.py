# app.py
import streamlit as st
import os
import time
from datetime import datetime

# ── Page config (MUST be first Streamlit call) ────────────
st.set_page_config(
    page_title="Autoserve Bot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ── Custom CSS ────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

    /* Base */
    html, body, [class*="css"] {
        font-family: 'Space Grotesk', sans-serif;
    }

    /* Hide default Streamlit elements */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Main background */
    .stApp {
        background: linear-gradient(135deg, #0a0a0f 0%, #0d1117 50%, #0a0f1a 100%);
        min-height: 100vh;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1117 0%, #111827 100%);
        border-right: 1px solid rgba(99, 179, 237, 0.15);
    }

    /* Header banner */
    .header-banner {
        background: linear-gradient(135deg, #1a1f35 0%, #0f172a 100%);
        border: 1px solid rgba(99, 179, 237, 0.2);
        border-radius: 16px;
        padding: 24px 32px;
        margin-bottom: 24px;
        position: relative;
        overflow: hidden;
    }
    .header-banner::before {
        content: '';
        position: absolute;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle at 30% 50%, rgba(99,179,237,0.06) 0%, transparent 60%);
    }
    .header-title {
        font-size: 2rem;
        font-weight: 700;
        color: #e2e8f0;
        margin: 0;
        letter-spacing: -0.5px;
    }
    .header-subtitle {
        color: #63b3ed;
        font-size: 0.9rem;
        margin-top: 6px;
        font-weight: 400;
    }
    .status-badge {
        display: inline-block;
        background: rgba(72, 187, 120, 0.15);
        color: #68d391;
        border: 1px solid rgba(72, 187, 120, 0.3);
        border-radius: 20px;
        padding: 4px 14px;
        font-size: 0.78rem;
        font-weight: 500;
        margin-top: 10px;
    }

    /* Chat container */
    .chat-container {
        background: rgba(13, 17, 23, 0.8);
        border: 1px solid rgba(99, 179, 237, 0.12);
        border-radius: 16px;
        padding: 20px;
        min-height: 400px;
        max-height: 520px;
        overflow-y: auto;
        margin-bottom: 16px;
    }

    /* Chat bubbles */
    .msg-user {
        display: flex;
        justify-content: flex-end;
        margin: 10px 0;
    }
    .msg-user .bubble {
        background: linear-gradient(135deg, #2b4c7e, #1e3a5f);
        color: #e2e8f0;
        border-radius: 18px 18px 4px 18px;
        padding: 12px 18px;
        max-width: 70%;
        font-size: 0.92rem;
        line-height: 1.5;
        box-shadow: 0 2px 12px rgba(43,76,126,0.3);
    }
    .msg-bot {
        display: flex;
        justify-content: flex-start;
        margin: 10px 0;
        gap: 10px;
        align-items: flex-end;
    }
    .bot-avatar {
        width: 34px;
        height: 34px;
        background: linear-gradient(135deg, #63b3ed, #4299e1);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 16px;
        flex-shrink: 0;
    }
    .msg-bot .bubble {
        background: rgba(26, 31, 53, 0.9);
        color: #cbd5e0;
        border-radius: 18px 18px 18px 4px;
        padding: 12px 18px;
        max-width: 70%;
        font-size: 0.92rem;
        line-height: 1.5;
        border: 1px solid rgba(99, 179, 237, 0.12);
    }
    .msg-escalate .bubble {
        border-color: rgba(237, 137, 54, 0.4) !important;
        background: rgba(45, 25, 10, 0.9) !important;
    }
    .timestamp {
        font-size: 0.7rem;
        color: #4a5568;
        margin-top: 4px;
        text-align: right;
    }

    /* Metrics cards */
    .metric-card {
        background: rgba(13, 17, 23, 0.8);
        border: 1px solid rgba(99, 179, 237, 0.12);
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
    }
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        color: #63b3ed;
    }
    .metric-label {
        font-size: 0.78rem;
        color: #718096;
        margin-top: 4px;
    }

    /* Input area */
    .stTextInput input {
        background: rgba(26, 31, 53, 0.8) !important;
        border: 1px solid rgba(99, 179, 237, 0.2) !important;
        border-radius: 12px !important;
        color: #e2e8f0 !important;
        font-family: 'Space Grotesk', sans-serif !important;
        padding: 12px 16px !important;
    }
    .stTextInput input:focus {
        border-color: rgba(99, 179, 237, 0.5) !important;
        box-shadow: 0 0 0 2px rgba(99, 179, 237, 0.1) !important;
    }

    /* Buttons */
    .stButton button {
        background: linear-gradient(135deg, #2b4c7e, #1e3a5f) !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(99, 179, 237, 0.3) !important;
        border-radius: 10px !important;
        font-family: 'Space Grotesk', sans-serif !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
    }
    .stButton button:hover {
        background: linear-gradient(135deg, #3a5f9e, #2a4a7f) !important;
        border-color: rgba(99, 179, 237, 0.5) !important;
        transform: translateY(-1px) !important;
    }

    /* Section labels */
    .section-label {
        font-size: 0.75rem;
        font-weight: 600;
        color: #4a5568;
        text-transform: uppercase;
        letter-spacing: 1.2px;
        margin-bottom: 10px;
    }

    /* Escalation alert */
    .escalation-alert {
        background: rgba(45, 25, 10, 0.8);
        border: 1px solid rgba(237, 137, 54, 0.4);
        border-radius: 10px;
        padding: 12px 16px;
        color: #ed8936;
        font-size: 0.85rem;
        margin: 8px 0;
    }

    /* Scrollbar */
    ::-webkit-scrollbar { width: 4px; }
    ::-webkit-scrollbar-track { background: transparent; }
    ::-webkit-scrollbar-thumb { background: rgba(99,179,237,0.2); border-radius: 2px; }

    /* Sidebar items */
    .sidebar-stat {
        background: rgba(26, 31, 53, 0.6);
        border: 1px solid rgba(99,179,237,0.1);
        border-radius: 10px;
        padding: 12px 14px;
        margin-bottom: 8px;
    }
    .sidebar-stat-label { font-size: 0.72rem; color: #4a5568; }
    .sidebar-stat-value { font-size: 1.1rem; font-weight: 600; color: #a0aec0; margin-top: 2px; }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background: rgba(13, 17, 23, 0.5);
        border-radius: 10px;
        padding: 4px;
        gap: 4px;
    }
    .stTabs [data-baseweb="tab"] {
        color: #718096;
        border-radius: 8px;
        font-family: 'Space Grotesk', sans-serif;
    }
    .stTabs [aria-selected="true"] {
        background: rgba(43, 76, 126, 0.5) !important;
        color: #63b3ed !important;
    }
</style>
""", unsafe_allow_html=True)


# ── Session state init ────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []
if "vector_store_ready" not in st.session_state:
    st.session_state.vector_store_ready = False
if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0
if "escalations" not in st.session_state:
    st.session_state.escalations = 0
if "whatsapp_number" not in st.session_state:
    st.session_state.whatsapp_number = ""
if "processing" not in st.session_state:
    st.session_state.processing = False
if "last_input" not in st.session_state:
    st.session_state.last_input = ""


# ── Sidebar ───────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style='text-align:center; padding: 10px 0 20px;'>
        <div style='font-size:2.5rem;'>🤖</div>
        <div style='font-size:1.1rem; font-weight:700; color:#e2e8f0; margin-top:6px;'>Autoserve Bot</div>
        <div style='font-size:0.75rem; color:#4a5568;'>RAG-Powered Support</div>
    </div>
    """, unsafe_allow_html=True)

    # ── System Setup ──────────────────────────────────────
    st.markdown('<div class="section-label">⚙️ System Setup</div>', unsafe_allow_html=True)

    groq_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Get free key at: console.groq.com"
    )
    if groq_key:
        os.environ["GROQ_API_KEY"] = groq_key
        import config
        config.GROQ_API_KEY = groq_key

    st.markdown("---")

    # ── Build Knowledge Base ──────────────────────────────
    st.markdown('<div class="section-label">📦 Knowledge Base</div>', unsafe_allow_html=True)

    from rag_engine import vector_store_exists
    vs_exists = vector_store_exists()

    if vs_exists and not st.session_state.vector_store_ready:
        st.session_state.vector_store_ready = True

    if st.session_state.vector_store_ready:
        st.markdown('<span class="status-badge">✅ Vector Store Ready</span>', unsafe_allow_html=True)
    else:
        st.warning("⚠️ Vector store not built yet")

    if st.button("🔨 Build / Rebuild Knowledge Base", use_container_width=True):
        try:
            from data_loader import load_and_preprocess
            from rag_engine import build_vector_store, _index, _chunks
            import rag_engine

            with st.spinner("Loading dataset..."):
                docs = load_and_preprocess()

            with st.spinner(f"Embedding {len(docs)} products..."):
                rag_engine._index, rag_engine._chunks = build_vector_store(docs)
                st.session_state.vector_store_ready = True

            st.success(f"✅ Done! {len(docs)} products indexed.")
            st.rerun()

        except FileNotFoundError as e:
            st.error(str(e))
        except Exception as e:
            st.error(f"Error: {str(e)}")

    st.markdown("---")

    # ── Stats ─────────────────────────────────────────────
    st.markdown('<div class="section-label">📊 Session Stats</div>', unsafe_allow_html=True)

    st.markdown(f"""
    <div class="sidebar-stat">
        <div class="sidebar-stat-label">Total Queries</div>
        <div class="sidebar-stat-value">{st.session_state.total_queries}</div>
    </div>
    <div class="sidebar-stat">
        <div class="sidebar-stat-label">Escalations</div>
        <div class="sidebar-stat-value">{st.session_state.escalations}</div>
    </div>
    <div class="sidebar-stat">
        <div class="sidebar-stat-label">AI Model</div>
        <div class="sidebar-stat-value" style="font-size:0.82rem;">llama3-8b (Groq)</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # ── WhatsApp ──────────────────────────────────────────
    st.markdown('<div class="section-label">📱 WhatsApp Test</div>', unsafe_allow_html=True)
    wa_number = st.text_input("Send to number", placeholder="+923001234567")
    if wa_number:
        st.session_state.whatsapp_number = wa_number

    if st.button("🧹 Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()


# ── Main Content ──────────────────────────────────────────
st.markdown("""
<div class="header-banner">
    <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
        <div>
            <div class="header-title">🤖 Autoserve Bot</div>
            <div class="header-subtitle">RAG-Powered Electronics Customer Support · WhatsApp Ready</div>
            <div class="status-badge">● Live</div>
        </div>
        <div style="text-align:right; color:#4a5568; font-size:0.78rem;">
            Powered by Groq + FAISS<br>
            <span style="color:#2d3748;">llama3-8b-8192</span>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Tabs ──────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["💬 Chat", "📊 Dataset Info", "📱 WhatsApp"])

# ════════════════════════════════════════════════════════════
#  TAB 1: CHAT
# ════════════════════════════════════════════════════════════
with tab1:
    # Metrics row
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">{st.session_state.total_queries}</div>
            <div class="metric-label">Queries Handled</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">{st.session_state.escalations}</div>
            <div class="metric-label">Escalated</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        resolved = max(0, st.session_state.total_queries - st.session_state.escalations)
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">{resolved}</div>
            <div class="metric-label">Resolved by AI</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        pct = int((resolved / max(1, st.session_state.total_queries)) * 100)
        st.markdown(f"""<div class="metric-card">
            <div class="metric-value">{pct}%</div>
            <div class="metric-label">AI Resolution Rate</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── Chat messages ────────────────────────────────────
    chat_html = '<div class="chat-container" id="chat-box">'

    if not st.session_state.messages:
        chat_html += """
        <div style="text-align:center; padding: 60px 20px; color: #2d3748;">
            <div style="font-size: 2.5rem; margin-bottom: 12px;">🤖</div>
            <div style="font-size: 1rem; color: #4a5568;">Hello! I'm Autoserve Bot.</div>
            <div style="font-size: 0.85rem; color: #2d3748; margin-top: 6px;">
                Ask me anything about our electronics products!
            </div>
            <div style="margin-top: 20px; display:flex; gap:8px; flex-wrap:wrap; justify-content:center;">
                <span style="background:rgba(43,76,126,0.3); color:#63b3ed; border-radius:20px; padding:6px 14px; font-size:0.78rem;">Best laptops under $500?</span>
                <span style="background:rgba(43,76,126,0.3); color:#63b3ed; border-radius:20px; padding:6px 14px; font-size:0.78rem;">Compare Sony vs Bose headphones</span>
                <span style="background:rgba(43,76,126,0.3); color:#63b3ed; border-radius:20px; padding:6px 14px; font-size:0.78rem;">Top rated smartphones</span>
            </div>
        </div>
        """
    else:
        for msg in st.session_state.messages:
            ts = msg.get("time", "")
            if msg["role"] == "user":
                chat_html += f"""
                <div class="msg-user">
                    <div>
                        <div class="bubble">{msg["content"]}</div>
                        <div class="timestamp">{ts}</div>
                    </div>
                </div>"""
            else:
                escalate_class = "msg-escalate" if msg.get("escalated") else ""
                chat_html += f"""
                <div class="msg-bot {escalate_class}">
                    <div class="bot-avatar">🤖</div>
                    <div>
                        <div class="bubble">{msg["content"]}</div>
                        <div class="timestamp">{ts}</div>
                    </div>
                </div>"""

    chat_html += '</div>'
    st.markdown(chat_html, unsafe_allow_html=True)

    # ── Input area ────────────────────────────────────────
    col_input, col_send = st.columns([5, 1])
    with col_input:
        user_input = st.text_input(
            "Message",
            placeholder="Ask about products, prices, specs...",
            label_visibility="collapsed",
            key="chat_input"
        )
    with col_send:
        send_btn = st.button("Send ➤", use_container_width=True)

    # ── Quick prompts ─────────────────────────────────────
    st.markdown('<div class="section-label" style="margin-top:12px;">💡 Quick Prompts</div>', unsafe_allow_html=True)
    qcols = st.columns(4)
    quick_prompts = [
        "Best laptops under $500",
        "Top rated headphones",
        "Compare iPhone vs Samsung",
        "Gaming monitors available"
    ]
    for i, qp in enumerate(quick_prompts):
        with qcols[i]:
            if st.button(qp, use_container_width=True, key=f"qp_{i}"):
                st.session_state.last_input = qp
                st.session_state.processing = True
                st.rerun()

    # ── Handle send — only on button click, not on every rerun ──
    final_input = None
    if send_btn and user_input and user_input != st.session_state.last_input:
        final_input = user_input
        st.session_state.last_input = user_input
    elif st.session_state.processing and st.session_state.last_input:
        final_input = st.session_state.last_input
        st.session_state.processing = False

    if final_input:
        if not st.session_state.vector_store_ready:
            st.error("⚠️ Please build the Knowledge Base first using the sidebar button.")
        elif not os.environ.get("GROQ_API_KEY"):
            st.error("⚠️ Please enter your Groq API Key in the sidebar.")
        else:
            now = datetime.now().strftime("%H:%M")

            # Add user message
            st.session_state.messages.append({
                "role": "user",
                "content": final_input,
                "time": now
            })
            st.session_state.total_queries += 1

            # Check escalation
            from rag_engine import should_escalate, generate_response

            escalate = should_escalate(final_input)
            if escalate:
                st.session_state.escalations += 1

            # Build history for multi-turn
            history = [
                {"role": m["role"], "content": m["content"]}
                for m in st.session_state.messages[-6:]
                if m["role"] in ["user", "assistant"]
            ]

            with st.spinner("🔍 Searching knowledge base..."):
                try:
                    response = generate_response(final_input, history[:-1])
                    if escalate:
                        response += "\n\n⚠️ *This query has been flagged for human agent review.*"
                except Exception as e:
                    response = f"Sorry, I encountered an error: {str(e)}"

            st.session_state.messages.append({
                "role": "assistant",
                "content": response,
                "time": now,
                "escalated": escalate
            })

            # Send to WhatsApp if number provided
            if st.session_state.whatsapp_number and os.environ.get("TWILIO_ACCOUNT_SID"):
                from whatsapp_handler import send_whatsapp_message, format_bot_response_for_whatsapp
                formatted = format_bot_response_for_whatsapp(response, escalate)
                send_whatsapp_message(st.session_state.whatsapp_number, formatted)

            st.rerun()


# ════════════════════════════════════════════════════════════
#  TAB 2: DATASET INFO
# ════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### 📦 Dataset Overview")
    st.markdown("**Source:** [Kaggle — Electronics Products Amazon 10K Items](https://www.kaggle.com/datasets/akeshkumarhp/electronics-products-amazon-10k-items)")

    from data_loader import get_dataset_stats
    stats = get_dataset_stats()

    if stats:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:12px;">
                <div class="metric-value">{stats['total_products']:,}</div>
                <div class="metric-label">Total Products</div>
            </div>""", unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="metric-card" style="margin-bottom:12px;">
                <div class="metric-value">{len(stats['columns'])}</div>
                <div class="metric-label">Data Columns</div>
            </div>""", unsafe_allow_html=True)

        st.markdown("**Columns in Dataset:**")
        st.code(", ".join(stats["columns"]), language="text")

        if "categories" in stats:
            st.markdown("**Top Categories:**")
            import pandas as pd
            cat_df = pd.DataFrame(
                list(stats["categories"].items()),
                columns=["Category", "Count"]
            ).sort_values("Count", ascending=False)
            st.bar_chart(cat_df.set_index("Category"))
    else:
        st.info("📁 Dataset not found. Please place `electronics.csv` in the `data/` folder.")
        st.markdown("""
        **Setup Instructions:**
        1. Download from [Kaggle](https://www.kaggle.com/datasets/akeshkumarhp/electronics-products-amazon-10k-items)
        2. Create a `data/` folder in your project
        3. Place the CSV file there and rename it to `electronics.csv`
        4. Click **Build Knowledge Base** in the sidebar
        """)


# ════════════════════════════════════════════════════════════
#  TAB 3: WHATSAPP
# ════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 📱 WhatsApp Integration via Twilio Sandbox")

    # ── Step by step connection guide ────────────────────
    st.markdown("""
    <div style="background:rgba(26,31,53,0.8); border:1px solid rgba(99,179,237,0.15); border-radius:12px; padding:20px; margin-bottom:20px;">
    <strong style="color:#63b3ed; font-size:1rem;">📋 How to Connect Your WhatsApp (Step by Step)</strong>
    <ol style="color:#a0aec0; margin-top:12px; line-height:2;">
        <li>Go to <a href="https://www.twilio.com/try-twilio" target="_blank" style="color:#63b3ed;">twilio.com</a> and sign up for free</li>
        <li>In the dashboard, go to <strong style="color:#e2e8f0;">Messaging → Try it out → Send a WhatsApp message</strong></li>
        <li>You will see a code like: <code style="color:#68d391;">join &lt;word-word&gt;</code></li>
        <li><strong style="color:#e2e8f0;">From your WhatsApp</strong>, send that code to <code style="color:#68d391;">+1 415 523 8886</code></li>
        <li>You'll receive a confirmation: <em style="color:#68d391;">"You are now connected to the sandbox"</em></li>
        <li>Now enter your credentials below and click <strong style="color:#e2e8f0;">Send Test Message</strong></li>
    </ol>
    <div style="background:rgba(237,137,54,0.1); border:1px solid rgba(237,137,54,0.3); border-radius:8px; padding:10px; margin-top:12px; color:#ed8936; font-size:0.82rem;">
    ⚠️ <strong>Important:</strong> Your phone must send the join code first. Otherwise messages won't deliver.
    </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Enter Your Twilio Credentials:**")
        twilio_sid = st.text_input("Twilio Account SID", type="password", placeholder="ACxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx")
        twilio_token = st.text_input("Twilio Auth Token", type="password", placeholder="your_auth_token_here")

        if twilio_sid:
            os.environ["TWILIO_ACCOUNT_SID"] = twilio_sid
        if twilio_token:
            os.environ["TWILIO_AUTH_TOKEN"] = twilio_token

        if twilio_sid and twilio_token:
            st.success("✅ Credentials loaded!")
        else:
            st.info("ℹ️ Find these in your Twilio Console dashboard")

    with col2:
        st.markdown("**Send Test Message to Your WhatsApp:**")
        test_number = st.text_input(
            "Your WhatsApp Number",
            placeholder="+923001234567",
            help="Enter your own number — the one you used to join the sandbox"
        )
        test_msg = st.text_area(
            "Message",
            value="Hello! I'm Autoserve Bot. How can I help you today? 🤖",
            height=100
        )

        if st.button("📤 Send Test Message", use_container_width=True):
            if not os.environ.get("TWILIO_ACCOUNT_SID") or not os.environ.get("TWILIO_AUTH_TOKEN"):
                st.error("❌ Please enter your Twilio SID and Auth Token first.")
            elif not test_number:
                st.warning("⚠️ Please enter your WhatsApp number.")
            else:
                from whatsapp_handler import send_whatsapp_message
                with st.spinner("Sending..."):
                    result = send_whatsapp_message(test_number, test_msg)
                if result["status"] == "success":
                    st.success(f"✅ Message sent! Check your WhatsApp. (SID: {result['sid']})")
                else:
                    st.error(f"❌ Failed: {result['message']}")
                    st.markdown("""
                    **Common fixes:**
                    - Make sure you sent the join code from your WhatsApp first
                    - Check your SID and Auth Token are correct
                    - Verify the number format: `+923001234567`
                    """)

    st.markdown("---")
    st.markdown("""
    <div style="background:rgba(26,31,53,0.6); border:1px solid rgba(99,179,237,0.1); border-radius:10px; padding:16px; font-size:0.85rem; color:#718096;">
    <strong style="color:#a0aec0;">📝 Your .env File Should Look Like:</strong><br><br>
    <code style="color:#63b3ed; line-height:2;">
    GROQ_API_KEY=gsk_your_key_here<br>
    TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxxxxxxx<br>
    TWILIO_AUTH_TOKEN=your_auth_token<br>
    TWILIO_WHATSAPP_NUMBER=whatsapp:+14155238886
    </code>
    </div>
    """, unsafe_allow_html=True)