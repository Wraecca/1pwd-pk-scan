"""
Reporting Module
Generates formatted reports of scan results
"""

import json
from typing import List, Dict
from datetime import datetime


class Reporter:
    """Generates reports from scan results"""

    def __init__(self):
        """Initialize the reporter"""
        pass

    def format_balance(self, value: float) -> str:
        """
        Format balance value for display

        Args:
            value: Balance value

        Returns:
            Formatted string
        """
        if value == 0:
            return "0"
        elif value < 0.000001:
            return f"{value:.10f}"
        elif value < 1:
            return f"{value:.6f}"
        else:
            return f"{value:,.4f}"

    def print_summary(self, results: List[Dict[str, any]]):
        """
        Print summary of scan results to console

        Args:
            results: List of results with balance data
        """
        print("\n" + "="*70)
        print("SCAN RESULTS SUMMARY")
        print("="*70)

        if not results:
            print("\nNo private keys or seed phrases detected.")
            return

        # Count statistics
        total_detected = len(results)
        with_balance = sum(1 for r in results if r.get('balance_data', {}).get('has_balance', False))
        private_keys = sum(1 for r in results if r.get('detection_type') == 'private_key')
        seed_phrases = sum(1 for r in results if r.get('detection_type') == 'seed_phrase')

        print(f"\nTotal Detections: {total_detected}")
        print(f"  - Private Keys: {private_keys}")
        print(f"  - Seed Phrases: {seed_phrases}")
        print(f"\nAddresses with Balances: {with_balance}/{total_detected}")

        # Detailed results
        print("\n" + "="*70)
        print("DETAILED RESULTS")
        print("="*70)

        for idx, result in enumerate(results, 1):
            self._print_result(idx, result)

    def _print_result(self, idx: int, result: Dict[str, any]):
        """
        Print a single result

        Args:
            idx: Result number
            result: Result dictionary
        """
        print(f"\n[{idx}] {result.get('item_title', 'Unknown')}")
        print(f"    Vault: {result.get('vault', 'Unknown')}")
        print(f"    Field: {result.get('label', 'Unknown')} ({result.get('section', 'default')})")
        print(f"    Type: {result.get('detection_type', 'unknown').replace('_', ' ').title()}")

        # Derivation info for seed phrases
        if result.get('derivation_info'):
            info = result['derivation_info']
            print(f"    Words: {info.get('word_count', 0)}")
            print(f"    Path: {info.get('path', 'N/A')}")

        # Address
        address = result.get('address', 'Unknown')
        print(f"    Address: {address}")

        # Balance data
        balance_data = result.get('balance_data', {})
        if not balance_data.get('has_balance', False):
            print(f"    Status: No balances found")
            return

        print(f"    Status: ✓ HAS BALANCES")
        print(f"\n    Balances:")

        # Chain-by-chain breakdown
        chains = balance_data.get('chains', {})
        for chain_name, chain_data in chains.items():
            print(f"\n      {chain_name.upper()}:")

            # ETH balance
            eth_balance = chain_data.get('eth_balance', 0)
            if eth_balance > 0:
                print(f"        ETH: {self.format_balance(eth_balance)}")

            # Token balances
            tokens = chain_data.get('tokens', {})
            for token_symbol, balance in tokens.items():
                print(f"        {token_symbol}: {self.format_balance(balance)}")

        # Total ETH across chains
        total_eth = balance_data.get('total_eth', 0)
        if total_eth > 0:
            print(f"\n    Total ETH (all chains): {self.format_balance(total_eth)}")

    def save_json_report(self, results: List[Dict[str, any]], output_file: str):
        """
        Save results to JSON file

        Args:
            results: List of results with balance data
            output_file: Output file path
        """
        report = {
            'timestamp': datetime.now().isoformat(),
            'total_detections': len(results),
            'addresses_with_balance': sum(1 for r in results if r.get('balance_data', {}).get('has_balance', False)),
            'results': []
        }

        # Sanitize results for JSON (remove sensitive data, keep only metadata)
        for result in results:
            sanitized = {
                'item_id': result.get('item_id'),
                'item_title': result.get('item_title'),
                'vault': result.get('vault'),
                'category': result.get('category'),
                'label': result.get('label'),
                'section': result.get('section'),
                'detection_type': result.get('detection_type'),
                'address': result.get('address'),
                'derivation_info': result.get('derivation_info'),
                'balance_data': result.get('balance_data')
            }
            report['results'].append(sanitized)

        try:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"\nJSON report saved to: {output_file}")
        except Exception as e:
            print(f"\nERROR: Failed to save JSON report: {e}")

    def generate_report(self, results: List[Dict[str, any]], output_json: str = None):
        """
        Generate complete report

        Args:
            results: List of results with balance data
            output_json: Optional JSON output file path
        """
        # Print summary to console
        self.print_summary(results)

        # Save JSON if requested
        if output_json:
            self.save_json_report(results, output_json)

        print("\n" + "="*70)
        print("SCAN COMPLETE")
        print("="*70)
        print("\nREMINDER: This tool has detected and validated private keys/seed phrases")
        print("in your 1Password vault. Please ensure these are stored securely.")
        print("\nSecurity Tips:")
        print("  • Never share your private keys or seed phrases")
        print("  • Consider rotating keys if they've been exposed")
        print("  • Use hardware wallets for large holdings")
        print("  • Enable 2FA on all crypto accounts")
        print("="*70 + "\n")
