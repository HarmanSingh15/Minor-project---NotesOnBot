import argparse
from ingest import ingest_documents_from_text_files
from generate_utils import generate_for_query_with_filter
from qa_chain import build_conversational_chain
from pdf_gen import wrap_notes_as_html, html_to_pdf

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--ingest', action = "store_true")
    parser.add_argument('--query', type =str, help='Query/topic to generate notes for')
    parser.add_argument('--branch', type=str, default=None)
    parser.add_argument('--year', type=str, default=None)
    parser.add_argument('--out', type=str, default='output')
    args = parser.parse_args()

    db =None
    if args.ingest:
        db = ingest_documents_from_text_files()
    if args.query:
        if db is None:
            db = ingest_documents_from_text_files()
        if db is None:
            raise SystemExit("No Document found. Run --inghest first or data/ exists.")
        out = generate_for_query_with_filter(db, args.query, branch=args.branch , year= args.year, out_dir=args.out)
        print("Saved PDF:", out)        


if __name__ == "__main__":
    main()