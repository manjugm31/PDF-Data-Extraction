
import fitz
import re


# 1. Extract all text from PDF
def extract_pdf_text(pdf_path):

    document = fitz.open(pdf_path)

    full_text = ""

    for page in document:
        full_text += page.get_text("text") + "\n"

    document.close()

    return full_text


# 2. Extract individual fields using regex
def get_field(pattern, text):

    match = re.search(pattern, text, re.IGNORECASE)

    if match:
        return match.group(1).strip()

    return ""


# 3. Extract customer information
def extract_customer_data(text):

    data = {
        "customer_name": get_field(
            r"Customer Name\s*:\s*(.+)", text
        ),

        "policy_number": get_field(
            r"Policy Number\s*:\s*([A-Z0-9]+)", text
        ),

        "date_of_birth": get_field(
            r"Date of Birth\s*:\s*([\d-]+)", text
        ),

        "email": get_field(
            r"Email\s*:\s*([\w.+-]+@[\w.-]+\.\w+)", text
        ),

        "phone": get_field(
            r"Phone\s*:\s*(.+)", text
        ),

        "address": get_field(
            r"Address\s*:\s*(.+)", text
        ),

        "premium": get_field(
            r"Premium\s*:\s*(?:Rs\.?|INR|₹)?\s*([\d,.]+)", text
        )
    }

    if data["premium"]:
        data["premium"] = data["premium"].replace(",", "")

    return data
