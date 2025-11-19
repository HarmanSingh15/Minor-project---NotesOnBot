import time
import re
import os 
import json
from urllib.parse import urljoin, urlparse
import requests
from bs4 import BeautifulSoup
import trafilatura

BASE = "https://syllabusx.live"
HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; BTechNotesBot/1.0)"}
DELAY = 1.2

def safe_get(url, session):
    try:
        r = session.get(url, headers = HEADERS, timeout = 15)
        r.raise_for_status()
        return r
    except Exception as e:
        print(f"[ERROR] could not fetch {url}: {e}")
        return None
    
def extract_text(html):
    text = trafilatura.extract(html)
    if text and len(text.strip()) > 50:
        return text
    soup = BeautifulSoup(html, "html.parser")
    paras = [p.get_text(strip = True) for p in soup.find_all('p')]
    return "\n\n".join(paras)

def slugify(url):
    p =urlparse(url)
    val = p.path.strip("/").replace("/", "_")
    return val if val else "index"
    
def scrape_all(output_dir = "data"):
    os.makedirs(outdir, exist_ok=True)
    r = safe_get(BASE)
    if not r:
        return
    
    soup = BeautifulSoup(r.text, "html.parser")
    candidate = set()

    for a in soup.find_all('a', href = True):
        u = urljoin(BASE, a['href'])
        if any(k in u.lower() for k in ["btech", "1st", "2nd", "3rd", "4th", "semester", "branch"]):
            candidate.add(u)

    
    print(f"[INFO] Found {len(candidate)} candidates year/branch pages")


    
    subjects = set()
    for link in list(candidate):
        time.sleep(DELAY)
        r = safe_get(link)
        if not r:
            continue

        soup = BeautifulSoup(r.text, 'html.parser')
        for a in soup.find_all("a", href = True):
            sub = urljoin(link, a['href'])
            if any(k in sub.lower() for k in ["notes", "syllabus", "subject", "unit", "module"]):
                subjects.add(sub)

    subjects = sorted(subjects)
    print(f"[INFO] Total subject Pages: {len(subjects)}")

    for url in subjects:
        time.sleep(DELAY)
        r = safe_get(url)
        if not r:
            continue
        html = r.text
        text = extract_text(html)
        slug = slugify(url)
        
        path = urlparse(url).path.lower()
        year = "unknown"
        branch = "unknown"
        for y in ["1st", "2nd", "3rd", "4th", "first", "second", "third", "fourth", "semester-1", "semester-2", "sem-1", "sem-2"]:
            if y in path:
                year = y
                break
        for b in ["cse", "it", "ai-ml", "aiml", "ai", "ece","mech", "civil"]:
            if b in path:
                branch = b
                break

        outdir = os.path.join(output_dir, f"{year}_{branch}_{slug}")
        os.makedirs(outdir, exist_ok=True)    


        with open(os.path.join(outdir, "page.html"), "w", encoding="utf-8") as f:
            f.write(html)         
        with open(os.path.join(outdir, "text.txt"), "w", encoding="utf-8") as f:
            f.write(text)
        meta = {"url": url, "year": year, "branch": branch}             
        with open(os.path.join(outdir, "meta.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, indent=2)

        print(f"[SAVED] {url} -> {outdir}")

if __name__ == "__main__":
    scrape_all()             
