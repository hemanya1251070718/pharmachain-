# app.py — Member 3's Flask Server
# PharmaChain — Blockchain Medicine Tracking System
# Built by: Hemanya (covering Member 3 + Member 5 roles)
# Updated: Added authentication + session-based role protection

from flask import Flask, request, jsonify, send_file, session, redirect
from flask_cors import CORS
import os

from blockchain import Blockchain
from storage import save_blockchain, load_blockchain, get_blockchain_stats
from qr_generator import generate_qr, get_qr_path, qr_exists
from auth import init_db, register_user, login_user, get_user_by_id

# ── App Setup ─────────────────────────────────────────────────
app = Flask(__name__, static_folder='.', static_url_path='')
app.secret_key = 'pharmachain-secret-key-2026'   # needed for sessions
CORS(app, supports_credentials=True)

# Initialise auth DB + blockchain on startup
init_db()
bc = load_blockchain()
print(f"PharmaChain started — {len(bc.chain)} blocks loaded")


# ── ROLE MAP — which role can access which page ───────────────
ROLE_PAGES = {
    'register.html': 'MANUFACTURER',
    'update.html':   'DISTRIBUTOR',
    'verify.html':   'CUSTOMER',
}


# ── HOME — redirects to login if not logged in ────────────────
@app.route('/')
def home():
    # If user has an active session, go to home page
    if session.get('user_id'):
        return app.send_static_file('index.html')
    # Otherwise redirect to login
    return redirect('/login.html')


# ══════════════════════════════════════════════════════════════
#  AUTH ROUTES
# ══════════════════════════════════════════════════════════════

# ── REGISTER NEW USER ─────────────────────────────────────────
@app.route('/api/register-user', methods=['POST'])
def api_register_user():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data received"}), 400

        result = register_user(
            email    = data.get('email', ''),
            username = data.get('username', ''),
            password = data.get('password', ''),
            role     = data.get('role', '')
        )
        status = 200 if result['success'] else 400
        return jsonify(result), status

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── LOGIN ─────────────────────────────────────────────────────
@app.route('/api/login', methods=['POST'])
def api_login():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data received"}), 400

        email    = data.get('email', '')
        password = data.get('password', '')
        role     = data.get('role', '').upper()

        result = login_user(email, password)

        if result['success']:
            # Check role matches what they selected
            if result['role'] != role:
                return jsonify({
                    "success": False,
                    "message": f"This account is registered as {result['role']}, not {role}. Please select the correct role."
                }), 403

            # Store in session
            session['user_id']  = result['user_id']
            session['username'] = result['username']
            session['role']     = result['role']

            return jsonify(result), 200
        else:
            return jsonify(result), 401

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── LOGOUT ────────────────────────────────────────────────────
@app.route('/api/logout', methods=['POST'])
def api_logout():
    session.clear()
    return jsonify({"success": True, "message": "Logged out"}), 200


# ── CHECK SESSION ─────────────────────────────────────────────
@app.route('/api/me', methods=['GET'])
def api_me():
    """
    Called by HTML pages to check if user is logged in with correct role.
    Returns user info if session is valid, 401 if not.
    """
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({"success": False, "message": "Not logged in"}), 401

    user = get_user_by_id(user_id)
    if not user:
        session.clear()
        return jsonify({"success": False, "message": "Session expired"}), 401

    return jsonify({
        "success":  True,
        "user_id":  user['id'],
        "username": user['username'],
        "role":     user['role']
    }), 200


# ══════════════════════════════════════════════════════════════
#  MEDICINE / BLOCKCHAIN ROUTES (unchanged)
# ══════════════════════════════════════════════════════════════

# ── REGISTER MEDICINE ─────────────────────────────────────────
@app.route('/api/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data received"}), 400

        required = ['medicine', 'batch', 'manufacturer']
        for field in required:
            if field not in data or str(data[field]).strip() == '':
                return jsonify({"success": False, "message": f"Missing field: {field}"}), 400

        result = bc.register_medicine(
            name         = data['medicine'],
            batch        = data['batch'],
            mfg_date     = data.get('mfg_date', 'N/A'),
            expiry       = data.get('expiry', 'N/A'),
            manufacturer = data['manufacturer']
        )

        save_blockchain(bc)
        generate_qr(result['medicine_id'])
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── VERIFY MEDICINE ───────────────────────────────────────────
@app.route('/api/verify/<medicine_id>', methods=['GET'])
def verify(medicine_id):
    try:
        if not medicine_id or medicine_id.strip() == '':
            return jsonify({"success": False, "message": "No medicine ID provided"}), 400
        result = bc.verify_medicine(medicine_id)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── EXPIRY CHECK ──────────────────────────────────────────────
@app.route('/api/expiry/<medicine_id>', methods=['GET'])
def check_expiry(medicine_id):
    try:
        result = bc.check_expiry(medicine_id)
        return jsonify({"success": True, "expiry_check": result}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── UPDATE SUPPLY CHAIN ───────────────────────────────────────
@app.route('/api/update', methods=['POST'])
def update():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"success": False, "message": "No data received"}), 400

        required = ['medicine_id', 'stage', 'location', 'handler']
        for field in required:
            if field not in data or str(data[field]).strip() == '':
                return jsonify({"success": False, "message": f"Missing field: {field}"}), 400

        result = bc.update_supply_chain(
            medicine_id = data['medicine_id'],
            stage       = data['stage'],
            location    = data['location'],
            handler     = data['handler']
        )

        if result['success']:
            save_blockchain(bc)
        return jsonify(result), 200

    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── INTEGRITY CHECK ───────────────────────────────────────────
@app.route('/api/integrity', methods=['GET'])
def integrity():
    try:
        is_valid = bc.is_chain_valid()
        return jsonify({
            "success":      True,
            "valid":        is_valid,
            "message":      "Blockchain is VALID and INTACT" if is_valid else "TAMPERING DETECTED",
            "total_blocks": len(bc.chain)
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── SERVE QR CODE IMAGE ───────────────────────────────────────
@app.route('/api/qr/<medicine_id>', methods=['GET'])
def get_qr(medicine_id):
    try:
        if not qr_exists(medicine_id):
            generate_qr(medicine_id)
        path = get_qr_path(medicine_id)
        if path:
            return send_file(path, mimetype='image/png')
        return jsonify({"success": False, "message": "QR not found"}), 404
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── DASHBOARD STATS ───────────────────────────────────────────
@app.route('/api/stats', methods=['GET'])
def stats():
    try:
        data = get_blockchain_stats(bc)
        data['chain_valid'] = bc.is_chain_valid()
        return jsonify({"success": True, "stats": data}), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── FULL CHAIN EXPLORER ───────────────────────────────────────
@app.route('/api/chain', methods=['GET'])
def full_chain():
    try:
        return jsonify({
            "success": True,
            "chain":   bc.to_dict(),
            "length":  len(bc.chain)
        }), 200
    except Exception as e:
        return jsonify({"success": False, "message": str(e)}), 500


# ── SERVE STATIC HTML FILES ───────────────────────────────────
@app.route('/<path:filename>')
def serve_file(filename):
    return app.send_static_file(filename)

# ── START SERVER ──────────────────────────────────────────────
if __name__ == '__main__':
    print("\n" + "="*50)
    print("  PharmaChain Flask Server")
    print("  http://localhost:5000")
    print("="*50 + "\n")
    import os
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, port=port, host='0.0.0.0')