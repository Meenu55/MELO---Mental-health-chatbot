import streamlit as st
import firebase_admin
from firebase_admin import credentials, firestore
import datetime
import pytz
import pandas as pd

# ========= CONFIG ===========
class Config:
    PAGE_TITLE = "MELO Admin Panel"
    PAGE_ICON = "🛠️"
    LAYOUT = "wide"
    FIREBASE_CONFIG = "serviceAccountKey.json"  # <-- Update if needed
    ADMIN_PASSWORD = "admin123"  # Change this to your secure admin password

# ========= FIREBASE ===========
class FirebaseManager:
    def __init__(self):
        self.db = None
        self.initialize_firebase()

    def initialize_firebase(self):
        try:
            if not firebase_admin._apps:
                cred = credentials.Certificate(Config.FIREBASE_CONFIG)
                firebase_admin.initialize_app(cred)
            self.db = firestore.client()
        except Exception as e:
            st.error(f"Firebase init error: {str(e)}")

    def get_users(self):
        return list(self.db.collection("users").stream())

    def get_chats(self):
        return list(self.db.collection("chats").stream())

    def delete_user(self, email: str):
        try:
            self.db.collection("users").document(email).delete()
            return True
        except Exception as e:
            st.error(f"Failed to delete user: {str(e)}")
            return False

# ========= STYLES ===========
def apply_styles():
    st.markdown("""
    <style>
    [data-testid="stSidebar"] {
        background-color: #111827;
        color: #ffffff;
    }
    .sidebar-title {
        font-size: 26px;
        font-weight: 700;
        color: #ffffff;
        margin: 20px 0;
    }
    .sidebar-option {
        padding: 8px 12px;
        border-radius: 6px;
        cursor: pointer;
        transition: background 0.3s;
    }
    .sidebar-option:hover {
        background-color: #1f2937;
    }
    </style>
    """, unsafe_allow_html=True)

# ========= SIDEBAR ===========
def sidebar():
    st.sidebar.markdown('<div class="sidebar-title">💙 MELO Admin</div>', unsafe_allow_html=True)
    return st.sidebar.radio(
        "Choose a page",
        ["📊 Dashboard", "👥 Users", "💬 Chats"],
        label_visibility="collapsed"
    )

# ========= LOGIN ===========
def admin_login():
    st.title("🔒 MELO Admin Login")
    password = st.text_input("Enter admin password:", type="password")
    if st.button("Login"):
        if password == Config.ADMIN_PASSWORD:
            st.session_state.admin_logged_in = True
            st.success("✅ Logged in successfully!")
            st.rerun()
        else:
            st.error("Incorrect password!")

# ========= MAIN APP ===========
def main():
    st.set_page_config(Config.PAGE_TITLE, Config.PAGE_ICON, Config.LAYOUT)
    apply_styles()

    # Initialize session for admin auth
    if "admin_logged_in" not in st.session_state:
        st.session_state.admin_logged_in = False

    if not st.session_state.admin_logged_in:
        admin_login()
        return

    fb = FirebaseManager()
    utc = pytz.UTC

    page = sidebar()

    if "Dashboard" in page:
        st.title("📊 Dashboard")
        users = fb.get_users()
        chats = fb.get_chats()

        st.metric("Total Users", len(users))
        st.metric("Total Chats", len(chats))

        if users:
            last_user = max(
                users,
                key=lambda u: u.to_dict().get(
                    "last_login", datetime.datetime(1970, 1, 1, tzinfo=utc)
                )
            )
            last_login = last_user.to_dict().get("last_login")
            if isinstance(last_login, datetime.datetime):
                last_login = last_login.strftime("%Y-%m-%d %H:%M:%S")
            st.write(f"Most recent user login: **{last_login}**")

    elif "Users" in page:
        st.title("👥 Users")
        users = fb.get_users()
        user_data = []
        for u in users:
            user = u.to_dict()
            login_time = user.get("last_login")
            if isinstance(login_time, datetime.datetime):
                login_time = login_time.strftime("%Y-%m-%d %H:%M:%S")
            user_data.append({
                "Email ID": user.get("email", "N/A"),
                "Created At": user.get("created_at", "N/A"),
                "Last Login": login_time
            })

        if user_data:
            df = pd.DataFrame(user_data)
            st.dataframe(df)

            st.subheader("🗑️ Delete a User")
            email = st.text_input("Enter email id to delete")
            if st.button("Delete User"):
                if fb.delete_user(email):
                    st.success(f"User {email} deleted!")
                    st.rerun()
        else:
            st.info("No users found.")

    elif "Chats" in page:
        st.title("💬 Chats")
        chats = fb.get_chats()

        # Optional filter
        st.subheader("🔎 Filter Chats")
        filter_user = st.text_input("Filter by User Hash")

        chat_data = []
        for c in chats:
            chat = c.to_dict()
            timestamp = chat.get("timestamp")
            if isinstance(timestamp, datetime.datetime):
                timestamp = timestamp.strftime("%Y-%m-%d %H:%M:%S")
            if filter_user and filter_user not in chat.get("user", ""):
                continue
            chat_data.append({
                "User Hash": chat.get("user"),
                "User Message": chat.get("user_message"),
                "Bot Response": chat.get("bot_response"),
                "Timestamp": timestamp
            })

        if chat_data:
            df = pd.DataFrame(chat_data)
            st.dataframe(df)
        else:
            st.info("No chats found or no chats for given filter.")

if __name__ == "__main__":
    main()
