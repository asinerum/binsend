"""
## Dependencies:
  >bash
  pip install web3 cryptowall
## Sample Usage:
  >python
  SENDER_PRIV_KEY = "0x..."
  RECIPIENT_ADDR = "0x..."
  USDC_MINT = "0x..."
  bnb_tx = Binance(
    sender_private_key=SENDER_PRIV_KEY,
    recipient_address=RECIPIENT_ADDR,
    amount=1.25,
    token_address=USDC_MINT) ## coin:BNB
  print("Account Check:", bnb_tx.check())
  hex_data = bnb_tx.transaction()
  print("Transaction Hex:", hex_data[:64] + "...")
  rpc_list = bnb_tx.servers()
  success = bnb_tx.send(rpc_list[0])
  print("Broadcast Success:", success)
"""

from typing import Optional, Dict, List
from web3 import Web3
from eth_account import Account

MAX_GAS = 21_000
MAX_TOKEN_GAS = 100_000

class Binance:
  ERC20_ABI = [
    {
      "constant": True,
      "inputs": [{"name": "_owner", "type": "address"}],
      "name": "balanceOf",
      "outputs": [{"name": "balance", "type": "uint256"}],
      "type": "function",
    },
    {
      "constant": True,
      "inputs": [],
      "name": "decimals",
      "outputs": [{"name": "", "type": "uint8"}],
      "type": "function",
    },
    {
      "constant": False,
      "inputs": [
        {"name": "_to", "type": "address"},
        {"name": "_value", "type": "uint256"},
      ],
      "name": "transfer",
      "outputs": [{"name": "", "type": "bool"}],
      "type": "function",
    },
  ]
  def __init__(
    self,
    sender_private_key: str,
    recipient_address: str,
    amount: float,
    token_address: str = None,
    gas_fee_in_gwei: float = 0.0,
    max_gas_limit: int = 0,
    coin="BNB",
    rpc="",
    **kwargs):
    self.sender_private_key = sender_private_key
    self.recipient_address = recipient_address
    self.amount = float(amount)
    self.token_address = token_address
    self.gas_fee_in_gwei = float(gas_fee_in_gwei)
    self.max_gas_limit = int(max_gas_limit)
    self.account = Account.from_key(sender_private_key)
    self.sender_address = self.account.address
    self.coin = coin.upper()
    self.rpc_server = rpc
  def dict_servers(self) -> Dict:
    return {
      "ETH": ["https://ethereum-rpc.publicnode.com",],
      "BNB": ["https://bsc-rpc.publicnode.com",],
      "ETC": ["https://ethereum-classic-mainnet.gateway.tatum.io", "https://etc.rivet.link",],
    }
  def servers(self) -> List: ## legacy
    return self.dict_servers()[self.coin]
  def _connect(self, rpc_server_url: str) -> Web3:
    if self.rpc_server: rpc_server_url = self.rpc_server
    w3 = Web3(Web3.HTTPProvider(rpc_server_url))
    if not w3.is_connected():
      raise ConnectionError(f"Cannot connect to {rpc_server_url}")
    return w3
  def check(self) -> Dict:
    ## Uses the first working RPC server from servers list
    w3 = None
    for rpc in self.servers():
      try:
        w3 = self._connect(rpc)
        break
      except Exception:
        pass
    if w3 is None:
      raise RuntimeError("No RPC server available")
    balance_wei = w3.eth.get_balance(self.sender_address)
    native_balance = float(w3.from_wei(balance_wei, "ether"))
    gas_price = w3.eth.gas_price
    basic_fee = float(w3.from_wei(gas_price * 21_000, "ether"))
    result = {
      "sender": self.sender_address,
      "eth_balance": native_balance,
      "basic_fee_eth": basic_fee,
      "token_address": self.token_address,
      "token_balance": 0.0,
      }
    if self.token_address:
      contract = w3.eth.contract(
        address=Web3.to_checksum_address(self.token_address),
        abi=self.ERC20_ABI)
      decimals = contract.functions.decimals().call()
      raw_balance = contract.functions.balanceOf(self.sender_address).call()
      result["token_balance"] = raw_balance / (10 ** decimals)
    return result
  def transaction(self, rpc_server_url: str) -> str:
    ## Returns signed raw transaction hex data
    if self.rpc_server: rpc_server_url = self.rpc_server
    w3 = self._connect(rpc_server_url)
    chain_id = w3.eth.chain_id
    nonce = w3.eth.get_transaction_count(self.sender_address)
    gas_price = (
      w3.to_wei(self.gas_fee_in_gwei, "gwei")
      if self.gas_fee_in_gwei > 0
      else w3.eth.gas_price)
    if self.token_address:
      contract = w3.eth.contract(
        address=Web3.to_checksum_address(self.token_address),
        abi=self.ERC20_ABI)
      decimals = contract.functions.decimals().call()
      token_amount = int(self.amount * (10 ** decimals))
      tx = contract.functions.transfer(
        Web3.to_checksum_address(self.recipient_address),
        token_amount).build_transaction({
        "from": self.sender_address,
        "nonce": nonce,
        "chainId": chain_id,
        "gas": self.max_gas_limit or MAX_TOKEN_GAS,
        "gasPrice": gas_price,
        })
    else:
      tx = {
        "nonce": nonce,
        "to": Web3.to_checksum_address(self.recipient_address),
        "value": w3.to_wei(self.amount, "ether"),
        "gas": self.max_gas_limit or MAX_GAS,
        "gasPrice": gas_price,
        "chainId": chain_id,
        }
    signed = w3.eth.account.sign_transaction(tx, self.sender_private_key)
    return signed.raw_transaction.hex()
  def send(self, rpc_server_url: str) -> bool:
    ## Broadcasts the signed transaction
    if self.rpc_server: rpc_server_url = self.rpc_server
    try:
      w3 = self._connect(rpc_server_url)
      raw_hex = self.transaction(rpc_server_url)
      tx_hash = w3.eth.send_raw_transaction(bytes.fromhex(raw_hex.replace("0x", "")))
      return bool(tx_hash)
    except Exception:
      return False
