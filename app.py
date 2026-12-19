
import os

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash
)

from werkzeug.utils import secure_filename

from database import (
    create_tables,
    save_application,
    get_application,
    save_service_request,
    get_all_applications,
    get_service_requests
)

from extractor import (
    extract_pdf_text,
    extract_customer_data
)


# 1. Create Flask application
app = Flask(__name__)

app.secret_key = "change-this-secret-key"

# 2. Upload folder configuration
UPLOAD_FOLDER = "uploads"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf"}


# 3. Check uploaded file extension
def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


# 4. Home page
@app.route("/")
def home():
    return render_template("index.html")


# 5. Upload PDF and extract data
@app.route("/upload", methods=["POST"])
def upload_pdf():

    if "pdf_file" not in request.files:
        flash("Please select a PDF file.")
        return redirect(url_for("home"))

    file = request.files["pdf_file"]

    if file.filename == "":
        flash("No file selected.")
        return redirect(url_for("home"))

    if not allowed_file(file.filename):
        flash("Only PDF files are allowed.")
        return redirect(url_for("home"))

    filename = secure_filename(file.filename)

    file_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    file.save(file_path)

    try:
        # Extract PDF text
        text = extract_pdf_text(file_path)

        if not text.strip():
            flash("No selectable text found. This PDF may need OCR.")
            return redirect(url_for("home"))

        # Extract customer fields
        data = extract_customer_data(text)

        # Show editable Form 1
        return render_template(
            "review.html",
            data=data
        )

    except Exception as error:
        flash(f"PDF processing failed: {error}")
        return redirect(url_for("home"))


# 6. Save Form 1 customer data
@app.route("/save", methods=["POST"])
def save_form():

    data = {
        "customer_name": request.form.get("customer_name", "").strip(),
        "policy_number": request.form.get("policy_number", "").strip(),
        "date_of_birth": request.form.get("date_of_birth", "").strip(),
        "email": request.form.get("email", "").strip(),
        "phone": request.form.get("phone", "").strip(),
        "address": request.form.get("address", "").strip(),
        "premium": request.form.get("premium", "").strip()
    }

    if not data["customer_name"] or not data["policy_number"]:
        flash("Customer name and policy number are required.")
        return render_template("review.html", data=data)

    try:
        application_id = save_application(data)

        flash("Customer application saved successfully.")

        return redirect(
            url_for("customer_detail", application_id=application_id)
        )

    except ValueError:
        flash("Please enter a valid premium amount.")
        return render_template("review.html", data=data)

    except Exception:
        flash("Could not save application. Check whether policy number already exists.")
        return render_template("review.html", data=data)


# 7. Display saved customer details
@app.route("/customer/<int:application_id>")
def customer_detail(application_id):

    customer = get_application(application_id)

    if customer is None:
        return "Customer not found", 404

    requests_list = get_service_requests(application_id)

    return render_template(
        "detail.html",
        customer=customer,
        requests_list=requests_list
    )


# 8. Open Form 2 with customer details
@app.route("/form2/<int:application_id>")
def secondary_form(application_id):

    customer = get_application(application_id)

    if customer is None:
        return "Customer not found", 404

    return render_template(
        "secondary_form.html",
        customer=customer
    )


# 9. Save Form 2 information
@app.route("/save-service", methods=["POST"])
def save_service():

    application_id = request.form.get("application_id")
    request_type = request.form.get("request_type", "").strip()
    request_details = request.form.get("request_details", "").strip()

    if not application_id or not request_type:
        flash("Please provide the required information.")
        return redirect(url_for("home"))

    customer = get_application(application_id)

    if customer is None:
        return "Customer not found", 404

    save_service_request(
        application_id,
        request_type,
        request_details
    )

    flash("Form 2 saved successfully.")

    return redirect(
        url_for("customer_detail", application_id=application_id)
    )


# 10. Display all saved applications
@app.route("/applications")
def applications():

    records = get_all_applications()

    return render_template(
        "applications.html",
        records=records
    )


# 11. Create database tables
create_tables()


# 12. Start application
if __name__ == "__main__":
    app.run(debug=True)
