import re 
from langchain.text_splitter import RecursiveCharacterTextSplitter

def clean_text(text):
    return re.sub(r"\n{2,}", "\n\n", text).strip()
    

def make_chunks(text, size=1500, overlap = 200):
    splitter = RecursiveCharacterTextSplitter(chunk_size = size , chunk_overlap = overlap)
    return splitter.split_text(text)