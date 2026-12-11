# Ethereum-like Native Coin and ERC-20 Token Sending Tool

## Installation
```bash
pip install binsend
```

## CLI Usage
```bash
binsend --help
```

## Working Samples
Display quick help:  
```bash
binsend -h
```
Set coin symbol to be sent (valid settings are "ETH", "BNB", "ETC", default is "BNB"):  
```bash
binsend -c <COIN_SYMBOL>
```
Send Ethereum-like coins with no dedicated pre-settings:  
```bash
binsend
```
Send Ethereum-like coins with recipient and amount pre-settings:  
```bash
binsend -t <RECIPIENT_ADDRESS> -a <AMOUNT_OF_COINS>
```
Send Ethereum-like coins with wallet path pre-settings:  
```bash
binsend -w <WALLET_JSON_PATH>
```
Send Ethereum-like coins from legacy Web3 wallet (V3 Keystore):  
```bash
binsend -w <WEB3_WALLET_JSON_PATH> --legacy
```
Send Ethereum-like coins using plain private key (no wallet required):  
```bash
binsend --no-wallet
```
Send ERC-20 tokens with no pre-settings:  
```bash
binsend -T ?
```
Send ERC-20 tokens with token-mint and amount pre-settings:  
```bash
binsend -T <TOKEN_ADDRESS> -a <AMOUNT_OF_TOKENS>
```
Open and check an existing wallet (JSON keystore) with known password:  
```bash
binsend -o
```
Create new wallet with specified path:  
```bash
binsend -n -w <PATH_TO_JSON_FILE>
```
Import an active private key to build new wallet:  
```bash
binsend -b
```
Create new password for an existing wallet:  
```bash
binsend -u -w <WALLET_JSON_PATH>
```
Import legacy Web3 wallet (V3 Keystore) to common RSA wallet:  
```bash
binsend -u -w <WEB3_WALLET_JSON_PATH> --legacy
```

(C)2026 Asinerum Conlang Project
