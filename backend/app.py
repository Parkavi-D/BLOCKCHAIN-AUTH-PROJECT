# project/backend/app.py
import os
from flask import Flask, request, render_template, redirect, url_for, jsonify
from web3 import Web3
import qrcode
from datetime import datetime
import json
from werkzeug.utils import secure_filename
from dotenv import load_dotenv
import cv2
import numpy as np

load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MASTER_FOLDER'] = 'uploads/master_templates'
app.config['LIVE_FOLDER'] = 'uploads/live_scans'
app.config['QR_FOLDER'] = 'static/qr_codes'

# Ensure directories exist
for folder in [app.config['MASTER_FOLDER'], app.config['LIVE_FOLDER'], app.config['QR_FOLDER'], app.config['UPLOAD_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# ---------------------- AI/ML Visual Audit Setup (ORB) ----------------------
def calculate_visual_similarity(master_path, live_path):
    try:
        img1 = cv2.imread(master_path, cv2.IMREAD_GRAYSCALE)
        img2 = cv2.imread(live_path, cv2.IMREAD_GRAYSCALE)
        if img1 is None or img2 is None: return 0.0
        orb = cv2.ORB_create(nfeatures=1500)
        kp1, des1 = orb.detectAndCompute(img1, None)
        kp2, des2 = orb.detectAndCompute(img2, None)
        if des1 is None or des2 is None: return 0.0
        bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
        matches = bf.match(des1, des2)
        match_ratio = len(matches) / max(len(kp1), len(kp2))
        return min(match_ratio * 2.5, 1.0)
    except Exception as e:
        print(f"AI Audit Error: {e}")
        return 0.0

# ---------------------- Load Contract ----------------------
w3_connected = False
try:
    with open("blockchain/contract_info.json") as f:
        info = json.load(f)
    ganache = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
    w3 = Web3(Web3.HTTPProvider(ganache))
    contract = w3.eth.contract(address=info["address"], abi=info["abi"])
    ADMIN_WALLET = w3.eth.accounts[0] 
    w3_connected = True
except Exception as e:
    print(f"ERROR: Blockchain connection failed: {e}")

# ---------------------- Helper Functions ----------------------
def save_qr(data, filename):
    path = os.path.join(app.config['QR_FOLDER'], filename)
    img = qrcode.make(data)
    img.save(path)
    return filename

def get_base_url():
    # Use Ngrok URL for mobile testing, otherwise local
    return os.getenv("NGROK_URL") or "http://127.0.0.1:5000"

def get_product_data(pid):
    try:
        p = contract.functions.getProduct(pid).call()
        scans = contract.functions.getMovements(pid).call()
        product = {
            "id": p[0], "name": p[1], "batch_label": p[2], "mfg": p[3], "exp": p[4], 
            "departure": p[5], "nfc": p[6], "manufacturer": p[7],
            "createdOn": datetime.utcfromtimestamp(p[8]).strftime("%Y-%m-%d %H:%M:%S")
        }
        movements = []
        for i in range(len(scans[0])):
            movements.append({
                "role": scans[0][i], "info": scans[1][i], "address": scans[2][i],
                "time": datetime.utcfromtimestamp(scans[3][i]).strftime("%Y-%m-%d %H:%M:%S")
            })
        return product, movements
    except: return None, None

# ---------------------- Routes ----------------------

@app.route("/")
def index():
    return render_template("index.html", w3_connected=w3_connected)

@app.route("/manufacturer/register", methods=["GET", "POST"])
def manufacturer_register():
    if request.method == "POST":
        try:
            name = request.form["orgName"]
            wallet = request.form["wallet"]
            uploaded_file = request.files["doc"]
            
            if not wallet or uploaded_file.filename == '':
                return render_template("error.html", message="Wallet and Document required.")
            
            filename = secure_filename(f"{wallet}_{uploaded_file.filename}")
            uploaded_file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            
            tx = contract.functions.registerManufacturer(name, filename).transact({"from": wallet})
            w3.eth.wait_for_transaction_receipt(tx)
            
            return render_template("success.html", 
                message="Manufacturer Registered!", 
                sub_text="Status: Pending. Your profile is waiting for Admin Approval.")
        except Exception as e:
            return render_template("error.html", message=str(e))
    return render_template("manufacturer_register.html")

@app.route("/admin/approve", methods=["GET", "POST"])
def admin_approve():
    if request.method == "POST":
        try:
            wallet = request.form["wallet"]
            tx = contract.functions.approveManufacturer(wallet).transact({"from": ADMIN_WALLET})
            w3.eth.wait_for_transaction_receipt(tx)
            return render_template("success.html", message=f"Manufacturer {wallet} Approved Successfully!")
        except Exception as e:
            return render_template("error.html", message=str(e))
    return render_template("admin_approve.html")

@app.route("/manufacturer/register_product", methods=["GET","POST"])
def register_product():
    if request.method == "POST":
        try:
            name, batch_label = request.form["name"], request.form["batch_label"]
            mfg, exp, departure = request.form["mfg"], request.form["exp"], request.form["departure"]
            nfc, wallet = request.form.get("nfc", ""), request.form["wallet"]
            master_file = request.files.get("master_image")
            
            # 1. Blockchain Transaction
            tx = contract.functions.registerProduct(name, batch_label, mfg, exp, departure, nfc).transact({"from": wallet})
            w3.eth.wait_for_transaction_receipt(tx)
            pid = contract.functions.productCount().call()

            # 2. Save AI Master Template
            if master_file:
                master_file.save(os.path.join(app.config['MASTER_FOLDER'], f"master_{pid}.jpg"))

            # 3. Generate QR Codes
            base = get_base_url()
            qr_ind_file = f"product_{pid}.png"
            qr_batch_file = f"batch_{batch_label}.png"
            
            save_qr(f"{base}/verify/{pid}", qr_ind_file)
            save_qr(f"{base}/scan_batch/{batch_label}", qr_batch_file)

            # 4. Return to success page with QR variables
            return render_template("success.html", 
                message=f"Product {pid} Registered and AI Template Locked.",
                individual_qr_filename=qr_ind_file,
                individual_url=f"{base}/verify/{pid}",
                batch_qr_filename=qr_batch_file,
                batch_url=f"{base}/scan_batch/{batch_label}"
            )
        except Exception as e:
            return render_template("error.html", message=str(e))
    return render_template("register_product.html")

@app.route("/view_products")
def view_products():
    products = []
    try:
        count = contract.functions.productCount().call()
        for i in range(1, count + 1):
            p = contract.functions.getProduct(i).call()
            products.append({"id": p[0], "name": p[1], "batch": p[2], "mfg": p[3], "nfc": p[6]})
    except: pass
    return render_template("view_products.html", products=products)

@app.route("/verify/<int:pid>", methods=["GET", "POST"])
def product_verify(pid):
    product, movements = get_product_data(pid)
    if not product: return render_template("error.html", message="Product Not Found.")
    status, ai_score = "VERIFIED: Genuine Digital Record", None

    if request.method == "POST":
        live_file = request.files.get('live_photo')
        if live_file:
            live_path = os.path.join(app.config['LIVE_FOLDER'], f"live_{pid}.jpg")
            master_path = os.path.join(app.config['MASTER_FOLDER'], f"master_{pid}.jpg")
            live_file.save(live_path)
            if os.path.exists(master_path):
                similarity = calculate_visual_similarity(master_path, live_path)
                ai_score = round(similarity * 100, 2)
                status = f"GENUINE: Visual Audit Passed ({ai_score}%)" if similarity > 0.75 else f"FAKE: Visual Mismatch ({ai_score}%)"

        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.is_json:
            return jsonify({"status": status, "score": ai_score})

    return render_template("product_details.html", product=product, movements=movements, status=status, ai_score=ai_score)

@app.route("/scan_batch/<batch_label>", methods=["GET", "POST"])
def scan_batch(batch_label):
    if request.method == "POST":
        return render_template("success.html", message=f"Batch {batch_label} movement recorded.")
    return render_template("batch_scan.html", batch_label=batch_label)

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)