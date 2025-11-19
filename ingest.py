import os, re 
from langchain.schema import Document
from langchain.vectorstores import Chroma
from langchain_google_genai import GoogleGenerativeAIEmbeddings

def infer_meta_from_path(path):
    lower = path.lower()
    meta = {"branch": "unknown", "year": "unknown"}
    for b in ["cse", "it", "ai-ml", "aiml", "ai", "ece", "mech", "civil"]:
        if re.search(rf"\b{re.escape(b)}\b", lower):
            meta["branch"] = b
            break
    for y in ["1st", "2nd", "3rd", "4th", "first", "second", "third","fourth"]:
        if y in lower:
            meta["year"] = y 
            break

    m = re.search(r"(semester|sem)[-_]?(\d)", lower)
    if m:
        meta["year"] = f"{m.group(2)}th"
    return meta

def ingest_documents_from_text_files(data_root="data", collection_name="btech_notes"):
    docs = []
    for root , _, files in os.walk(data_root):
        for f in files:
            if f == "text.txt":
                path = os.path.join(root, f)
                with open(path, 'r', encoding='utf-8') as fh:
                    content = fh.read().strip()

                if not content :
                    continue
                meta = infer_meta_from_path(path)
                meta["source"] = path
                docs.append(Document(page_content=content, metadata= meta))    

    if not docs:
        print("[WARN] No document found in data/")
        return None
    
    embeddings = GoogleGenerativeAIEmbeddings(model = "models/text-embeddings-004")

    db = Chroma.from_documents(docs, embedding=embeddings, collection_name= collection_name)
    print(f"[INFO] Ingested {len(docs)} documents into Chroma collection '{collection_name}'.")
    return db

                
