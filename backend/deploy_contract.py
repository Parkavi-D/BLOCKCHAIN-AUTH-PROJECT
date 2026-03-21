# project/backend/deploy_contract.py
import json
from solcx import compile_standard, install_solc
from web3 import Web3
import os

install_solc('0.8.17')

contract_path = 'blockchain/ProductAuth.sol'
if not os.path.exists(contract_path):
    print(f"ERROR: Contract file not found at {contract_path}. Please create it.")
    exit()

with open(contract_path, 'r') as f:
    source = f.read()

compiled = compile_standard({
    "language": "Solidity",
    "sources": {"ProductAuth.sol": {"content": source}},
    "settings": {"outputSelection": {"*": {"*": ["abi", "evm.bytecode"]}}}
}, solc_version='0.8.17')

abi = compiled['contracts']['ProductAuth.sol']['ProductAuth']['abi']
bytecode = compiled['contracts']['ProductAuth.sol']['ProductAuth']['evm']['bytecode']['object']

# Connect to Ganache
ganache = "http://127.0.0.1:7545" 
w3 = Web3(Web3.HTTPProvider(ganache))
acct = w3.eth.accounts[0] # Use the first account for deployment and Admin

ProductAuth = w3.eth.contract(abi=abi, bytecode=bytecode)
tx_hash = ProductAuth.constructor().transact({'from': acct})
print("Waiting for transaction receipt...")
tx_receipt = w3.eth.wait_for_transaction_receipt(tx_hash)

contract_address = tx_receipt.contractAddress

info = {
    "address": contract_address,
    "abi": abi
}

os.makedirs('blockchain', exist_ok=True)
with open('blockchain/contract_info.json', 'w') as f:
    json.dump(info, f, indent=2)

print("\n✅ Contract deployed successfully!")
print("   Admin Wallet:", acct)
print("   Address:", contract_address)
print("   contract_info.json created.")