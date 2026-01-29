# This is the best verison with theme code


import streamlit as st
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

# --- 1. Configuration & Setup ---
load_dotenv()
# os.environ["GOOGLE_API_KEY"] = os.getenv("gemini")
# if you are using the file in local machine uncomment the above key command 

st.set_page_config(page_title="My Personal AI Mentor", layout="wide", page_icon="🎓")

# Define all available modules here. Key = UI Name, Value = Internal ID
MODULES = {
    "Python": "python", "EDA": "eda", "Stats": "stats", "SQL": "sql",
    "Power BI": "power bi", "ML": "ml", "ANN": "ann", "CNN": "cnn",
    "RNN": "rnn", "Gen AI": "gen ai", "Agentic AI": "agentic ai"
}

# --- 2. Helper Functions ---
@st.cache_resource
def load_llm():
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash-lite",
        # model="gemini-2.5-flash",
        temperature=0.5,
        max_output_tokens=230
    )

def init_session():
    """Initialize all session state variables in one place."""
    defaults = {
        "experience": "",
        "theme": "Dark",
        "chat_history": {key: [] for key in MODULES.values()}, # Dynamic initialization
        "chat_status": {key: {"ended": False, "greeted": False} for key in MODULES.values()}
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def apply_theme():
    """
    Applies a seamless theme.
    FIXES:
    1. Forces the Bottom Input Area to be PURE WHITE in Light Mode (removing the black bar).
    2. Ensures Code Snippets are readable (Gray in Light Mode, Dark in Dark Mode).
    """
    is_dark = st.session_state.theme == "Dark"

    # --- 1. Define Colors ---
    if is_dark:
        main_bg = "#000000"      # Deep Dark Blue/Black
        text_col = "#ffffff"
        header_col = "#8CFF00"   # Green
        input_bg = "#000000"     # Lighter dark for inputs
        border_col = "#000000"
        
        # Code Blocks (Dark Mode)
        code_bg = "#000000"
        code_text = "#ffffff"
        
    else:
        main_bg = "#ffffff"      # Pure White
        text_col = "#000000"     # Dark Gray text
        header_col = "#0068C9"   # Blue headers
        input_bg = "#ffffff"     # Light Gray for input box
        border_col = "#ffffff"
        
        # Code Blocks (Light Mode)
        code_bg = "#ffffff"      # Very Light Gray (Matches Notion/GitHub style)
        code_text = "#000000"

    # --- 2. Inject CSS ---
    css = f"""
    <style>
        /* 1. Main Backgrounds (Sidebar + Main Page) */
        .stApp, section[data-testid="stSidebar"] {{
            background-color: {main_bg} !important;
            color: {text_col} !important;
        }}

        /* 2. THE FIX: Force Bottom Container to Match Main Background */
        /* Target the specific data-testid for the bottom block */
        div[data-testid="stBottomBlockContainer"] {{
            background-color: {main_bg} !important;
            border-top: 1px solid {border_col};
        }}
        
        /* Force the inner wrapper to be transparent or match bg */
        div[data-testid="stBottomBlockContainer"] > div {{
             background-color: {main_bg} !important;
        }}

        /* 3. Typography */
        h1, h2, h3 {{ color: {header_col} !important; }}
        p, .stMarkdown, li, span, div {{ color: {text_col} !important; }}

        /* 4. Input Fields (The actual typing box) */
        .stTextInput input, .stChatInput textarea {{
            background-color: {input_bg} !important;
            color: {text_col} !important;
            border: 1px solid {border_col} !important;
            border-radius: 10px;
        }}
        
        /* 5. Code Snippet Styling */
        code {{
            color: {code_text} !important;
            background-color: {code_bg} !important;
        }}
        .stCodeBlock pre {{
            background-color: {code_bg} !important;
            border: 1px solid {border_col};
            border-radius: 5px;
        }}

        /* 6. Chat Bubbles */
        .stChatMessage {{
            background-color: {input_bg};
            border: 1px solid {border_col};
            border-radius: 12px;
        }}
        
        /* 7. Remove Header (Transparent) */
        header[data-testid="stHeader"] {{ background: transparent; }}
    </style>
    """
    st.markdown(css, unsafe_allow_html=True)

def generate_response(topic_name, question):
    """
    Generates a concise, EL11 (Explain Like I'm 11) response for beginners.
    """
    prompt = f"""
    Role: You are a concise and friendly {topic_name} Tutor for a complete beginner.
    
    GOAL: Explain the concept simply and quickly.

    STRICT CONSTRAINTS:
    1. **Simplicity**: Use 9th-grade English. Avoid big words.
    2. **Length**: Keep the text explanation UNDER 230 words.
    3. **Structure**:
       - 💡 **Analogy** :  FIVE sentence real-world comparison.
       - 📖 **Concept** :  FIVE sentences defining it simply.
       - 💻 **Example** :  A very short code snippet OR 5 simple bullet points.
       - 🖼️ **Visual**  :  If abstract, add `` on a new line.

    SCOPE CHECK:
    If the question is unrelated to {topic_name}, reply ONLY:
    "I'd love to chat, but I'm currently tuned to help you master {topic_name}. Could we try a question related to that? 🤝"
    User Question: {question}
    """
    try:
        return load_llm().invoke(prompt).content
    except Exception as e:
        return f"⚠️ Error: {str(e)}"
    

# --- 3. Main Interface Logic ---
init_session()

# Sidebar: Theme & Navigation
st.sidebar.title("🧭 Navigation")
st.session_state.theme = st.sidebar.radio("🎨 Theme", ["Dark", "Light"], index=0 if st.session_state.theme == "Dark" else 1)
apply_theme()

selected_page = st.sidebar.radio("📚 Modules", ["Home"] + list(MODULES.keys()))

# Sidebar: History Preview
if selected_page != "Home":
    topic_key = MODULES[selected_page]
    if st.session_state.chat_history[topic_key]:
        st.sidebar.markdown("### 🕘 History")
        for msg in st.session_state.chat_history[topic_key][-5:]: # Show last 5 only
            if msg["role"] == "user":
                st.sidebar.text(f"• {msg['content'][:30]}...")

# --- 4. Page Rendering ---
if selected_page == "Home":
    st.title("👋 Welcome to DS AI Mentor")
    st.markdown("Your personalized AI learning assistant.")
    st.session_state.experience = st.text_input("Enter your experience (years):", st.session_state.experience)
    st.info("👈 Select a module from the sidebar to begin.")

else:
    # This single block handles ALL topics
    topic_name = selected_page
    topic_key = MODULES[selected_page]
    history = st.session_state.chat_history[topic_key]
    status = st.session_state.chat_status[topic_key]

    st.title(f"{topic_name} Mentor 🤖")
    
    # Auto-Greeting
    if not status["greeted"]:
        greeting = f"Hello! I am your {topic_name} mentor. How can I assist you?"
        history.append({"role": "ai", "content": greeting})
        status["greeted"] = True

    # Display Chat
    for msg in history:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    # Chat Input
    if not status["ended"]:
        user_input = st.chat_input(f"Ask about {topic_name}...")
        
        if user_input:
            # User Message
            history.append({"role": "user", "content": user_input})
            with st.chat_message("user"):
                st.write(user_input)

            # Check for Exit
            if user_input.lower().strip() == "bye":
                farewell = "Session paused. You can download the chat below."
                history.append({"role": "ai", "content": farewell})
                with st.chat_message("ai"):
                    st.write(farewell)
                status["ended"] = True
                st.rerun() # Refresh to show download button immediately
            
            # AI Response
            else:
                with st.chat_message("ai"):
                    with st.spinner("Thinking..."):
                        response = generate_response(topic_name, user_input)
                        st.write(response)
                history.append({"role": "ai", "content": response})

    # Footer Actions (Download / Restart)
    if status["ended"]:
        chat_str = "\n".join([f"{m['role'].upper()}: {m['content']}" for m in history])
        col1, col2 = st.columns(2)
        with col1:
            st.download_button("⬇️ Download Chat", chat_str, file_name=f"{topic_key}_chat.txt")
        with col2:
            if st.button("▶️ Continue Session"):
                status["ended"] = False

                st.rerun()
