from openai import OpenAI
from langchain_community.document_loaders import PyPDFLoader
import pymupdf4llm
import os
from dotenv import load_dotenv
from pathlib import Path
import re
from langchain_text_splitters import MarkdownHeaderTextSplitter, RecursiveCharacterTextSplitter     
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models
from langchain_openai import OpenAIEmbeddings
from langchain_classic.storage import LocalFileStore,EncoderBackedStore
from langchain_classic.retrievers.parent_document_retriever import ParentDocumentRetriever
from langchain_classic.load import loads,dumps

load_dotenv()
key = os.getenv("OPENAI_KEY")
qdrant_port = os.getenv("QDRANT_PORT")
qdrant_collection = os.getenv("QDRANT_COLLECTION")
redis_port = os.getenv("REDIS_PORT")


# storage
def value_serializer(value: float) -> bytes: return dumps(value).encode("utf-8")
def value_deserializer(serialized: bytes) -> float: return loads(serialized.decode("utf-8"))

fs = LocalFileStore(Path(__file__).parent.parent.parent/ "data"/ "parent_doc")
docstore = EncoderBackedStore(
    store=fs,
    key_encoder=lambda x: x,
    value_serializer=value_serializer,
    value_deserializer=value_deserializer,
)

file_path = Path(__file__).parent.parent.parent / "data" / "stock_industrynorms.pdf"
# loader = PyPDFLoader(file_path=file_path)
# docs = loader.load()

md_text = pymupdf4llm.to_markdown(file_path)

pattern = r"^\s*[\*\-]\s+\*\*(.*?)\*\*"
md_text = re.sub(pattern, r"### \1", md_text, flags=re.MULTILINE)

headers_to_split_on = [
    ("#", "Header 1"),   # Catches Title
    ("##", "Header 2"),  # Catches "Key Ratios to Look at"
]

parent_splitter = MarkdownHeaderTextSplitter(headers_to_split_on=headers_to_split_on)
parent_doc = parent_splitter.split_text(md_text)
child_spliiter = RecursiveCharacterTextSplitter(chunk_size = 200, chunk_overlap= 40)


# print(parent_doc[0].metadata)

client = QdrantClient(url=f"http://localhost:{qdrant_port}")

if not client.collection_exists(qdrant_collection):
    client.create_collection(
        collection_name=qdrant_collection,
        vectors_config=models.VectorParams(size=3072, distance=models.Distance.COSINE),
    )
    print(f"Created Qdrant collection: {qdrant_collection}")

embeddings = OpenAIEmbeddings(
    model="text-embedding-3-large",
    api_key=key,
)


vectorStore = QdrantVectorStore(
    client=client,
    collection_name=qdrant_collection,
    embedding=embeddings,
)

retriver = ParentDocumentRetriever(
    vectorstore=vectorStore,
    docstore=docstore,
    child_splitter=child_spliiter,
    parent_splitter=None,
)


retriver.add_documents(parent_doc)
print("Ingestion Complete")


