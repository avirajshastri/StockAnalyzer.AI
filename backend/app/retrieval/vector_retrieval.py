import os
from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from langchain_classic.retrievers.parent_document_retriever import ParentDocumentRetriever
from langchain_classic.load import loads,dumps
from langchain_classic.storage import LocalFileStore,EncoderBackedStore
from qdrant_client import QdrantClient,models
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path

load_dotenv()
key = os.getenv("OPENAI_KEY")
qdrant_port = os.getenv("QDRANT_PORT")
qdrant_collection = os.getenv("QDRANT_COLLECTION")
redis_port = os.getenv("REDIS_PORT")
print(">>> vector_retrieval.py imported")
#PREPARE STORAGE (Text)
def value_serializer(value: float) -> bytes: return dumps(value).encode("utf-8")
def value_deserializer(serialized: bytes) -> float: return loads(serialized.decode("utf-8"))

fs = LocalFileStore(Path(__file__).parent.parent.parent/ "data"/ "parent_doc")
docstore = EncoderBackedStore(
    store=fs,
    key_encoder=lambda x: x,
    value_serializer=value_serializer,
    value_deserializer=value_deserializer,
)

#connect to qdrant
client = QdrantClient(url=f"http://localhost:{qdrant_port}")

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-large",
    api_key=key,
)

_vectorstore = None
_retriever = None

def _init_qdrant():
    global _vectorstore, _retriever

    if _retriever is not None:
        return

    vectorstore = QdrantVectorStore(
        client=client,
        collection_name=qdrant_collection,
        embedding=embeddings,
    )

    child_splitter = RecursiveCharacterTextSplitter(
        chunk_size=200,
        chunk_overlap=20
    )

    _vectorstore = vectorstore
    _retriever = ParentDocumentRetriever(
        vectorstore=vectorstore,
        docstore=docstore,
        child_splitter=child_splitter,
    )

# print("PDF RAG Ready (Type 'exit' to quit)")
# while True:
#     query = input("> ")

#     if query.lower() == "exit": break

#     results = retriever.invoke(query)

#     if results:
#         print(f"Result Type: {type(results[0])}")
#         print(f"\nAnswer Context Preview:\n{results[0].page_content[:500]}")
#         print(f"\n(Source: {results[0].metadata})")
#     else:
#         print("No relevant info found.")


def getContextfromQdrant(query:str):
    """This returns the context from qdrantDB, connection is made only once"""
    print(">>> getContextfromQdrant called")
    if _retriever is None:
        _init_qdrant()
    results = []

    try:
        results = _retriever.invoke(query)
    except Exception:
        return results

    return results