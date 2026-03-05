from langchain_text_splitters import CharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.document_loaders.csv_loader import CSVLoader
from langchain_huggingface import HuggingFaceEmbeddings

from dotenv import load_dotenv
load_dotenv()

class VectorStore:
    def __init__(self, csv_file:str, persist_directory:str="chroma_db"):
        self.csv_file = csv_file
        self.persist_directory = persist_directory
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")

    def create_vector_store(self):
        # Load the CSV file using CSVLoader
        loader = CSVLoader(file_path=self.csv_file, encoding='utf-8', metadata_columns=[])
        documents = loader.load()

        # Split the documents into smaller chunks using CharacterTextSplitter
        text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=0)
        split_documents = text_splitter.split_documents(documents)

        # Create a Chroma vector store (persistence is automatic in Chroma >=0.4)
        Chroma.from_documents(
            documents=split_documents,
            embedding=self.embeddings,
            persist_directory=self.persist_directory
        )
    
    def load_vector_store(self):
        # Load the existing Chroma vector store from disk
        vector_store = Chroma(
            embedding_function=self.embeddings,
            persist_directory=self.persist_directory
        )
        return vector_store