import streamlit as st
import os
from backend import process_document, get_answer

# Page Config
st.set_page_config(page_title="InsightAgent", layout="wide")

st.title("🤖 InsightAgent: RAG Knowledge Assistant")
st.markdown("Upload a PDF and ask questions. I will answer based strictly on the document.")

# Sidebar for File Upload
with st.sidebar:
    st.header("📂 Document Upload")
    uploaded_file = st.file_uploader("Upload your PDF here", type="pdf")
    
    if uploaded_file:
        if st.button("Process Document"):
            with st.spinner("Analyzing document... (This creates embeddings)"):
                # Call the backend function
                if "vector_db" not in st.session_state:
                    st.session_state.vector_db = process_document(uploaded_file)
                st.success("Document processed! You can now chat.")

# Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User Input
if prompt := st.chat_input("Ask a question about your PDF..."):
    # 1. Show User Message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Generate Response
    with st.chat_message("assistant"):
        if "vector_db" in st.session_state:
            with st.spinner("Thinking..."):
                response = get_answer(prompt, st.session_state.vector_db)
                st.markdown(response)
                st.session_state.messages.append({"role": "assistant", "content": response})
        else:
            st.error("Please upload and process a PDF first.")