import os
import json
import qrcode
from flask import Flask, request, render_template, jsonify
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from dotenv import load_dotenv
from aiml_verify import verify_visuals_oneshot 
from datetime import datetime

load_dotenv()

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MASTER_FOLDER'] = 'uploads/master_templates'
app.config['LIVE_FOLDER'] = 'uploads/live_scans'
app.config['QR_FOLDER'] = 'static/qr_codes'

# Ensure directories exist
for folder in [app.config['MASTER_FOLDER'], app.config['LIVE_FOLDER'], app.config['QR_FOLDER'], app.config['UPLOAD_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# ---------------------- Helpers ----------------------
def get_base_url():
    """Returns the base URL for QR codes. Uses NGROK if available for mobile testing."""
    return os.getenv("NGROK_URL") or "http://127.0.0.1:5000"

def format_date(timestamp):
    """Converts blockchain uint256 to readable string."""
    try:
        return datetime.fromtimestamp(int(timestamp)).strftime('%Y-%m-%d %H:%M')
    except:
        return "N/A"

# ---------------------- Blockchain Connection ----------------------
w3_connected = False
contract = None
try:
    # Use direct path if necessary, but standard is blockchain/contract_info.json
    with open("blockchain/contract_info.json") as f:
        info = json.load(f)
    ganache_url = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
    w3 = Web3(Web3.HTTPProvider(ganache_url))
    w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
    if w3.is_connected():
        contract = w3.eth.contract(address=w3.to_checksum_address(info["address"]), abi=info["abi"])
        w3_connected = True
except Exception as e:
    print(f"ERROR: Blockchain connection failed: {e}")

# ---------------------- Routes ----------------------

@app.route("/")
def index():
    return render_template("index.html", w3_connected=w3_connected)

@app.route("/manufacturer/register", methods=["GET", "POST"])
def manufacturer_register():
    if request.method == "POST":
        try:
            name = request.form.get("orgName")
            wallet = w3.to_checksum_address(request.form.get("wallet"))
            proof = "doc_uploaded.pdf"
            tx = contract.functions.registerManufacturer(name, proof).transact({"from": wallet})
            w3.eth.wait_for_transaction_receipt(tx)
            return render_template("success.html", message="Manufacturer registration submitted for Admin approval.")
        except Exception as e:
            return render_template("error.html", message=str(e))
    return render_template("manufacturer_register.html")

@app.route("/product/register", methods=["GET", "POST"])
def register_product():
    if request.method == "POST":
        try:
            name = request.form.get("name")
            batch_label = request.form.get("batch_label")
            mfg = request.form.get("mfg", "N/A")
            exp = request.form.get("exp", "N/A")
            dep = request.form.get("departure", "N/A")
            nfc = request.form.get("nfc", "")
            wallet = w3.to_checksum_address(request.form.get("wallet"))
            
            tx = contract.functions.registerProduct(name, batch_label, mfg, exp, dep, nfc).transact({"from": wallet, "gas": 3000000})
            w3.eth.wait_for_transaction_receipt(tx)
            pid = contract.functions.productCount().call()

            base = get_base_url()
            ind_file = f"product_{pid}.png"
            ind_url = f"{base}/verify/{pid}"
            qrcode.make(ind_url).save(os.path.join(app.config['QR_FOLDER'], ind_file))

            batch_file = f"batch_{batch_label}.png"
            batch_url = f"{base}/scan/batch/{batch_label}"
            qrcode.make(batch_url).save(os.path.join(app.config['QR_FOLDER'], batch_file))

            master_file = request.files.get("master_image")
            if master_file:
                master_file.save(os.path.join(app.config['MASTER_FOLDER'], f"master_{pid}.jpg"))

            return render_template("success.html", 
                message=f"Product {name} registered successfully!",
                individual_qr_filename=ind_file,
                individual_url=ind_url,
                batch_qr_filename=batch_file,
                batch_url=batch_url
            )
        except Exception as e:
            return render_template("error.html", message=str(e))
    return render_template("register_product.html")

@app.route("/admin/approve", methods=["GET", "POST"])
def admin_approve():
    if request.method == "POST":
        try:
            wallet = w3.to_checksum_address(request.form.get("wallet"))
            tx = contract.functions.approveManufacturer(wallet).transact({"from": w3.eth.accounts[0]})
            w3.eth.wait_for_transaction_receipt(tx)
            return render_template("success.html", message=f"Wallet {wallet} authorized.")
        except Exception as e:
            return render_template("error.html", message=str(e))
    return render_template("admin_approve.html", ADMIN_WALLET=w3.eth.accounts[0])

@app.route("/products/view")
def view_products():
    try:
        count = contract.functions.productCount().call()
        products_list = []
        for i in range(1, count + 1):
            p = contract.functions.getProduct(i).call()
            products_list.append({"id": p[0], "name": p[1], "batch_label": p[2], "mfg": p[3], "exp": p[4], "nfc": p[6]})
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.args.get('format') == 'json':
            return jsonify({"products": products_list})
            
        return render_template("view_products.html", products=products_list)
    except Exception as e:
        return render_template("error.html", message=str(e))

@app.route("/verify/<int:pid>", methods=["GET", "POST"])
def product_verify(pid):
    # Detect mobile early to use in the error handler
    is_mobile = (request.headers.get('X-Requested-With') == 'XMLHttpRequest' or 
                 request.args.get('format') == 'json')
    
    try:
        p = contract.functions.getProduct(pid).call()
        product_data = {
            "id": p[0], "name": p[1], "batch_label": p[2],
            "mfg": p[3], "exp": p[4], "departure": p[5],
            "nfc": p[6], "manufacturer": p[7]
        }

        roles, infos, addrs, times = contract.functions.getMovements(pid).call()
        movements = []
        for i in range(len(roles)):
            movements.append({
                "role": roles[i], "info": infos[i],
                "address": addrs[i], "time": format_date(times[i])
            })

        status = "PENDING: Awaiting AI Audit"
        score = 0
        
        if request.method == "POST":
            live_file = request.files.get('live_photo')
            if live_file:
                live_path = os.path.join(app.config['LIVE_FOLDER'], f"live_{pid}.jpg")
                master_path = os.path.join(app.config['MASTER_FOLDER'], f"master_{pid}.jpg")
                live_file.save(live_path)
                
                if os.path.exists(master_path):
                    similarity = verify_visuals_oneshot(master_path, live_path)
                    score = round(float(similarity) * 100, 2)
                    status = f"VERIFIED: {'GENUINE' if similarity > 0.82 else 'SUSPECTED FAKE'}"
                else:
                    status = "ERROR: Master Template Missing"

            if is_mobile:
                return jsonify({
                    "status": status, 
                    "score": score, 
                    "product": product_data, 
                    "movements": movements
                })

        # Added: Handle mobile GET requests (initial scan)
        if is_mobile:
            return jsonify({
                "status": status, 
                "score": 0, 
                "product": product_data, 
                "movements": movements
            })

        return render_template("product_details.html", pid=pid, product=product_data, movements=movements, status=status)

    except Exception as e:
        print(f"DEBUG ERROR: {str(e)}") # Check your laptop terminal for this!
        if is_mobile:
            # Force JSON response to prevent the '<' crash on mobile
            return jsonify({"error": "Data Fetch Failed", "details": str(e)}), 500
        return render_template("error.html", message=str(e))

    except Exception as e:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({"error": str(e)}), 500
        return render_template("error.html", message=f"Blockchain Fetch Error: {str(e)}")

@app.route("/scan/batch/<batch_label>", methods=["GET", "POST"])
def scan_batch(batch_label):
    if request.method == "POST":
        try:
            role = request.form.get("role")
            name = request.form.get("name")
            received_date = request.form.get("received_date")
            departure_date = request.form.get("departure_date") or "In Transit"
            wallet = w3.to_checksum_address(request.form.get("wallet"))

            info_msg = f"Org: {name}. Received: {received_date}. Departed: {departure_date}"

            count = contract.functions.productCount().call()
            updated_count = 0
            for i in range(1, count + 1):
                p = contract.functions.getProduct(i).call()
                if p[2] == batch_label:
                    tx = contract.functions.recordMovement(i, role, info_msg).transact({"from": wallet})
                    w3.eth.wait_for_transaction_receipt(tx)
                    updated_count += 1

            return render_template("success.html", message=f"Success! {updated_count} products in Batch {batch_label} updated.")
        except Exception as e:
            return render_template("error.html", message=str(e))

    products_count = 0
    try:
        count = contract.functions.productCount().call()
        for i in range(1, count + 1):
            p = contract.functions.getProduct(i).call()
            if p[2] == batch_label:
                products_count += 1
    except: pass
    return render_template("batch_scan.html", batch_label=batch_label, products_count=products_count)

@app.route("/qrcode/<int:pid>")
def show_qrcode(pid):
    qr_filename = f"product_{pid}.png"
    return render_template("success.html", message=f"QR Code for Product {pid}", individual_qr_filename=qr_filename)

@app.route("/customer/info")
def customer_info():
    return render_template("customer_info.html")

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)