"""Load, split and embed game requirement documents into a Chroma vector store."""
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

from langchain_chroma import Chroma
from langchain_community.document_loaders import DirectoryLoader, TextLoader
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "docs"
CHROMA_DIR = Path(__file__).resolve().parent.parent / ".chroma"


def load_documents():
    if not DATA_DIR.exists() or not any(DATA_DIR.iterdir()):
        raise RuntimeError(
            f"No documents found in {DATA_DIR}. "
            "Add game requirement files (.txt/.md/.pdf) there first."
        )
    loader = DirectoryLoader(
        str(DATA_DIR),
        glob="**/*.txt",
        loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
        recursive=True,
    )
    md_loader = DirectoryLoader(
        str(DATA_DIR), glob="**/*.md", loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"}, recursive=True,
    )
    docs = loader.load() + md_loader.load()
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=150)
    return splitter.split_documents(docs)


def get_vectorstore() -> Chroma:
    """Return a persistent Chroma store, (re)building the index when needed."""
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    if CHROMA_DIR.exists() and any(CHROMA_DIR.iterdir()):
        return Chroma(persist_directory=str(CHROMA_DIR), embedding_function=embeddings)
    docs = load_documents()
    return Chroma.from_documents(
        docs, embedding=embeddings, persist_directory=str(CHROMA_DIR)
    )
