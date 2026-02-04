import os
import time
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from tqdm.auto import tqdm
from pinecone import Pinecone, ServerlessSpec
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
#from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.embeddings import HuggingFaceEmbeddings


load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_ENV = os.getenv("PINECONE_ENV")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")

os.environ["GOOGLE_API_KEY"] = GOOGLE_API_KEY
#UPLOAD_DIR = "./uploaded_docs"
#os.makedirs(UPLOAD_DIR, exist_ok=True)

UPLOAD_DIR = Path(__file__).parent / "uploaded_docs"

# Create directory with proper permissions
try:
    UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
    print(f"✓ Upload directory created/verified: {UPLOAD_DIR}")
except Exception as e:
    print(f"✗ Error creating upload directory: {e}")
    # Try alternative location
    UPLOAD_DIR = Path("uploaded_docs")
    UPLOAD_DIR.mkdir(exist_ok=True, parents=True)
    

pc = Pinecone(api_key=PINECONE_API_KEY)
spec = ServerlessSpec(cloud='aws', region=PINECONE_ENV)
existing_index = [i["name"] for i in pc.list_indexes()]

# Check if index exists and has correct dimension
if PINECONE_INDEX_NAME in existing_index:
    index_info = pc.describe_index(PINECONE_INDEX_NAME)
    if index_info.dimension == 384:
        print(f"Index {PINECONE_INDEX_NAME} exists with correct dimension (384)")
    else:
        print(f"Deleting index with wrong dimension ({index_info.dimension})...")
        pc.delete_index(PINECONE_INDEX_NAME)
        existing_index.remove(PINECONE_INDEX_NAME)
        time.sleep(5)

# Create index if it doesn't exist
if PINECONE_INDEX_NAME not in existing_index:
    print(f"Creating index {PINECONE_INDEX_NAME} with dimension 384...")
    pc.create_index(
        name=PINECONE_INDEX_NAME,
        dimension=384,  # MUST be 384
        metric="dotproduct",
        spec=spec
    )
    
    # Wait for index to be ready
    while not pc.describe_index(PINECONE_INDEX_NAME).status["ready"]:
        time.sleep(1)
    print("Index created and ready!")

index = pc.Index(PINECONE_INDEX_NAME)

async def load_vectorstore(uploaded_files, role: str, doc_id: str):
    #embed_model = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
    embed_model = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    for file in uploaded_files:
        save_path = Path(UPLOAD_DIR) / file.filename
        with open(save_path, "wb") as f:
            f.write(file.file.read())

        loader = PyPDFLoader(str(save_path))
        documents = loader.load()

        splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
        chunks = splitter.split_documents(documents)

        texts = [chunk.page_content for chunk in chunks]
        ids = [f"{doc_id}-{i}" for i in range(len(chunks))]
        metadatas = [
            {
                "source": file.filename,
                "doc_id": doc_id,
                "role": role,
                "page": chunk.metadata.get("page", 0)
            }
            for i, chunk in enumerate(chunks)
        ]

        print(f"Embedding {len(texts)} chunks...")
        # Run embedding in main thread
        embeddings = await asyncio.to_thread(embed_model.embed_documents,texts)

        print("Uploading to Pinecone...")
        with tqdm(total=len(embeddings), desc="Upserting to Pinecone") as progress:
            index.upsert(vectors=zip(ids, embeddings, metadatas))
            progress.update(len(embeddings))

        print(f"Upload complete for {file.filename}")