
import os
import math
import secrets
import sqlite3

from datetime import timedelta

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify
)

from fraud_model import detect_fraud, get_model_metrics

from database import (
    create_table,
    save_transaction,
    get_transactions,
    get_transaction,
    get_fraud_alerts,
    update_investigation
)

from auth import (
    auth,
    login_required,
    csrf_token,
    validate_csrf
)

from bulk_analysis import bulk


# APPLICATION CONFIGURATION

app = Flask(__name__)

app.secret_key = os.environ.get(
    "SECRET_KEY",
    secrets.token_hex(32)
)

app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    PERMANENT_SESSION_LIFETIME=timedelta(minutes=30)
)

app.register_blueprint(auth)
app.register_blueprint(bulk)

app.jinja_env.globals["csrf_token"] = csrf_token

create_table()


# FRAUD EXPLANATIONS

def generate_explanation(amount, frequency, new_recipient, risk):

    indicators = []

    if amount >= 30000:
        indicators.append(
            f"Large transaction amount detected: KSh {amount:,.2f}."
        )
    else:
        indicators.append(
            "Transaction amount is below KSh 30,000."
        )

    if frequency >= 5:
        indicators.append(
            f"Frequent transaction activity detected: {frequency} transactions."
        )
    else:
        indicators.append(
            "Transaction frequency is below 5."
        )

    if new_recipient == 1:
        indicators.append(
            "The transaction involves a new recipient."
        )
    else:
        indicators.append(
            "The transaction involves an existing recipient."
        )

    if risk == "High Risk":

        recommendation = (
            "Flag this transaction for immediate manual investigation. "
            "Verify the sender, recipient and transaction activity."
        )

    elif risk == "Suspicious":

        recommendation = (
            "Perform additional security verification and review "
            "recent transaction activity before approval."
        )

    else:

        recommendation = (
            "The transaction has been classified as low risk. "
            "Continue with normal security checks and monitoring."
        )

    return indicators, recommendation


# DASHBOARD STATISTICS

def calculate_statistics(transactions):

    total = len(transactions)

    normal = sum(
        1 for t in transactions
        if t["risk"] == "Normal"
    )

    suspicious = sum(
        1 for t in transactions
        if t["risk"] == "Suspicious"
    )

    high_risk = sum(
        1 for t in transactions
        if t["risk"] == "High Risk"
    )

    flagged = [
        t for t in transactions
        if t["risk"] in ("Suspicious", "High Risk")
    ]

    total_amount = sum(
        float(t["amount"])
        for t in transactions
    )

    high_risk_amount = sum(
        float(t["amount"])
        for t in transactions
        if t["risk"] == "High Risk"
    )

    suspicious_amount = sum(
        float(t["amount"])
        for t in transactions
        if t["risk"] == "Suspicious"
    )

    pending = sum(
        1 for t in flagged
        if t["investigation_status"] == "Pending"
    )

    investigating = sum(
        1 for t in flagged
        if t["investigation_status"] == "Under Investigation"
    )

    resolved = sum(
        1 for t in flagged
        if t["investigation_status"] == "Resolved"
    )

    false_positives = sum(
        1 for t in flagged
        if t["investigation_status"] == "False Positive"
    )

    if total > 0:

        normal_percent = round(normal / total * 100, 1)

        suspicious_percent = round(
            suspicious / total * 100, 1
        )

        high_risk_percent = round(
            high_risk / total * 100, 1
        )

        flagged_percent = round(
            (suspicious + high_risk) / total * 100, 1
        )

    else:

        normal_percent = 0
        suspicious_percent = 0
        high_risk_percent = 0
        flagged_percent = 0

    return {
        "total_transactions": total,
        "normal_transactions": normal,
        "suspicious_transactions": suspicious,
        "high_risk_transactions": high_risk,
        "flagged_transactions": suspicious + high_risk,
        "total_transaction_value": round(total_amount, 2),
        "high_risk_transaction_value": round(high_risk_amount, 2),
        "suspicious_transaction_value": round(suspicious_amount, 2),
        "normal_percent": normal_percent,
        "suspicious_percent": suspicious_percent,
        "high_risk_percent": high_risk_percent,
        "flagged_percent": flagged_percent,
        "pending_investigations": pending,
        "active_investigations": investigating,
        "resolved_investigations": resolved,
        "false_positives": false_positives
    }


# PROTECTED DASHBOARD

@app.route("/")
@login_required
def dashboard():

    transactions = get_transactions()

    stats = calculate_statistics(transactions)

    alerts = [
        t for t in transactions
        if t["risk"] in ("Suspicious", "High Risk")
    ]

    return render_template(
        "index.html",

        transactions=transactions,
        alerts=alerts,

        total=stats["total_transactions"],
        normal=stats["normal_transactions"],
        suspicious=stats["suspicious_transactions"],
        high_risk=stats["high_risk_transactions"],

        normal_percent=stats["normal_percent"],
        suspicious_percent=stats["suspicious_percent"],
        high_risk_percent=stats["high_risk_percent"],

        total_amount=stats["total_transaction_value"],
        high_risk_amount=stats["high_risk_transaction_value"],
        flagged_percent=stats["flagged_percent"],

        pending=stats["pending_investigations"],
        investigating=stats["active_investigations"],
        resolved=stats["resolved_investigations"],
        false_positives=stats["false_positives"],

        stats=stats,

        model_metrics=get_model_metrics()
    )


# TRANSACTION ANALYSIS

@app.route("/analyze", methods=["POST"])
@login_required
def analyze():

    validate_csrf()

    try:

        amount = float(request.form["amount"])

        frequency = int(request.form["frequency"])

        new_recipient = int(request.form["new_recipient"])

        if not math.isfinite(amount) or amount <= 0:

            flash(
                "Please enter a valid positive transaction amount.",
                "error"
            )

            return redirect(
                url_for("dashboard", _anchor="analysis")
            )

        if frequency < 1:

            flash(
                "Transaction frequency must be at least 1.",
                "error"
            )

            return redirect(
                url_for("dashboard", _anchor="analysis")
            )

        if new_recipient not in (0, 1):

            flash(
                "Please select a valid recipient type.",
                "error"
            )

            return redirect(
                url_for("dashboard", _anchor="analysis")
            )

        result = detect_fraud(
            amount,
            frequency,
            new_recipient
        )

        probability = float(result["fraud_probability"])

        risk = result["risk"]

        indicators, recommendation = generate_explanation(
            amount,
            frequency,
            new_recipient,
            risk
        )

        save_transaction(
            amount,
            frequency,
            new_recipient,
            probability,
            risk
        )

        analysis_result = {
            "risk": risk,
            "probability": round(probability, 2),
            "amount": amount,
            "frequency": frequency,

            "recipient": (
                "New Recipient"
                if new_recipient == 1
                else "Existing Recipient"
            ),

            "indicators": indicators,

            "recommendation": recommendation
        }

        flash(analysis_result, "analysis_result")

        return redirect(
            url_for("dashboard", _anchor="analysis-result")
        )

    except (ValueError, KeyError):

        flash(
            "Please enter valid transaction details.",
            "error"
        )

    except sqlite3.Error:

        app.logger.exception("Database error")

        flash(
            "Unable to save the transaction.",
            "error"
        )

    except Exception:

        app.logger.exception("Transaction analysis error")

        flash(
            "An unexpected error occurred. Please try again.",
            "error"
        )

    return redirect(
        url_for("dashboard", _anchor="analysis")
    )


# UPDATE FRAUD INVESTIGATION

@app.route("/investigate/<int:transaction_id>", methods=["POST"])
@login_required
def investigate(transaction_id):

    validate_csrf()

    status = request.form.get(
        "investigation_status", ""
    ).strip()

    notes = request.form.get(
        "investigation_notes", ""
    ).strip()

    allowed_statuses = [
        "Pending",
        "Under Investigation",
        "Resolved",
        "False Positive"
    ]

    if status not in allowed_statuses:

        flash("Invalid investigation status.", "error")

        return redirect(
            url_for("dashboard", _anchor="alerts")
        )

    if len(notes) > 2000:

        flash(
            "Investigation notes cannot exceed 2000 characters.",
            "error"
        )

        return redirect(
            url_for("dashboard", _anchor="alerts")
        )

    if status in ("Resolved", "False Positive") and not notes:

        flash(
            "Please provide investigation notes before closing this alert.",
            "error"
        )

        return redirect(
            url_for("dashboard", _anchor="alerts")
        )

    try:

        transaction = get_transaction(transaction_id)

        if transaction is None:

            flash("Transaction not found.", "error")

        elif transaction["risk"] not in (
            "Suspicious",
            "High Risk"
        ):

            flash(
                "This transaction does not require investigation.",
                "error"
            )

        else:

            updated = update_investigation(
                transaction_id,
                status,
                notes
            )

            if updated:

                flash(
                    f"Investigation for transaction #{transaction_id} "
                    f"updated successfully.",
                    "success"
                )

            else:

                flash(
                    "Unable to update investigation.",
                    "error"
                )

    except sqlite3.Error:

        app.logger.exception("Investigation update error")

        flash(
            "A database error occurred. Please try again.",
            "error"
        )

    return redirect(
        url_for("dashboard", _anchor="alerts")
    )


# STATISTICS API

@app.route("/api/statistics", methods=["GET"])
@login_required
def api_statistics():

    try:

        transactions = get_transactions()

        statistics = calculate_statistics(transactions)

        return jsonify(statistics), 200

    except sqlite3.Error:

        return jsonify({
            "error": "Unable to retrieve statistics."
        }), 500


# MODEL PERFORMANCE API

@app.route("/api/model-performance", methods=["GET"])
@login_required
def api_model_performance():

    return jsonify(get_model_metrics()), 200


# TRANSACTIONS API

@app.route("/api/transactions", methods=["GET"])
@login_required
def api_transactions():

    try:

        transactions = get_transactions()

        return jsonify([
            dict(transaction)
            for transaction in transactions
        ]), 200

    except sqlite3.Error:

        return jsonify({
            "error": "Unable to retrieve transactions."
        }), 500


# FRAUD ALERTS API

@app.route("/api/alerts", methods=["GET"])
@login_required
def api_alerts():

    try:

        alerts = get_fraud_alerts()

        return jsonify([
            dict(alert)
            for alert in alerts
        ]), 200

    except sqlite3.Error:

        return jsonify({
            "error": "Unable to retrieve fraud alerts."
        }), 500


# INVESTIGATION STATISTICS API

@app.route("/api/investigations", methods=["GET"])
@login_required
def api_investigations():

    try:

        transactions = get_transactions()

        stats = calculate_statistics(transactions)

        return jsonify({
            "pending": stats["pending_investigations"],
            "under_investigation": stats["active_investigations"],
            "resolved": stats["resolved_investigations"],
            "false_positives": stats["false_positives"],
            "total_alerts": stats["flagged_transactions"]
        }), 200

    except sqlite3.Error:

        return jsonify({
            "error": "Unable to retrieve investigations."
        }), 500


# SYSTEM HEALTH API

@app.route("/api/health", methods=["GET"])
@login_required
def api_health():

    try:

        get_transactions()

        return jsonify({
            "system": "FraudGuard",
            "status": "operational",
            "database": "connected",
            "version": "1.0"
        }), 200

    except sqlite3.Error:

        return jsonify({
            "system": "FraudGuard",
            "status": "unavailable",
            "database": "connection error"
        }), 503


# START APPLICATION

if __name__ == "__main__":

    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False
    )
