import os
import json
import qrcode
from flask import Flask, request, render_template, jsonify, send_file, url_for, send_from_directory
from web3 import Web3
from web3.middleware import ExtraDataToPOAMiddleware
from dotenv import load_dotenv
from aiml_verify import verify_visuals_oneshot 
from datetime import datetime

load_dotenv()

app = Flask(__name__)
# Folder Configuration
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MASTER_FOLDER'] = 'uploads/master_templates'
app.config['LIVE_FOLDER'] = 'uploads/live_scans'
app.config['QR_FOLDER'] = 'static/qr_codes'

# Ensure directories exist
for folder in [app.config['MASTER_FOLDER'], app.config['LIVE_FOLDER'], app.config['QR_FOLDER'], app.config['UPLOAD_FOLDER']]:
    os.makedirs(folder, exist_ok=True)

# ---------------------- Helpers ----------------------
def get_base_url():
    """Returns the base URL for QR codes using the active Ngrok tunnel."""
    return "https://noninterruptive-lily-dawdlingly.ngrok-free.dev"

def format_date(timestamp):
    """Converts blockchain uint256 to readable string."""
    try:
        return datetime.fromtimestamp(int(timestamp)).strftime('%Y-%m-%d %H:%M')
    except:
        return "N/A"

# ---------------------- Blockchain Connection ----------------------
w3_connected = False
contract = None

def init_blockchain():
    global w3, contract, w3_connected
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        json_path = os.path.join(base_dir, "blockchain", "contract_info.json")

        with open(json_path, "r") as f:
            # This loads the file content
            info = json.load(f)
        
        # --- THE FIX ---
        # If 'info' itself is a string, we must parse it again
        if isinstance(info, str):
            info = json.loads(info)
            
        # Now we can safely use .get() or [key] because info is a dictionary
        abi_data = info.get("abi")
        if isinstance(abi_data, str):
            abi_data = json.loads(abi_data)
        
        ganache_url = os.getenv("GANACHE_URL", "http://127.0.0.1:7545")
        w3 = Web3(Web3.HTTPProvider(ganache_url))
        w3.middleware_onion.inject(ExtraDataToPOAMiddleware, layer=0)
        
        if w3.is_connected():
            # Get the address safely
            contract_address = info.get("address")
            c_addr = w3.to_checksum_address(contract_address)
            contract = w3.eth.contract(address=c_addr, abi=abi_data)
            w3_connected = True
            print(f"--- SUCCESS: Connected to Contract at {c_addr} ---")
        else:
            print("--- Ganache Connection Failed ---")
            w3_connected = False
            
    except Exception as e:
        print(f"--- Blockchain Init Error: {e} ---")
        w3_connected = False

init_blockchain()

# ---------------------- Routes ----------------------

@app.route("/")
def index():
    return render_template("index.html", w3_connected=w3_connected)

@app.route("/manufacturer/register", methods=["GET", "POST"])
def manufacturer_register():
    global contract
    if not contract: 
        init_blockchain()
        if not contract:
            return render_template("error.html", message="Blockchain not connected.")
    
    if request.method == "POST":
        try:
            name = request.form.get("orgName")
            wallet = w3.to_checksum_address(request.form.get("wallet"))
            
            # --- FIXED INDENTATION ---
            file = request.files.get("proof_file")
            if file and file.filename != '':
                filename = f"proof_{wallet}.pdf"
                full_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                # This writes the actual PDF data to the disk
                file.save(full_path) 
                proof_val = filename
            else:
                proof_val = "no_document.pdf"
            # -------------------------

            tx = contract.functions.registerManufacturer(name, proof_val).transact({"from": wallet, "gas": 500000})
            w3.eth.wait_for_transaction_receipt(tx)
            return render_template("success.html", message="Registration submitted!")
            
        except Exception as e:
            return render_template("error.html", message=str(e))
    return render_template("manufacturer_register.html")

@app.route("/product/register", methods=["GET", "POST"])
def register_product():
    if not contract: return render_template("error.html", message="Blockchain not connected.")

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
    global contract
    if not contract: init_blockchain()
    admin_wallet = w3.eth.accounts[0]
    
    if request.method == "POST":
        try:
            wallet = w3.to_checksum_address(request.form.get("wallet"))
            tx = contract.functions.approveManufacturer(wallet).transact({"from": admin_wallet, "gas": 500000})
            w3.eth.wait_for_transaction_receipt(tx)
            return render_template("success.html", message=f"Manufacturer {wallet} authorized.")
        except Exception as e:
            return render_template("error.html", message=str(e))

    pending_list = []
    try:
        pending_addrs = contract.functions.getPendingManufacturers().call()
        for addr in pending_addrs:
            m_data = contract.functions.getManufacturer(addr).call()
            if m_data[2] == False: 
                pending_list.append({"wallet": addr, "name": m_data[0], "proof": m_data[1]})
    except Exception as e:
        print(f"Fetch Error: {e}")

    return render_template("admin_approve.html", pending=pending_list, ADMIN_WALLET=admin_wallet)

@app.route("/products/view")
def view_products():
    if not contract: return render_template("error.html", message="Blockchain Disconnected.")
    try:
        count = contract.functions.productCount().call()
        products_list = []
        for i in range(1, count + 1):
            p = contract.functions.getProduct(i).call()
            products_list.append({
                "id": p[0], "name": p[1], "batch_label": p[2],
                "mfg": p[3], "exp": p[4], "nfc": p[6]
            })
        
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest' or request.args.get('format') == 'json':
            return jsonify({"products": products_list})
            
        return render_template("view_products.html", products=products_list)
    except Exception as e:
        return render_template("error.html", message=str(e))

# --- UPDATED VERIFY ROUTE WITH EUCLIDEAN DISTANCE ---
@app.route("/verify/<int:pid>", methods=["GET", "POST"])
def product_verify(pid):
    if not contract: return jsonify({"error": "No Connection"}), 500
    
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

        REQUIRED_SCANS = 4
        actual_scans = len(movements)
        history_complete = (actual_scans >= REQUIRED_SCANS)

        status = "PENDING: Awaiting AI Audit"
        euclidean_dist = 0.0 
        
        if request.method == "POST":
            live_file = request.files.get('live_photo')
            if live_file:
                live_path = os.path.join(app.config['LIVE_FOLDER'], f"live_{pid}.jpg")
                master_path = os.path.join(app.config['MASTER_FOLDER'], f"master_{pid}.jpg")
                live_file.save(live_path)
                
                print(f"--- DEBUG: Checking for Master at {master_path} ---")

                if os.path.exists(master_path):
                    euclidean_dist = verify_visuals_oneshot(master_path, live_path)
                    print(f"--- DEBUG: Raw Distance calculated is: {euclidean_dist} ---")
                    
                    # EMERGENCY THRESHOLD FOR DEMO
                    ai_threshold = 2.0 
                    
                    if euclidean_dist < ai_threshold:
                        if history_complete:
                            status = "VERIFIED: GENUINE"
                        else:
                            status = "SUSPICIOUS: Supply Chain History Missing (Incomplete Provenance)"
                    else:
                        status = "VERIFIED: FAKE (AI Visual Forensic Failure)"
                else:
                    print("--- DEBUG: MASTER FILE NOT FOUND! ---")
                    status = "ERROR: Master Template Missing"

            if is_mobile:
                return jsonify({
                    "status": status, 
                    "euclidean_distance": round(float(euclidean_dist), 4), 
                    "product": product_data, 
                    "movements": movements,
                    "history_complete": history_complete
                })

        # Mobile GET request
        if is_mobile:
            return jsonify({"status": status, "product": product_data, "movements": movements})

        return render_template("product_details.html", pid=pid, product=product_data, 
                               movements=movements, status=status, 
                               distance=round(float(euclidean_dist), 4))

    except Exception as e:
        print(f"--- SERVER ERROR: {e} ---")
        if is_mobile: return jsonify({"error": str(e)}), 500
        return render_template("error.html", message=str(e))

@app.route("/scan/batch/<batch_label>", methods=["GET", "POST"])
def scan_batch(batch_label):
    if not contract: return render_template("error.html", message="Blockchain Disconnected.")
    
    if request.method == "POST":
        try:
            role = request.form.get("role")
            org_name = request.form.get("name")
            received_date = request.form.get("received_date")
            departure_date = request.form.get("departure_date") or "In Transit"
            wallet = w3.to_checksum_address(request.form.get("wallet"))
            info_msg = f"Org: {org_name}. Received: {received_date}. Departed: {departure_date}"

            count = contract.functions.productCount().call()
            updated_count = 0
            for i in range(1, count + 1):
                p = contract.functions.getProduct(i).call()
                if p[2] == batch_label:
                    tx = contract.functions.recordMovement(i, role, info_msg).transact({"from": wallet, "gas": 500000})
                    w3.eth.wait_for_transaction_receipt(tx)
                    updated_count += 1
            return render_template("success.html", message=f"Success! {updated_count} products updated.")
        except Exception as e:
            return render_template("error.html", message=str(e))

    return render_template("batch_scan.html", batch_label=batch_label)

@app.route("/qrcode/<int:pid>")
def show_qrcode(pid):
    qr_filename = f"product_{pid}.png"
    return render_template("success.html", message=f"QR Code for Product {pid}", individual_qr_filename=qr_filename)

@app.route("/customer/info")
def customer_info():
    return render_template("customer_info.html")

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    try:
        # Construct the full path to the file
        file_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        
        # send_file is safer for PDFs because it handles the binary stream better
        return send_file(
            file_path, 
            mimetype='application/pdf', 
            as_attachment=False # This forces it to open in the browser tab
        )
    except Exception as e:
        return str(e), 404
if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0', port=5000)