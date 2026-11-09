from typing import Optional

from ..core import config

# Supuesto: el contrato expone registerCertificate(bytes32). Ajustar al contrato real de /contracts.
ABI = [{
    "name": "registerCertificate", "type": "function", "stateMutability": "nonpayable",
    "inputs": [{"name": "certHash", "type": "bytes32"}], "outputs": [],
}]


def register_hash(cert_hash_hex: str) -> Optional[str]:
    """Registra SOLO el hash (nunca nombre ni email) en Monad testnet. Devuelve el tx hash o None."""
    if not (config.MONAD_RPC_URL and config.CERT_CONTRACT_ADDRESS and config.ISSUER_PRIVATE_KEY):
        return None
    try:
        from web3 import Web3

        w3 = Web3(Web3.HTTPProvider(config.MONAD_RPC_URL))
        acct = w3.eth.account.from_key(config.ISSUER_PRIVATE_KEY)
        c = w3.eth.contract(address=Web3.to_checksum_address(config.CERT_CONTRACT_ADDRESS), abi=ABI)
        tx = c.functions.registerCertificate(bytes.fromhex(cert_hash_hex)).build_transaction({
            "from": acct.address,
            "nonce": w3.eth.get_transaction_count(acct.address),
            "chainId": w3.eth.chain_id,
        })
        signed = acct.sign_transaction(tx)
        raw = getattr(signed, "raw_transaction", None) or signed.rawTransaction
        return w3.eth.send_raw_transaction(raw).hex()
    except Exception:
        return None
