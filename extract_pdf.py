"""
Extract text from PDF for analysis.
"""
import PyPDF2
import sys

def extract_pdf_text(pdf_path):
    """Extract all text from PDF."""
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            
            text = []
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text.append(f"\n--- Page {page_num + 1} ---\n")
                text.append(page.extract_text())
            
            return ''.join(text)
    except Exception as e:
        print(f"Error: {e}")
        return None

if __name__ == '__main__':
    pdf_path = 'startup_technical_guide_ai_agents_final (1).pdf'
    
    text = extract_pdf_text(pdf_path)
    if text:
        print(text)
        
        # Also save to file for easier reading
        with open('ai_agent_guide_extracted.txt', 'w', encoding='utf-8') as f:
            f.write(text)
        print("\n\n=== Saved to ai_agent_guide_extracted.txt ===")
