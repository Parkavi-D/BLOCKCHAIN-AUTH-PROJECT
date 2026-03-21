# project/backend/utils.py
import hashlib

def generate_keccak256_hash(data_string):
    """
    Implements Keccak-256 Hashing for data validation.
    Used to verify manufacturer identities and batch integrity.
    """
    if not data_string:
        return None
        
    # Standard Keccak-256 implementation (SHA-3)
    sha3_hash = hashlib.sha3_256(data_string.encode('utf-8')).hexdigest()
    return f"0x{sha3_hash}"

def format_blockchain_date(timestamp):
    """Converts Solidity uint256 timestamps to human-readable strings."""
    from datetime import datetime
    return datetime.utcfromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')

def validate_nfc_uid(scanned_uid, recorded_uid):
    """Hardware Layer: Direct comparison of physical chip ID with blockchain record."""
    return scanned_uid.lower().strip() == recorded_uid.lower().strip()