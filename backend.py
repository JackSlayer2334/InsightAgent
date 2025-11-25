import os
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders import PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.chains import RetrievalQA
from dotenv import load_dotenv

# Load API Keys
load_dotenv()

# 1. Initialize LLM (Llama 3 via Groq - Super Fast)
llm = ChatGroq(
    temperature=0, 
    model_name="llama-3.3-70b-versatile",  
    groq_api_key=os.getenv("GROQ_API_KEY")
)

# 2. Initialize Embeddings (Free local model)
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

# 3. Document Processing Function
def process_document(uploaded_file):
    """
    Reads a PDF file, splits it into chunks, and stores it in ChromaDB.
    """
    # Save the uploaded file temporarily
    temp_path = f"./temp_{uploaded_file.name}"
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    # Load and Split
    loader = PyPDFLoader(temp_path)
    documents = loader.load()
    
    # Split text into chunks of 1000 characters with overlap
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    texts = text_splitter.split_documents(documents)

    # Create Vector Store (This is the "Brain" that remembers the PDF)
    vector_db = Chroma.from_documents(
        documents=texts, 
        embedding=embeddings,
        persist_directory="./chroma_db" 
    )
    
    # Cleanup
    os.remove(temp_path)
    return vector_db

# 4. Retrieval Function
def get_answer(question, vector_db):
    """
    Searches the vector DB for context and asks the LLM to answer.
    """
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=vector_db.as_retriever(search_kwargs={"k": 3}),
        return_source_documents=True
    )
    
    response = qa_chain.invoke({"query": question})
    return response["result"]