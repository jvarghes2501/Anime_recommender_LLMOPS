import sys

if sys.version_info >= (3, 14):
    raise RuntimeError(
        "Python 3.14+ is not supported by this project yet. "
        "Use Python 3.10-3.13 and recreate the virtual environment."
    )

from src.vector_store import VectorStore
from src.recommender import Recommender
from config.config import GROQ_API_KEY,MODEL_NAME
from utils.logger import get_logger
from utils.custom_exception import CustomException

logger = get_logger(__name__)

class Pipeline:
    def __init__(self):
        try:
            logger.info("Initializing pipeline...")
            vector_store = VectorStore(csv_file="")
            retriever = vector_store.load_vector_store().as_retriever()
            self.recommender = Recommender(retriever, GROQ_API_KEY, MODEL_NAME)
            logger.info("Pipeline initialized successfully.")
        except Exception as e:
            logger.error(f"Error initializing pipeline: {e}")
            raise CustomException(f"Error initializing pipeline: {e}")

    def run(self, query:str)->str:
        try:
            logger.info(f"Running pipeline with query: {query}")

            # Generate recommendations based on retrieved documents
            recommendations = self.recommender.recommend(query)
            logger.info(f"Generated recommendations successfully.")
            
            return recommendations
        except Exception as e:
            logger.error(f"Error running pipeline: {e}")
            raise CustomException(f"Error running pipeline: {e}")

    def recommend(self, query: str) -> str:
        return self.run(query)