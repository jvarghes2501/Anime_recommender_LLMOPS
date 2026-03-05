from langchain_classic.chains import RetrievalQA
from langchain_groq import ChatGroq
from src.prompt_template import get_anime_prompt

class Recommender:
    def __init__(self, retriever, api_key:str, model_name:str):
        self.prompt_template = get_anime_prompt()
        self.model = ChatGroq(api_key=api_key, model_name=model_name, temperature=0)
        self.qa_chain = RetrievalQA.from_chain_type(
            llm=self.model,
            chain_type = "stuff",
            retriever=retriever,
            return_source_documents=True,
            chain_type_kwargs={"prompt": self.prompt_template}
        )

    def recommend(self, question:str):
        response = self.qa_chain({"query": question})
        return response['result']