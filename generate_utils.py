import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.runnable import RunnablePassthrough

from pdf_gen import wrap_notes_as_html, html_to_pdf

def build_rag_chain_with_retriever(retriever, model ="gemini-2.0-flash"):
    llm = ChatGoogleGenerativeAI(model=model, temperature = 0.1)
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful B.Tech notes assistant. Use only the provided context to answer. If the context is insufficient, say you don't know, do not hallucinate."),
        ("human", "Question: {question}\n\nChat History:\n{chat_history}\n\nContext:\n{context}\n\nAnswer:")

    ])
    chain = (
        {"context": retriever, "quesion": RunnablePassthrough(), "chat_history": RunnablePassthrough()}
        | prompt
        | llm
    )
    return chain

def generate_for_query_with_filter(db, query, branch =None, year = None, out_dir = "output", model= "gemini-2.0-flash"):
    metadata_filter = {}
    if branch:
        metadata_filter["branch"] = branch.lower()
    if year:
        metadata_filter["year"] = year.lower()

    retriever = db.as_retriever(search_kwargs={"k": 6, "filter": metadata_filter})
    chain = build_rag_chain_with_retriever(retriever, model=model)

    res = chain.invoke({"question": query, "chat_history": ""})
    answer = res.content if hasattr(res, "content") else str(res) 

    os.makedirs(out_dir, exist_ok=True)
    safe = query.replace(' ','_')[:120]
    html = wrap_notes_as_html(query, answer)
    outpath = os.path.join(out_dir, f"{safe}.pdf")
    html_to_pdf(html, outpath)
    return outpath
    