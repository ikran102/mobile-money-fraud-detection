
import csv
import io
import math

from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from auth import login_required, validate_csrf
from fraud_model import detect_fraud
from database import database_connection, generate_reference


bulk = Blueprint("bulk", __name__)

MAX_FILE_SIZE = 1024 * 1024
MAX_TRANSACTIONS = 500

REQUIRED_COLUMNS = {
    "amount",
    "frequency",
    "new_recipient"
}


@bulk.route("/bulk-analyze", methods=["POST"])
@login_required
def bulk_analyze():

    validate_csrf()

    uploaded_file = request.files.get("csv_file")

    if not uploaded_file or not uploaded_file.filename:

        flash("Please select a CSV file.", "error")

        return redirect(
            url_for("dashboard", _anchor="bulk-analysis")
        )

    if not uploaded_file.filename.lower().endswith(".csv"):

        flash("Only CSV files are supported.", "error")

        return redirect(
            url_for("dashboard", _anchor="bulk-analysis")
        )

    try:

        # READ AND VALIDATE FILE SIZE

        file_content = uploaded_file.read(MAX_FILE_SIZE + 1)

        if len(file_content) > MAX_FILE_SIZE:

            raise ValueError(
                "The CSV file must not exceed 1 MB."
            )

        decoded_content = file_content.decode("utf-8-sig")

        csv_stream = io.StringIO(decoded_content, newline="")

        reader = csv.DictReader(csv_stream, strict=True)


        # VALIDATE COLUMN HEADINGS

        if not reader.fieldnames:

            raise ValueError("The CSV file is empty.")

        if (
            len(reader.fieldnames) != 3
            or set(reader.fieldnames) != REQUIRED_COLUMNS
        ):

            raise ValueError(
                "CSV columns must be amount, frequency "
                "and new_recipient."
            )


        # VALIDATE TRANSACTIONS

        validated_transactions = []

        for row_number, row in enumerate(reader, start=2):

            if len(validated_transactions) >= MAX_TRANSACTIONS:

                raise ValueError(
                    "A maximum of 500 transactions "
                    "is allowed per upload."
                )

            try:

                if None in row or any(
                    value is None for value in row.values()
                ):

                    raise ValueError("Invalid number of columns.")

                amount = float(row["amount"])

                frequency = int(row["frequency"])

                new_recipient = int(row["new_recipient"])

                if not math.isfinite(amount) or amount <= 0:

                    raise ValueError(
                        "Amount must be a valid positive number."
                    )

                if frequency < 1:

                    raise ValueError(
                        "Frequency must be at least 1."
                    )

                if new_recipient not in (0, 1):

                    raise ValueError(
                        "New recipient must be 0 or 1."
                    )

                validated_transactions.append(
                    (amount, frequency, new_recipient)
                )

            except (ValueError, TypeError, KeyError) as error:

                raise ValueError(
                    f"Invalid transaction in row {row_number}: "
                    f"{error}"
                ) from error


        if not validated_transactions:

            raise ValueError(
                "The CSV file contains no transactions."
            )


        # MACHINE LEARNING ANALYSIS

        results = []

        risk_counts = {
            "Normal": 0,
            "Suspicious": 0,
            "High Risk": 0
        }

        for amount, frequency, new_recipient in validated_transactions:

            prediction = detect_fraud(
                amount,
                frequency,
                new_recipient
            )

            probability = float(
                prediction["fraud_probability"]
            )

            risk = prediction["risk"]

            if risk not in risk_counts:

                raise RuntimeError("Unexpected risk classification.")

            investigation_status = (
                "Not Required"
                if risk == "Normal"
                else "Pending"
            )

            results.append(
                (
                    generate_reference(),
                    amount,
                    frequency,
                    new_recipient,
                    probability,
                    risk,
                    investigation_status
                )
            )

            risk_counts[risk] += 1


        # SAVE ALL TRANSACTIONS TO DATABASE

        with database_connection() as connection:

            connection.executemany(
                """
                INSERT INTO transactions (
                    transaction_ref,
                    amount,
                    frequency,
                    new_recipient,
                    fraud_probability,
                    risk,
                    investigation_status
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                results
            )


        # SUCCESS MESSAGE

        flash(
            f"Bulk analysis completed successfully. "
            f"{len(results)} transactions analysed. "
            f"Normal: {risk_counts['Normal']} | "
            f"Suspicious: {risk_counts['Suspicious']} | "
            f"High Risk: {risk_counts['High Risk']}.",
            "success"
        )


    except UnicodeDecodeError:

        flash(
            "Invalid file encoding. "
            "Please upload a UTF-8 CSV file.",
            "error"
        )

    except csv.Error:

        flash(
            "The CSV file is incorrectly formatted.",
            "error"
        )

    except ValueError as error:

        flash(str(error), "error")

    except Exception:

        current_app.logger.exception(
            "Bulk transaction analysis failed."
        )

        flash(
            "Bulk analysis failed. "
            "No transactions from this upload were saved.",
            "error"
        )


    return redirect(
        url_for("dashboard", _anchor="bulk-analysis")
    )


# DOWNLOAD SAMPLE CSV TEMPLATE

@bulk.route("/bulk-template", methods=["GET"])
@login_required
def download_template():

    csv_content = (
        "amount,frequency,new_recipient\n"
        "500,1,0\n"
        "2500,2,0\n"
        "15000,5,1\n"
        "45000,7,1\n"
        "90000,10,1\n"
    )

    return current_app.response_class(
        csv_content,
        mimetype="text/csv",
        headers={
            "Content-Disposition":
                "attachment; filename=fraudguard_template.csv"
        }
    )
