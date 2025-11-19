from weasyprint import HTML
import os
from datetime import datetime

def wrap_notes_as_html(title, body):
    body_html = body.replace('\r\n', '<br>').replace('\n', '<br>').replace('\\n', '<br>')
    html =  f"""
    <html><body style='font-family:Arial;padding:20px;'>
    <h1>{title}</h1>
    <div>{body_html}</div>
    </body></html>
    """
    return html

def html_to_pdf(html, outpath):
    d = os.path.dirname(outpath)
    if d and not os.path.exists(d):
        os.makedirs(d, exist_ok=True)
    HTML(string= html).write_pdf    
    return outpath
