"""
Configuration for blockchain networks and token addresses.
"""

# Alchemy API endpoints for different chains
ALCHEMY_ENDPOINTS = {
    'ethereum': 'https://eth-mainnet.g.alchemy.com/v2/',
    'arbitrum': 'https://arb-mainnet.g.alchemy.com/v2/',
    'optimism': 'https://opt-mainnet.g.alchemy.com/v2/',
    'base': 'https://base-mainnet.g.alchemy.com/v2/',
    'polygon': 'https://polygon-mainnet.g.alchemy.com/v2/',
}

# Chain IDs
CHAIN_IDS = {
    'ethereum': 1,
    'arbitrum': 42161,
    'optimism': 10,
    'base': 8453,
    'polygon': 137,
}

# Major ERC-20 token addresses by chain
# Format: chain -> token_symbol -> contract_address
TOKEN_ADDRESSES = {
    'ethereum': {
        'USDC': '0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48',
        'USDT': '0xdAC17F958D2ee523a2206206994597C13D831ec7',
        'WETH': '0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2',
        'DAI': '0x6B175474E89094C44Da98b954EedeAC495271d0F',
        'WBTC': '0x2260FAC5E5542a773Aa44fBCfeDf7C193bc2C599',
    },
    'arbitrum': {
        'USDC': '0xaf88d065e77c8cC2239327C5EDb3A432268e5831',  # USDC native
        'USDT': '0xFd086bC7CD5C481DCC9C85ebE478A1C0b69FCbb9',
        'WETH': '0x82aF49447D8a07e3bd95BD0d56f35241523fBab1',
        'DAI': '0xDA10009cBd5D07dd0CeCc66161FC93D7c9000da1',
        'WBTC': '0x2f2a2543B76A4166549F7aaB2e75Bef0aefC5B0f',
    },
    'optimism': {
        'USDC': '0x0b2C639c533813f4Aa9D7837CAf62653d097Ff85',  # USDC native
        'USDT': '0x94b008aA00579c1307B0EF2c499aD98a8ce58e58',
        'WETH': '0x4200000000000000000000000000000000000006',
        'DAI': '0xDA10009cBd5D07dd0CeCc66161FC93D7c9000da1',
        'WBTC': '0x68f180fcCe6836688e9084f035309E29Bf0A2095',
    },
    'base': {
        'USDC': '0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913',  # USDC native
        'WETH': '0x4200000000000000000000000000000000000006',
        'DAI': '0x50c5725949A6F0c72E6C4a641F24049A917DB0Cb',
    },
    'polygon': {
        'USDC': '0x3c499c542cEF5E3811e1192ce70d8cC03d5c3359',  # USDC native
        'USDT': '0xc2132D05D31c914a87C6611C10748AEb04B58e8F',
        'WETH': '0x7ceB23fD6bC0adD59E62ac25578270cFf1b9f619',
        'DAI': '0x8f3Cf7ad23Cd3CaDbD9735AFf958023239c6A063',
        'WBTC': '0x1BFD67037B42Cf73acF2047067bd4F2C47D9BfD6',
    },
}

# Token decimals (most are 18, but USDC/USDT use 6)
TOKEN_DECIMALS = {
    'USDC': 6,
    'USDT': 6,
    'WETH': 18,
    'DAI': 18,
    'WBTC': 8,
}

# BIP44 derivation path for Ethereum (m/44'/60'/0'/0/0)
ETH_DERIVATION_PATH = "m/44'/60'/0'/0/0"

# Rate limiting
ALCHEMY_MAX_CU_PER_SEC = 500  # Free tier limit
REQUEST_DELAY = 0.1  # Delay between requests in seconds

# Detection patterns
PRIVATE_KEY_PATTERN = r'^(0x)?[0-9a-fA-F]{64}$'
VALID_SEED_PHRASE_LENGTHS = [12, 15, 18, 21, 24]

# Context keywords to help identify crypto-related items
CRYPTO_KEYWORDS = [
    'private key', 'privatekey', 'privkey', 'pk',
    'seed phrase', 'seedphrase', 'mnemonic', 'recovery phrase',
    'wallet', 'ethereum', 'eth', 'crypto', 'blockchain'
]
