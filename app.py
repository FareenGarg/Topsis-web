from flask import Flask, render_template, request
import os
import re
import smtplib
from email.message import EmailMessage
from topsis_logic import run_topsis

app = Flask(__name__)
UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

EMAIL_REGEX = r'^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w+$'

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/submit", methods=["POST"])
def submit():
    file = request.files["file"]
    weights = request.form["weights"]
    impacts = request.form["impacts"]
    email = request.form["email"]

    # Validate email
    if not re.match(EMAIL_REGEX, email):
        return "Invalid Email Format"

    weights = weights.split(",")
    impacts = impacts.split(",")

    if len(weights) != len(impacts):
        return "Number of weights must equal number of impacts"

    for i in impacts:
        if i not in ["+", "-"]:
            return "Impacts must be + or -"

    file_path = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)
    file.save(file_path)

    output_file = os.path.join(app.config["UPLOAD_FOLDER"], "result.csv")

    run_topsis(file_path, weights, impacts, output_file)

    send_email(email, output_file)

    return "Result sent to your email successfully!"


def send_email(receiver_email, file_path):
    sender_email = "fareengarg13092005@gmail.com"
    sender_password = "joynbmxqcqnakhvs"

    msg = EmailMessage()
    msg["Subject"] = "TOPSIS Result"
    msg["From"] = sender_email
    msg["To"] = receiver_email
    msg.set_content("Please find attached TOPSIS result file.")

    with open(file_path, "rb") as f:
        file_data = f.read()
        msg.add_attachment(file_data, maintype="application", subtype="csv", filename="result.csv")

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender_email, sender_password)
        server.send_message(msg)


if __name__ == "__main__":
    app.run(debug=True)
