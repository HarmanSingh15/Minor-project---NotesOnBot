from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema.runnable import RunnablePassthrough

def build_conversational_chain(db, model = "gemini-2.0-flash"):
    retriever = db.as_retriever(search_kwargs={"k": 6})

    llm = ChatGoogleGenerativeAI(model = model , temperature = 0.1)

    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a helpful B.Tech notes assistant. Use ONLY the context"),
        ("human", "Question: {question}\n\nChat History:\n{chat_history}\n\nContext:\n{context}\n\nAnswer:")
])
    
    chain = (
        {
            "context": retriever,
            "question": RunnablePassthrough(),
            "chat_history": RunnablePassthrough() 
        }
        | prompt
        | llm
    )

    return chain