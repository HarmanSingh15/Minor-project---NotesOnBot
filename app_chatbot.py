import os 
import gradio as gr
from ingest import ingest_documents_from_text_files
from qa_chain import build_conversational_chain
from pdf_gen import wrap_notes_as_html, html_to_pdf
from generate_utils import build_rag_chain_with_retriever
from datetime import datetime

_db = None
_chain = None
_current_filters = {}

def ensure_db_chain(branch = None, year= None):
    global _db, _chain, _current_filters
    if _db is None:
        _db = ingest_documents_from_text_files()
    if _db is None:
        return False , "no data found in data/".strip()    
    metadata_filter = {}
    if branch:
        metadata_filter['branch'] = branch.lower()
    if year:
        metadata_filter['year'] = year.lower()
    retriever = _db.as_retriever(search_kwargs={'k': 6, 'filter': metadata_filter})
    _chain = build_rag_chain_with_retriever(retriever)
    _current_filters = metadata_filter
    return True, 'Ready with filters: ' + str(metadata_filter)




def chat_action(user_message, history, branch, year):
    ok, msg = ensure_db_chain(branch=branch, year=year)
    if not ok:
        history.append(['System', msg])
        return history, msg


    hist_text = '\n'.join([f'User: {u}\nAssistant: {a}' for u, a in history])
    res = _chain.invoke({'question': user_message, 'chat_history': hist_text})
    answer = res.content if hasattr(res, 'content') else str(res)
    history.append([user_message, answer])
    return history, ''




def pdf_last(history):
    if not history:
        return 'No conversation yet.'
    last = history[-1][1]
    title = f'Notes_{datetime.now().strftime("%Y%m%d_%H%M%S")} '
    html = wrap_notes_as_html(title, last)
    out = f'chat_output/{title.strip().replace(" ", "_")}.pdf'
    html_to_pdf(html, out)
    return out




def clear_chat():
    return []


with gr.Blocks() as demo:
    gr.Markdown('# Conversational B.Tech Notes Chatbot (Filtered by Branch & Year)')
    with gr.Row():
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(label='Notes Assistant', height=520)
            user_input = gr.Textbox(placeholder='Ask about a topic or request notes...', show_label=False)
            with gr.Row():
                send = gr.Button('Send')
                pdf = gr.Button('Generate PDF of last reply')
                clear = gr.Button('Clear')
            sources = gr.Textbox(label='(Source metadata shown in ingestion results)', lines=3)
        with gr.Column(scale=1):
            branch = gr.Dropdown(choices=['cse','it','ai-ml','ece','mech','civil','unknown'], value='cse', label='Branch')
            year = gr.Dropdown(choices=['1st','2nd','3rd','4th','unknown'], value='3rd', label='Year')
            ingest_btn = gr.Button('Ingest / Refresh DB')
            ingest_status = gr.Textbox(label='Ingest status')


    state = gr.State([])


    def on_send(inp, hist, br, yr):
        if not inp or not inp.strip():
            return hist, 'Please enter a question.'
        new_hist, src = chat_action(inp, hist, br, yr)
        return new_hist, src


    send.click(on_send, inputs=[user_input, state, branch, year], outputs=[state, sources])
    user_input.submit(on_send, inputs=[user_input, state, branch, year], outputs=[state, sources])


    pdf.click(lambda h: pdf_last(h), inputs=[state], outputs=[ingest_status])
    ingest_btn.click(lambda: ingest_documents_from_text_files(), outputs=[ingest_status])
    clear.click(lambda: [], outputs=[state, chatbot, sources])


if __name__ == '__main__':
    demo.launch()
