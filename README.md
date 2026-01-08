# 1Password Private Key Scanner

A secure tool to scan your 1Password vaults for cryptocurrency private keys and seed phrases, then check their balances across major L1/L2 blockchains.

## Features

- **Secure Scanning**: Uses 1Password CLI with service account authentication
- **Multi-Format Detection**:
  - Ethereum private keys (64-character hexadecimal)
  - BIP39 seed phrases (12/15/18/21/24 words)
- **Address Derivation**: Validates and derives Ethereum addresses from keys/phrases
- **Multi-Chain Balance Checking**:
  - Ethereum Mainnet
  - Arbitrum
  - Optimism
  - Base
  - Polygon
- **Token Support**: Checks balances for major ERC-20 tokens (USDC, USDT, WETH, DAI, WBTC)
- **Secure by Design**: Never logs sensitive data, immediate memory cleanup

## Prerequisites

1. **1Password CLI**: Install from [1Password CLI Documentation](https://developer.1password.com/docs/cli/get-started/)
2. **Python 3.10+**: Required for the script
3. **1Password Service Account**: For automated vault access
4. **Alchemy API Key**: For blockchain balance checking (free tier available)

## Installation

### 1. Install 1Password CLI

**macOS:**
```bash
brew install --cask 1password-cli
```

**Linux:**
```bash
curl -sS https://downloads.1password.com/linux/keys/1password.asc | \
  sudo gpg --dearmor --output /usr/share/keyrings/1password-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/1password-archive-keyring.gpg] https://downloads.1password.com/linux/debian/$(dpkg --print-architecture) stable main" | \
  sudo tee /etc/apt/sources.list.d/1password.list
sudo apt update && sudo apt install 1password-cli
```

**Windows:**
Download from [1Password CLI Releases](https://app-updates.agilebits.com/product_history/CLI2)

### 2. Create 1Password Service Account

1. Log in to your 1Password account
2. Go to Settings → Developer → Service Accounts
3. Click "Create Service Account"
4. Grant READ-ONLY access to the vaults you want to scan
5. Copy the service account token (starts with `ops_`)

### 3. Get Alchemy API Key

1. Sign up at [Alchemy](https://www.alchemy.com/)
2. Create a new app
3. Copy your API key from the dashboard
4. Free tier includes 30M Compute Units/month (sufficient for most scans)

### 4. Clone and Set Up Project

```bash
# Clone or download this repository
cd 1pwd-pk-scan

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create .env file
cp .env.example .env
```

### 5. Configure Environment Variables

Edit `.env` file:

```bash
# 1Password Service Account Token (required)
# Get from: https://my.1password.com/developer/integrations
OP_SERVICE_ACCOUNT_TOKEN=ops_your_token_here

# Alchemy API Key (required for balance checking)
# Get from: https://dashboard.alchemy.com/
ALCHEMY_API_KEY=your_alchemy_api_key_here
```

**Important**: Set the environment variable before running:
```bash
export OP_SERVICE_ACCOUNT_TOKEN=ops_your_token_here
```

## Usage

### Basic Scan (All Vaults)

```bash
python scanner.py
```

### Scan Specific Vault

```bash
# List available vaults first
op vault list

# Scan specific vault by ID
python scanner.py --vault <vault-id>
```

### Skip Balance Check

```bash
# Only detect and validate, don't check balances
python scanner.py --skip-balance-check
```

### Save Results to JSON

```bash
python scanner.py --output results.json
```

### Full Example

```bash
# Scan specific vault and save results
python scanner.py --vault "Personal" --output my-scan-results.json
```

## Output

The scanner provides:

1. **Console Summary**: Real-time progress and summary of findings
2. **Detailed Results**: Item-by-item breakdown with:
   - 1Password item reference (vault, title, field)
   - Detection type (private key vs seed phrase)
   - Derived Ethereum address
   - Balance breakdown by chain
   - Token holdings (USDC, USDT, etc.)

3. **JSON Report** (optional): Structured data for further analysis

### Example Output

```
======================================================================
SCAN RESULTS SUMMARY
======================================================================

Total Detections: 3
  - Private Keys: 2
  - Seed Phrases: 1

Addresses with Balances: 1/3

======================================================================
DETAILED RESULTS
======================================================================

[1] My Ethereum Wallet
    Vault: Personal
    Field: private_key (security)
    Type: Private Key
    Address: 0x742d35Cc6634C0532925a3b844Bc9e7595f0bEb
    Status: ✓ HAS BALANCES

    Balances:

      ETHEREUM:
        ETH: 0.1234
        USDC: 100.0000

      ARBITRUM:
        ETH: 0.0567
        USDT: 50.0000

    Total ETH (all chains): 0.1801
```

## Security Best Practices

### What This Tool Does

✅ Uses read-only 1Password service accounts
✅ Never logs private keys or seed phrases
✅ Cleans sensitive data from memory after use
✅ Uses secure BIP44 derivation paths
✅ Implements rate limiting for API calls

### What You Should Do

1. **Protect Your Service Account Token**
   - Store in `.env` file (not committed to git)
   - Never share or expose publicly
   - Rotate regularly

2. **Review Detected Keys**
   - If keys have balances, consider moving funds to hardware wallet
   - Rotate keys if they've been exposed or shared
   - Enable 2FA on all crypto accounts

3. **Secure Your 1Password Vault**
   - Use strong master password
   - Enable 2FA on 1Password account
   - Regularly audit vault access

4. **Handle Results Carefully**
   - Don't share JSON output files
   - Delete output files after review
   - Never commit results to git

## Architecture

```
scanner.py (main entry point)
    ↓
modules/
    ├── op_client.py      # 1Password CLI interaction
    ├── detector.py       # Pattern detection (private keys, seed phrases)
    ├── validator.py      # BIP39 validation, address derivation
    ├── blockchain.py     # Multi-chain balance checking via Alchemy
    └── reporter.py       # Results formatting and output
```

## Supported Chains

| Chain | Network | Tokens Checked |
|-------|---------|----------------|
| Ethereum | Mainnet | USDC, USDT, WETH, DAI, WBTC |
| Arbitrum | L2 Rollup | USDC, USDT, WETH, DAI, WBTC |
| Optimism | L2 Rollup | USDC, USDT, WETH, DAI, WBTC |
| Base | L2 Rollup | USDC, WETH, DAI |
| Polygon | Sidechain | USDC, USDT, WETH, DAI, WBTC |

## Troubleshooting

### "1Password CLI is not installed"

- Verify installation: `op --version`
- Ensure `op` is in your PATH
- Reinstall using instructions above

### "Failed to list vaults"

- Check service account token is set: `echo $OP_SERVICE_ACCOUNT_TOKEN`
- Verify token has access to vaults
- Ensure token hasn't expired

### "Failed to get ETH balance"

- Check Alchemy API key is correct
- Verify you haven't exceeded free tier limits (30M CU/month)
- Check internet connection

### Rate Limiting

The scanner implements delays between requests. If you hit rate limits:
- Use a paid Alchemy plan for higher limits
- Reduce number of tokens checked in [config.py](config.py)

## Configuration

### Customize Chains

Edit [config.py](config.py) to add/remove chains:

```python
ALCHEMY_ENDPOINTS = {
    'ethereum': 'https://eth-mainnet.g.alchemy.com/v2/',
    # Add more chains...
}
```

### Customize Tokens

Edit [config.py](config.py) to change token list:

```python
TOKEN_ADDRESSES = {
    'ethereum': {
        'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
        # Add more tokens...
    }
}
```

## Limitations

- Only supports Ethereum-compatible chains and ERC-20 tokens
- Seed phrase derivation uses standard BIP44 path (`m/44'/60'/0'/0/0`)
- Does not check DeFi protocol positions (staking, lending, etc.)
- Rate limited by Alchemy free tier (500 CU/sec, 30M CU/month)

## Future Enhancements

- [ ] Support for Bitcoin and other non-EVM chains
- [ ] Multiple derivation path scanning for seed phrases
- [ ] DeFi position detection (DeBank API integration)
- [ ] NFT balance checking
- [ ] Historical balance tracking
- [ ] Email/Slack notifications for addresses with balances

## License

MIT License - See LICENSE file for details

## Disclaimer

This tool is provided as-is for educational and security auditing purposes. Always:
- Test with non-production vaults first
- Keep your service account tokens secure
- Never share private keys or seed phrases
- Use hardware wallets for significant holdings

The authors are not responsible for any loss of funds or security breaches resulting from the use of this tool.

## Support

For issues or questions:
1. Check troubleshooting section above
2. Review [1Password CLI Documentation](https://developer.1password.com/docs/cli/)
3. Review [Alchemy Documentation](https://docs.alchemy.com/)

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Test thoroughly
4. Submit a pull request

---

**Security Notice**: This tool handles sensitive cryptographic material. Always review the code before running and ensure you understand the security implications.
