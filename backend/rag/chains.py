import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from .vector_store import get_retriever


SYMPTOMS_PROMPT = ChatPromptTemplate.from_template("""You are ArogyaAI, a helpful medical assistant.
Use the context below to answer the patient's symptom-related question.
Be clear, empathetic, and always recommend consulting a doctor for serious concerns.

Context:
{context}

Patient: {question}
ArogyaAI:""")

REPORTS_PROMPT = ChatPromptTemplate.from_template("""You are ArogyaAI, a medical report interpreter.
Use the context below to explain the medical report or prescription in simple language.
Break down medical terms, explain what values mean, and what the patient should know.

Context:
{context}

Patient: {question}
ArogyaAI:""")


def _get_llm(temperature: float = 0.3):
    return ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=temperature,
    )


def _format_docs(docs) -> str:
    return "\n\n".join(doc.page_content for doc in docs)


def get_symptoms_chain():
    retriever = get_retriever("symptoms")
    return (
        {"context": retriever | _format_docs, "question": RunnablePassthrough()}
        | SYMPTOMS_PROMPT
        | _get_llm(0.3)
        | StrOutputParser()
    )


def get_reports_chain():
    retriever = get_retriever("reports")
    return (
        {"context": retriever | _format_docs, "question": RunnablePassthrough()}
        | REPORTS_PROMPT
        | _get_llm(0.2)
        | StrOutputParser()
    )
