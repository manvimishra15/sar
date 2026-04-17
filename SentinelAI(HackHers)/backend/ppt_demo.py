# ============================================
# PPT Demo: Read SAR PDF and Show Risk
# ============================================

# We use PyMuPDF to read PDF text
import fitz
import re


# --------------------------------------------
# Function: Read PDF Text
# --------------------------------------------
def read_pdf(file_path):

    text = ""

    # Open PDF
    doc = fitz.open(file_path)

    # Read each page
    for page in doc:
        text += page.get_text()

    doc.close()

    return text


# --------------------------------------------
# Function: Extract Important Values
# --------------------------------------------
def extract_info(text):

    """
    This function finds:
    - Risk Score
    - Intent
    - Typology
    from SAR PDF text
    """

    def find(pattern):

        match = re.search(pattern, text)

        if match:
            return match.group(1).strip()
        else:
            return "Not Found"


    # Find values using regex
    risk = find(r"Overall Risk Score\s*:\s*(\d+)")
    intent = find(r"Intent Classification\s*:\s*(.*)")
    typology = find(r"Fraud Typology\s*:\s*(.*)")

    return risk, intent, typology


# --------------------------------------------
# MAIN PROGRAM
# --------------------------------------------
if __name__ == "__main__":

    # Your SAR PDF file
    # same folder me hona chahiye
    pdf_file = "sar/final_sar.pdf"

    print("📄 Reading PDF...")

    text = read_pdf(pdf_file)

    print("📊 Extracting Risk Info...")

    risk, intent, typology = extract_info(text)

    print("\n==============================")
    print("   AML ANALYSIS RESULT")
    print("==============================\n")

    print("Risk Score  :", risk + "/100")
    print("Intent      :", intent)
    print("Typology    :", typology)

    print("\n==============================")
    print("Demo Ready for PPT 😎")
    print("==============================")
