import streamlit as st
from textblob import TextBlob
import firebase_admin
from firebase_admin import credentials, firestore
import google.generativeai as genai
import datetime
import hashlib
import streamlit.components.v1 as components
from typing import Dict, List, Optional
from vector_store import load_chroma

# ===== CONFIGURATION =====
class Config:
    PAGE_TITLE = "MELO - Mental Health Companion"
    PAGE_ICON = "💙"
    LAYOUT = "wide"
    FIREBASE_CONFIG = "firebase_config.json"
    GEMINI_API_KEY = "AIzaSyB1VVF12JpLukEHSSczu_wRgSgZi6EYm0A"
    GEMINI_MODEL = "models/gemini-1.5-flash-latest"

# ===== STYLES =====
class Styles:
    @staticmethod
    def get_css() -> str:
        return """
        <style>
            /* Global Styles */
            .main {
                background-color: #1a1a1a;
                color: #e0e0e0;
                font-family: 'Inter', sans-serif;
            }
            
            .stApp {
                background-color: #1a1a1a;
            }
            
            .sidebar .sidebar-content {
                background-color: #2a2a2a;
                border-right: 1px solid #404040;
            }
            
            /* Header Styles */
            .app-header {
                background-color: #2a2a2a;
                padding: 25px 20px;
                border-radius: 8px;
                margin-bottom: 20px;
                text-align: center;
                box-shadow: 0 2px 10px rgba(0, 0, 0, 0.3);
                border: 1px solid #404040;
            }
            
            .app-header h1 {
                color: #e0e0e0;
                margin: 0;
                font-size: 2.2em;
                font-weight: 600;
            }
            
            .app-header p {
                color: #b0b0b0;
                margin: 10px 0 0 0;
                font-size: 1.1em;
                font-weight: 400;
            }
            
            /* Sidebar Styles */
            .sidebar-section {
                background-color: #2a2a2a;
                padding: 20px;
                border-radius: 8px;
                margin-bottom: 15px;
                border: 1px solid #404040;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
            }
            
            .sidebar-section h3 {
                color: #e0e0e0;
                margin-top: 0;
                margin-bottom: 15px;
                font-size: 1.2em;
                font-weight: 600;
            }
            
            .sidebar-section h4 {
                color: #c0c0c0;
                margin: 12px 0 8px 0;
                font-size: 1.0em;
                font-weight: 500;
            }
            
            /* Chat Styles */
            .chat-container {
                background-color: #2a2a2a;
                border-radius: 8px;
                padding: 20px;
                margin: 15px 0;
                border: 1px solid #404040;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
                max-height: 600px;
                overflow-y: auto;
            }
            
            .chat-message {
                margin: 12px 0;
                padding: 12px 16px;
                border-radius: 12px;
                max-width: 70%;
                word-wrap: break-word;
                line-height: 1.4;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
            }
            
            .user-message {
                background-color: #3a3a3a;
                color: #e0e0e0;
                margin-left: auto;
                border-bottom-right-radius: 4px;
                border: 1px solid #505050;
            }
            
            .bot-message {
                background-color: #333333;
                color: #d0d0d0;
                margin-right: auto;
                border-bottom-left-radius: 4px;
                border: 1px solid #505050;
            }
            
            /* Button Styles */
            .mood-buttons {
                display: flex;
                gap: 10px;
                margin: 200px 0;
                flex-wrap: wrap;
                justify-content: center;
            }
            
            .mood-button {
                background-color: #2a2a2a;
                border: 1px solid #505050;
                color: #e0e0e0;
                padding: 10px 16px;
                border-radius: 6px;
                cursor: pointer;
                transition: all 0.2s ease;
                font-weight: 500;
                box-shadow: 0 1px 3px rgba(0, 0, 0, 0.3);
            }
            
            .mood-button:hover {
                background-color: #3a3a3a;
                border-color: #606060;
                transform: translateY(-1px);
                box-shadow: 0 2px 6px rgba(0, 0, 0, 0.4);
            }
            
            .input-section h3 {
                color: #e0e0e0;
                margin-top: 0;
                margin-bottom: 500px;
                font-size: 1.2em;
                font-weight: 600;
            }
            
            /* Status indicator */
            .status-indicator {
                display: inline-block;
                width: 8px;
                height: 8px;
                background-color: #6c757d;
                border-radius: 50%;
                margin-right: 8px;
            }
            
            /* Responsive Design */
            @media (max-width: 768px) {
                .app-header h1 {
                    font-size: 1.8em;
                }
                
                .mood-buttons {
                    flex-direction: column;
                    align-items: stretch;
                }
                
                .chat-message {
                    max-width: 85%;
                }
            }
            
            /* Remove blank bars and spacing */
            .stSelectbox > div > div {
                min-height: 0;
            }
            
            .stSlider > div > div {
                min-height: 0;
            }
            
            .element-container {
                margin-bottom: 0;
            }
            
            /* Hide empty elements */
            .stMarkdown:empty {
                display: none;
            }
        </style>
        """

# ===== FIREBASE MANAGER =====
class FirebaseManager:
    def __init__(self):
        self.db = None
        self.initialize_firebase()
    
    def initialize_firebase(self):
        """Initialize Firebase app and Firestore client"""
        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate(Config.FIREBASE_CONFIG)
                firebase_admin.initialize_app(cred)
            self.db = firestore.client()
        except Exception as e:
            st.error(f"Firebase initialization error: {str(e)}")
    
    def register_user(self, email: str, password: str) -> bool:
        """Register a new user"""
        try:
            if not email or not password:
                st.error("Email and password are required")
                return False
            
            hashed_pw = hashlib.sha256(password.encode()).hexdigest()
            self.db.collection("users").document(email).set({
                "email": email,
                "password": hashed_pw,
                "created_at": datetime.datetime.now(),
                "last_login": datetime.datetime.now()
            })
            return True
        except Exception as e:
            st.error(f"Registration failed: {str(e)}")
            return False
    
    def authenticate_user(self, email: str, password: str) -> bool:
        """Authenticate user login"""
        try:
            hashed_pw = hashlib.sha256(password.encode()).hexdigest()
            user_ref = self.db.collection("users").document(email).get()
            
            if user_ref.exists and user_ref.to_dict()["password"] == hashed_pw:
                self.db.collection("users").document(email).update({
                    "last_login": datetime.datetime.now()
                })
                return True
            return False
        except Exception as e:
            st.error(f"Authentication failed: {str(e)}")
            return False
    
    def save_chat(self, email: str, user_message: str, bot_response: str):
       """Save chat interaction to database"""
       try:
           user_hash = hashlib.sha256(email.encode()).hexdigest()
           self.db.collection("chats").add({
               "user": user_hash,
               "user_message": user_message,
               "bot_response": bot_response,
               "timestamp": datetime.datetime.now()
           })
       except Exception as e:
           st.error(f"Chat saving failed: {str(e)}")

# ===== GEMINI AI MANAGER =====
class GeminiManager:
    def __init__(self):
        self.model = None
        self.vector_store = None
        self.initialize_gemini()
        self.vector_store = load_chroma()  # Load vector store

    def retrieve_context(self, query: str, k: int = 3) -> str:
        """Fetch top-k relevant chunks"""
        try:
            results = self.vector_store.similarity_search(query, k=k)
            return "\n".join([doc.page_content for doc in results])
        except Exception as e:
            return ""

    def initialize_gemini(self):
        """Initialize Gemini AI model"""
        try:
            genai.configure(api_key=Config.GEMINI_API_KEY)
            self.model = genai.GenerativeModel(model_name=Config.GEMINI_MODEL)
        except Exception as e:
            st.error(f"Gemini initialization error: {str(e)}")
    
    def generate_response(self, user_input: str) -> str:
        """Generate AI response to user input"""
        try:
            context = self.retrieve_context(user_input)
            prompt = f"""
You are MELO, a compassionate and professional mental health companion.

Use the following context if it helps:
{context}

Your role:
- Provide thoughtful, empathetic responses
- Listen without judgment and validate feelings
- Offer gentle guidance and practical coping strategies
- Use warm, professional language that feels safe and supportive

Respond using the following reference if appropriate:

For sadness: Journaling, emotional check-in, listening to calming music  
For anger: Take a breath, physical movement, venting to a safe space  
For anxiety: 4-7-8 breathing, grounding with 5-4-3-2-1 method  
For numbness: Gentle body movement, cold water splash, light task  


Guidelines:
- Keep responses concise but meaningful (1-2 sentences)
- Acknowledge their feelings and validate their experience
- If they express crisis thoughts, gently encourage professional help
- Stay supportive and realistic
- Use warm emojis wherever necessary

User message: "{user_input}"

Respond as MELO with compassion:
"""
            
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            return "I'm having trouble responding right now. Please try again in a moment. I'm here to support you."

# ===== AUDIO MANAGER =====
class AudioManager:
    @staticmethod
    def speak_text(text: str):
        """Convert text to speech with improved human-like voice"""
        # Clean text for better speech
        clean_text = text.replace('"', '').replace("'", "").replace("\n", " ").strip()
        
        js_code = f"""
        <script>
        function speakText() {{
            if ('speechSynthesis' in window) {{
                window.speechSynthesis.cancel();
                
                var msg = new SpeechSynthesisUtterance(`{clean_text}`);
                msg.lang = 'en-US';
                msg.pitch = 1.0;
                msg.rate = 0.85;
                msg.volume = 0.9;
                
                // Select most natural voice
                var voices = speechSynthesis.getVoices();
                var preferredVoice = voices.find(voice => 
                    voice.name.includes('Google US English') || 
                    voice.name.includes('Microsoft Zira') ||
                    voice.name.includes('Samantha') ||
                    (voice.lang === 'en-US' && voice.name.includes('Female'))
                );
                
                if (preferredVoice) {{
                    msg.voice = preferredVoice;
                }} else if (voices.length > 0) {{
                    msg.voice = voices.find(voice => voice.lang === 'en-US') || voices[0];
                }}
                
                window.speechSynthesis.speak(msg);
            }}
        }}
        
        if (speechSynthesis.getVoices().length !== 0) {{
            speakText();
        }} else {{
            speechSynthesis.addEventListener("voiceschanged", function() {{
                speakText();
            }}, {{ once: true }});
        }}
        </script>
        """
        components.html(js_code, height=0)

# ===== SESSION MANAGER =====
class SessionManager:
    @staticmethod
    def initialize_session():
        """Initialize session state variables"""
        if "logged_in" not in st.session_state:
            st.session_state.logged_in = False
        if "email" not in st.session_state:
            st.session_state.email = ""
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

# ===== UI COMPONENTS =====
class UIComponents:
    @staticmethod
    def render_header():
        """Render main application header"""
        st.markdown('''
        <div class="app-header">
            <h1>💙 MELO - Mental Health Companion</h1>
            <p>Your trusted space for mental health support and guidance</p>
        </div>
        ''', unsafe_allow_html=True)
    

    @staticmethod
    def render_chat_history():
        """Render chat history - no preview messages"""
        if st.session_state.chat_history:
            st.markdown('<div class="chat-container">', unsafe_allow_html=True)
            for entry in st.session_state.chat_history:
                if entry["role"] == "user":
                    st.markdown(f'<div class="chat-message user-message">{entry["text"]}</div>', 
                              unsafe_allow_html=True)
                else:
                    st.markdown(f'<div class="chat-message bot-message">MELO: {entry["text"]}</div>', 
                              unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="chat-container">', unsafe_allow_html=True)
            st.markdown('<div style="text-align: center; color: #888888; font-style: italic; padding: 20px;">Start a conversation by typing a message below</div>', unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)
    
    @staticmethod
    def render_quick_actions():
        """Render quick action buttons"""
        st.markdown('<div class="input-section">', unsafe_allow_html=True)
        st.markdown("### 🎯 Quick Support Options")
        
        col1, col2, col3, col4 = st.columns(4)
        
        mood_responses = {
            "encourage": "I need encouragement and motivation",
            "anxious": "I'm feeling anxious and need calming strategies",
            "sad": "I'm feeling sad and could use emotional support",
            "relax": "I need relaxation techniques and stress relief"
        }
        
        selected_quick_action = None
        
        with col1:
            if st.button("🌟 Encouragement", key="btn_encourage", use_container_width=True):
                selected_quick_action = mood_responses["encourage"]
        with col2:
            if st.button("😟 Anxiety Help", key="btn_anxious", use_container_width=True):
                selected_quick_action = mood_responses["anxious"]
        with col3:
            if st.button("😢 Emotional Support", key="btn_sad", use_container_width=True):
                selected_quick_action = mood_responses["sad"]
        with col4:
            if st.button("🧘 Relaxation", key="btn_relax", use_container_width=True):
                selected_quick_action = mood_responses["relax"]
        
        st.markdown('</div>', unsafe_allow_html=True)
        
        return selected_quick_action
    
    @staticmethod
    def render_login_form(firebase_manager: FirebaseManager):
        """Render login/registration form"""
        st.markdown('<div class="app-header"><h1>💙 MELO - Mental Health Companion</h1><p>Please sign in to access your personal mental health support</p></div>', unsafe_allow_html=True)
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            tab1, tab2 = st.tabs(["Sign In", "Create Account"])
            
            with tab1:
                with st.form("login_form"):
                    email = st.text_input("Email Address", placeholder="your.email@example.com")
                    password = st.text_input("Password", type="password", placeholder="Enter your password")
                    
                    if st.form_submit_button("Sign In", use_container_width=True):
                        if firebase_manager.authenticate_user(email, password):
                            st.session_state.logged_in = True
                            st.session_state.email = email
                            st.success("Welcome back!")
                            st.rerun()
                        else:
                            st.error("Invalid email or password. Please try again.")
            
            with tab2:
                with st.form("register_form"):
                    reg_email = st.text_input("Email Address", placeholder="your.email@example.com")
                    reg_password = st.text_input("Password", type="password", placeholder="Create a secure password")
                    confirm_password = st.text_input("Confirm Password", type="password", placeholder="Confirm your password")
                    
                    if st.form_submit_button("Create Account", use_container_width=True):
                        if reg_password != confirm_password:
                            st.error("Passwords don't match!")
                        elif len(reg_password) < 6:
                            st.error("Password must be at least 6 characters long!")
                        elif firebase_manager.register_user(reg_email, reg_password):
                            st.success("Account created successfully! Please sign in.")
                        else:
                            st.error("Account creation failed. Please try again.")

# ===== MAIN APPLICATION =====
class MELOApp:
    def __init__(self):
        self.firebase_manager = FirebaseManager()
        self.gemini_manager = GeminiManager()
        self.setup_page()
    
    def setup_page(self):
        """Setup page configuration and styles"""
        st.set_page_config(
            page_title=Config.PAGE_TITLE,
            page_icon=Config.PAGE_ICON,
            layout=Config.LAYOUT,
            initial_sidebar_state="expanded"
        )
        
        # Apply custom CSS
        st.markdown(Styles.get_css(), unsafe_allow_html=True)
        
        # Initialize session
        SessionManager.initialize_session()
    
    def run(self):
        """Main application logic"""
        if not st.session_state.logged_in:
            self.render_login_page()
        else:
            self.render_main_app()
    
    def render_login_page(self):
        """Render login page"""
        UIComponents.render_login_form(self.firebase_manager)
    
    def render_main_app(self):
        """Render main application interface"""
        # Sidebar
        #UIComponents.render_sidebar_dashboard(self.firebase_manager)
        
        # Main content
        UIComponents.render_header()
        UIComponents.render_chat_history()
        quick_action = UIComponents.render_quick_actions()
        self.render_chat_input(quick_action)
        self.render_chat_controls()
    
    def render_chat_input(self, quick_action: Optional[str]):
            """Render chat input section with wider text box"""
            st.markdown('<div class="input-section">', unsafe_allow_html=True)
            st.markdown("### 💬 Share your thoughts")

            # Create a container for the input area with custom CSS
            st.markdown("""
            <style>
                .wide-input {
                    width: 100% !important;
                }
                .wide-input textarea {
                    min-height: 120px !important;
                    height: 120px !important;
                }
                .stTextInput>div>div>input {
                    width: 100% !important;
                    padding: 12px !important;
                    font-size: 16px !important;
                }
            </style>
            """, unsafe_allow_html=True)

            # Use columns to control the layout
            col1, col2 = st.columns([8, 1])  # Wider input column, smaller button column
            
            with col1:
                # Text input field - now wider
                user_input = st.text_input(
                    "Your message:", 
                    key="main_input", 
                    label_visibility="collapsed",
                    placeholder="Type your message here...",
                )
            
            with col2:
                # Voice input button aligned with text input
                st.markdown("""
                <div style="margin-top: 28px;">
                </div>
                """, unsafe_allow_html=True)

            # Buttons row
            btn_col1, btn_col2 = st.columns([4, 1])
            with btn_col1:
                send_clicked = st.button("Send Message", key="send_btn", use_container_width=True)
            with btn_col2:
                if st.button("🔊 Repeat Last", key="repeat_btn", use_container_width=True):
                    if st.session_state.chat_history and st.session_state.chat_history[-1]["role"] == "bot":
                        AudioManager.speak_text(st.session_state.chat_history[-1]["text"])
                    else:
                        st.warning("No message to repeat")

            # Handle input
            if send_clicked or quick_action:
                query = user_input if user_input else quick_action
                if query:
                    self.process_user_input(query)
                    st.rerun()
                else:
                    st.warning("Please enter a message or select a quick action.")

    
    def render_chat_controls(self):
        """Render chat control buttons"""
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("Clear Chat", key="clear_btn", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()
        
        with col2:
            if st.button("Save Session", key="save_btn", use_container_width=True):
                st.success("Session saved!")
        
        with col3:
            if st.button("Sign Out", key="logout_btn", use_container_width=True):
                st.session_state.logged_in = False
                st.session_state.email = ""
                st.session_state.chat_history = []
                st.rerun()
    
    def process_user_input(self, query: str):
        """Process user input and generate response"""
        # Add user message to history
        st.session_state.chat_history.append({"role": "user", "text": query})
        
        # Generate AI response
        bot_response = self.gemini_manager.generate_response(query)
        st.session_state.chat_history.append({"role": "bot", "text": bot_response})
        
        # Save to database
        self.firebase_manager.save_chat(st.session_state.email, query, bot_response)
        
        # Speak response with improved voice
        AudioManager.speak_text(bot_response)

# ===== APPLICATION ENTRY POINT =====
def main():
    """Application entry point"""
    app = MELOApp()
    app.run()

if __name__ == "__main__":
    main()
