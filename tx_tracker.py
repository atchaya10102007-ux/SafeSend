# tx_tracker.py
# SafeSend - Part 2: Transaction status tracker (Sepolia testnet)

import json
import urllib.request

RPC_URL = "https://ethereum-sepolia-rpc.publicnode.com"


def rpc_call(method, params):
    """Sepolia network kitta oru kelvi kekkum."""
    body = json.dumps({
        "jsonrpc": "2.0",
        "method": method,
        "params": params,
        "id": 1,
    }).encode()

    request = urllib.request.Request(
        RPC_URL,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0",
        },
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        return json.loads(response.read())["result"]


def check_status(txid):
    tx = rpc_call("eth_getTransactionByHash", [txid])

    if tx is None:
        return "NOT FOUND", "Network la indha transaction kedaikkala. Txid sariya?"

    if tx["blockNumber"] is None:
        return "SENT", "Transaction anuppiyaachu, miners-kaaga waiting."

    tx_block = int(tx["blockNumber"], 16)
    latest_block = int(rpc_call("eth_blockNumber", []), 16)
    confirmations = latest_block - tx_block + 1

    receipt = rpc_call("eth_getTransactionReceipt", [txid])
    if receipt is not None and receipt["status"] == "0x0":
        return "FAILED", "Transaction fail aachu."

    if confirmations >= 6:
        return "DONE", f"Mudinjuduchu! {confirmations} confirmations."

    return "CONFIRMING", f"Confirm aagikittu irukku. {confirmations} confirmations."


def main():
    print("=== SafeSend: Status Tracker ===")
    txid = input("Transaction hash (txid) paste pannunga: ").strip()

    if not txid.startswith("0x") or len(txid) != 66:
        print("WARNING: Txid thappu. 0x nu aarambichu, 66 characters irukkanum.")
        return

    try:
        status, message = check_status(txid)
        print(f"STATUS: {status}")
        print(message)
    except Exception as error:
        print("Network error:", error)


main()