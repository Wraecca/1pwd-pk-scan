"""
Blockchain Module
Checks balances across multiple chains using Alchemy API
"""

import time
import os
from typing import Dict, List, Optional
from web3 import Web3
from config import (
    ALCHEMY_ENDPOINTS,
    TOKEN_ADDRESSES,
    TOKEN_DECIMALS,
    REQUEST_DELAY
)


class BlockchainChecker:
    """Checks blockchain balances using Alchemy API"""

    def __init__(self, alchemy_api_key: str):
        """
        Initialize blockchain checker

        Args:
            alchemy_api_key: Alchemy API key
        """
        self.api_key = alchemy_api_key
        self.web3_instances = {}

        # Initialize Web3 instances for each chain
        for chain, endpoint in ALCHEMY_ENDPOINTS.items():
            try:
                url = f"{endpoint}{alchemy_api_key}"
                self.web3_instances[chain] = Web3(Web3.HTTPProvider(url))
            except Exception as e:
                print(f"WARNING: Failed to initialize {chain}: {e}")

    def _format_balance(self, balance: int, decimals: int) -> float:
        """
        Format token balance from wei to readable amount

        Args:
            balance: Balance in smallest unit
            decimals: Number of decimals

        Returns:
            Formatted balance as float
        """
        return balance / (10 ** decimals)

    def get_eth_balance(self, address: str, chain: str) -> Optional[float]:
        """
        Get ETH balance for an address on a specific chain

        Args:
            address: Ethereum address
            chain: Chain name (ethereum, arbitrum, etc.)

        Returns:
            ETH balance or None if error
        """
        try:
            w3 = self.web3_instances.get(chain)
            if not w3:
                return None

            # Convert address to checksum format
            address = Web3.to_checksum_address(address)

            # Get balance
            balance_wei = w3.eth.get_balance(address)
            balance_eth = w3.from_wei(balance_wei, 'ether')

            return float(balance_eth)

        except Exception as e:
            print(f"  WARNING: Failed to get ETH balance on {chain}: {e}")
            return None

    def get_token_balance(self, address: str, token_address: str, chain: str, decimals: int) -> Optional[float]:
        """
        Get ERC-20 token balance

        Args:
            address: Wallet address
            token_address: Token contract address
            chain: Chain name
            decimals: Token decimals

        Returns:
            Token balance or None if error
        """
        try:
            w3 = self.web3_instances.get(chain)
            if not w3:
                return None

            # Convert addresses to checksum format
            address = Web3.to_checksum_address(address)
            token_address = Web3.to_checksum_address(token_address)

            # ERC-20 balanceOf function signature
            balance_of_abi = [{
                "constant": True,
                "inputs": [{"name": "_owner", "type": "address"}],
                "name": "balanceOf",
                "outputs": [{"name": "balance", "type": "uint256"}],
                "type": "function"
            }]

            # Create contract instance
            contract = w3.eth.contract(address=token_address, abi=balance_of_abi)

            # Get balance
            balance = contract.functions.balanceOf(address).call()

            # Format balance
            return self._format_balance(balance, decimals)

        except Exception:
            # Token might not exist on this chain or other error
            return None

    def check_address_on_chain(self, address: str, chain: str) -> Dict[str, any]:
        """
        Check all balances for an address on a specific chain

        Args:
            address: Ethereum address
            chain: Chain name

        Returns:
            Dictionary with chain, eth_balance, and token_balances
        """
        result = {
            'chain': chain,
            'eth_balance': 0.0,
            'tokens': {}
        }

        # Get ETH balance
        eth_balance = self.get_eth_balance(address, chain)
        if eth_balance is not None:
            result['eth_balance'] = eth_balance

        # Get token balances
        token_addrs = TOKEN_ADDRESSES.get(chain, {})
        for token_symbol, token_addr in token_addrs.items():
            time.sleep(REQUEST_DELAY)  # Rate limiting

            decimals = TOKEN_DECIMALS.get(token_symbol, 18)
            balance = self.get_token_balance(address, token_addr, chain, decimals)

            if balance is not None and balance > 0:
                result['tokens'][token_symbol] = balance

        return result

    def check_address_all_chains(self, address: str) -> Dict[str, any]:
        """
        Check balances for an address across all supported chains

        Args:
            address: Ethereum address

        Returns:
            Dictionary with address and balances by chain
        """
        result = {
            'address': address,
            'chains': {},
            'total_eth': 0.0,
            'has_balance': False
        }

        print(f"  Checking balances for {address[:6]}...{address[-4:]}")

        for chain in ALCHEMY_ENDPOINTS.keys():
            chain_data = self.check_address_on_chain(address, chain)

            # Only include if has balance
            if chain_data['eth_balance'] > 0 or chain_data['tokens']:
                result['chains'][chain] = chain_data
                result['total_eth'] += chain_data['eth_balance']
                result['has_balance'] = True

            time.sleep(REQUEST_DELAY)  # Rate limiting

        return result

    def check_all_addresses(self, validated_detections: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """
        Check balances for all validated addresses

        Args:
            validated_detections: List of validated detections with addresses

        Returns:
            List of detections with balance information
        """
        results = []
        total = len(validated_detections)

        print(f"\nChecking balances across {len(ALCHEMY_ENDPOINTS)} chains...")
        print(f"This may take a few minutes for {total} addresses...\n")

        for idx, detection in enumerate(validated_detections, 1):
            address = detection.get('address')
            if not address:
                continue

            print(f"\n[{idx}/{total}] Processing address from item: {detection.get('item_title', 'Unknown')}")

            # Check balances
            balance_data = self.check_address_all_chains(address)

            # Combine detection info with balance data
            result = {
                **detection,
                'balance_data': balance_data
            }

            results.append(result)

            # Summary for this address
            if balance_data['has_balance']:
                print(f"  ✓ Found balances on {len(balance_data['chains'])} chain(s)")
            else:
                print(f"  • No balances found")

        print(f"\n{'='*60}")
        print(f"Balance check complete!")
        total_with_balance = sum(1 for r in results if r['balance_data']['has_balance'])
        print(f"Addresses with balances: {total_with_balance}/{total}")
        print(f"{'='*60}\n")

        return results
