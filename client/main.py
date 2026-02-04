import streamlit as st
from dotenv import load_dotenv
import requests
from requests.auth import HTTPBasicAuth
import os

load_dotenv()


API_URL=os.getenv("API_URL")

st.set_page_config(page_title="Healthcare RAG Chatbot",layout="centered")

# Session state initalization
if "username" not in st.session_state:
    st.session_state.username=""
    st.session_state.password=""
    st.session_state.role=""
    st.session_state.logged_in=False
    st.session_state.mode="auth"

# Auth header
def get_auth():
    return HTTPBasicAuth(st.session_state.username,st.session_state.password)

# Auth UI

def auth_ui():
    st.title("Healthcare RAG App")
    st.subheader("Login or Signup")

    tab1,tab2=st.tabs(["Login","Signup"])

    # Login
    with tab1:
        username=st.text_input("Username",key="login_user")
        password=st.text_input("Password",type="password",key="login_pass")
        if st.button("Login"):
            res=requests.get(f"{API_URL}/login",auth=HTTPBasicAuth(username,password))
            if res.status_code==200:
                user_data=res.json()
                st.session_state.username=username
                st.session_state.password=password
                st.session_state.role=user_data["role"]
                st.session_state.logged_in=True
                st.session_state.mode="chat"
                st.success(f"Welcome {username}")
                st.rerun()
            else:
                st.error(res.json().get("detail","Login failed"))


    # Signup
    with tab2:
        new_user=st.text_input("New Username",key="signup_user")
        new_pass=st.text_input("New Password",type="password",key="signup_pass")
        new_role=st.selectbox("Choose Role",["admin","doctor","nurse","patient","other"])
        if st.button("Signup"):
            payload={"username":new_user,"password":new_pass,"role":new_role}
            res=requests.post(f"{API_URL}/signup",json=payload)
            if res.status_code==200:
                user_data=res.json()
                st.success("Signup successful! You can login.")
            else:
                st.error(res.json().get("detail","Signup failed"))



# Upload PDF (Admin only)
def upload_docs():
    with st.expander("📤 Upload Documents (Admin Only)", expanded=False):
        st.markdown("### Upload PDF for specific Role")
        uploaded_file = st.file_uploader("Choose a PDF file", type=["pdf"])
        role_for_doc = st.selectbox("Target Role for docs", ["doctor", "nurse", "patient", "other"])
        
        if st.button("Upload Document", type="primary"):
            if uploaded_file:
                files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
                data = {"role": role_for_doc}
                with st.spinner("Uploading document..."):
                    try:
                        res = requests.post(f"{API_URL}/upload_docs", files=files, data=data, auth=get_auth())
                        
                        # Check if response is valid JSON
                        if res.status_code == 200:
                            try:
                                doc_info = res.json()
                                st.success(f"✅ Uploaded: {uploaded_file.name}")
                                st.info(f"**Doc ID:** {doc_info['doc_id']}\n**Accessible to:** {doc_info['accessible_to']}")
                            except ValueError:
                                # Response is not JSON
                                st.success(f"✅ Uploaded: {uploaded_file.name}")
                                st.info("Upload successful (no details available)")
                        else:
                            # Try to get error message from JSON
                            try:
                                error_data = res.json()
                                error_msg = error_data.get('detail', 'Upload failed')
                            except ValueError:
                                # Response is not JSON, use text or status code
                                error_msg = res.text if res.text else f"HTTP Error {res.status_code}"
                            
                            st.error(f"❌ {error_msg}")
                            
                    except requests.exceptions.RequestException as e:
                        st.error(f"❌ Network error: {str(e)}")
            else:
                st.warning("Please upload a file")



# chat interface
def chat_interface():
    st.subheader("Ask a healthcare question")
    msg=st.text_input("Your query")

    if st.button("Send"):
        if not msg.strip():
            st.warning("Please enter a query")
        
        res=requests.post(f"{API_URL}/chat",data={"message":msg},auth=get_auth())
        if res.status_code==200:
            reply=res.json()
            st.markdown('### Answer: ')
            st.success(reply["answer"])
            if reply.get("sources"):
                for src in reply["sources"]:
                    st.write(f"--{src}")
        else:
            st.error(res.json().get("detail","Something is wrong."))


# main flow
def main():
    if not st.session_state.logged_in:
        auth_ui()
    else:
        # Header with user info and logout
        col1, col2, col3 = st.columns([4, 2, 1])
        with col1:
            st.title(f"Welcome, {st.session_state.username}")
        with col2:
            st.markdown(f"**Role:** `{st.session_state.role}`")
        with col3:
            if st.button("Logout", type="secondary"):
                st.session_state.logged_in = False
                st.session_state.username = ""
                st.session_state.password = ""
                st.session_state.role = ""
                st.session_state.mode = "auth"
                st.session_state.chat_history = []
                st.session_state.current_query = ""
                st.rerun()
        
        st.markdown("---")
        
        # Role-based interface
        if st.session_state.role == "admin":
            # Admin has both upload and chat
            tab1, tab2 = st.tabs(["Chat", " Upload"])
            
            with tab1:
                chat_interface()
            
            with tab2:
                upload_docs()  # ← CORRECT: Called inside main()
        else:
            # Non-admin only has chat
            chat_interface()

if __name__ == "__main__":
    main()