from solsend.environ import *

APP_PORT = 20710
APP_DESC = "Ethereum-like Native Coin and ERC-20 Token Sending Tool"

ACTIVE_COIN = "BNB" ## same for ETH/ETC
ACTIVE_NETWORK = "Binance" ## class name
USABLE_KEY_FORMAT = "eth_hex"

BALFIELD = "eth_balance"
FEEFIELD = "basic_fee_eth"

TX_CHECK_RESULT = {
  "sender": "",
  BALFIELD: 0.0,
  FEEFIELD: 0.0,
  "token_address": "",
  "token_balance": 0.0,
}
