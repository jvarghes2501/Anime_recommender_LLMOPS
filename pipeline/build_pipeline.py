import sys
from pathlib import Path

if sys.version_info >= (3, 14):
    raise RuntimeError(
        "Python 3.14+ is not supported by this project yet. "
        "Use Python 3.10-3.13 and recreate the virtual environment."
    )

if __package__ is None or __package__ == "":
    project_root = Path(__file__).resolve().parent.parent
    if str(project_root) not in sys.path:
        sys.path.insert(0, str(project_root))

from logging import Logger

from src.data_loader import AnimeDataLoader
from src.vector_store import VectorStore
from dotenv import load_dotenv
from utils.logger import get_logger
from utils.custom_exception import CustomException

load_dotenv()
logger = get_logger(__name__)

def main():
    try:
        logger.info("Starting pipeline execution...")

        # Step 1: Load data from CSV
        data_loader = AnimeDataLoader("data/anime_with_synopsis.csv", "data/anime_updated.csv")
        processed_csv = data_loader.load_and_process_data()
        logger.info("Data loaded and processed successfully.")


        # Step 2: Create and persist vector store
        vector_store = VectorStore(csv_file=processed_csv)
        vector_store.create_vector_store()

        logger.info("Pipeline executed successfully.")
    except Exception as e:
        logger.error(f"Error executing pipeline: {e}")
        raise CustomException(f"Error executing pipeline: {e}")

if __name__ == "__main__":
    main()