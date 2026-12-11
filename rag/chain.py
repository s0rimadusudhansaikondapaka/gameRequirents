"""LangChain RAG chain over the game requirements vector store."""
from dotenv import load_dotenv

load_dotenv()

from langchain.chains import RetrievalQA
from langchain_openai import ChatOpenAI

from rag.ingest import get_vectorstore

PROMPT_TEMPLATE = (
    "You are a helpful PC game requirements assistant. Answer the question "
    "using ONLY the context below. If the answer is not in the context, say "
    "you don't have that information.\n\n"
    "Context:\n{context}\n\nQuestion: {question}\n\nAnswer:"
)


def build_rag_chain():
    vs = get_vectorstore()
    retriever = vs.as_retriever(search_kwargs={"k": 5})
    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)
    return RetrievalQA.from_chain_type(
        llm=llm,
        retriever=retriever,
        chain_type_kwargs={"prompt": _make_prompt()},
        return_source_documents=True,
    )


def _make_prompt():
    from langchain_core.prompts import PromptTemplate

    return PromptTemplate(
        template=PROMPT_TEMPLATE, input_variables=["context", "question"]
    )


def query_rag(question: str) -> str:
    chain = build_rag_chain()
    result = chain.invoke({"query": question})
    return result.get("result", "")
