#!/usr/bin/env python3
"""
1Password Private Key Scanner
Securely scans 1Password vaults for private keys and seed phrases,
then checks their balances across multiple blockchains.
"""

import os
import sys
import argparse
from dotenv import load_dotenv

# Import modules
from modules.op_client import OnePasswordClient
from modules.detector import CryptoDetector
from modules.validator import CryptoValidator
from modules.blockchain import BlockchainChecker
from modules.reporter import Reporter


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description='Scan 1Password for cryptocurrency private keys and seed phrases'
    )
    parser.add_argument(
        '--vault',
        help='Specific vault ID or name to scan (default: all vaults)',
        default=None
    )
    parser.add_argument(
        '--output',
        help='Output JSON file path (optional)',
        default=None
    )
    parser.add_argument(
        '--skip-balance-check',
        help='Skip blockchain balance checking',
        action='store_true'
    )

    args = parser.parse_args()

    # Load environment variables
    load_dotenv()

    # Check for Alchemy API key (required for balance checking)
    alchemy_api_key = os.getenv('ALCHEMY_API_KEY')
    if not alchemy_api_key and not args.skip_balance_check:
        print("ERROR: ALCHEMY_API_KEY not found in environment")
        print("Please set it in .env file or use --skip-balance-check flag")
        sys.exit(1)

    print("\n" + "="*70)
    print("1PASSWORD PRIVATE KEY SCANNER")
    print("="*70)
    print("\nThis tool will securely scan your 1Password vaults for:")
    print("  • Ethereum private keys (64-character hexadecimal)")
    print("  • BIP39 seed phrases (12/15/18/21/24 words)")
    print("\nThen check balances across major L1/L2 chains:")
    print("  • Ethereum, Arbitrum, Optimism, Base, Polygon")
    print("\n" + "="*70)

    # Initialize components
    print("\nInitializing...")

    try:
        # 1Password client
        op_client = OnePasswordClient()
        print("✓ 1Password CLI connected")

        # Detector
        detector = CryptoDetector()
        print("✓ Detection engine initialized")

        # Validator
        validator = CryptoValidator()
        print("✓ Validation engine initialized")

        # Blockchain checker (if not skipped)
        blockchain_checker = None
        if not args.skip_balance_check:
            blockchain_checker = BlockchainChecker(alchemy_api_key)
            print("✓ Blockchain checker initialized")

        # Reporter
        reporter = Reporter()
        print("✓ Reporter initialized")

    except Exception as e:
        print(f"\nERROR during initialization: {e}")
        sys.exit(1)

    # Step 1: Scan 1Password vault
    print("\n" + "="*70)
    print("STEP 1: SCANNING 1PASSWORD VAULT")
    print("="*70)

    try:
        items = op_client.scan_vault(args.vault)
        if not items:
            print("\nNo items found in vault(s)")
            sys.exit(0)
    except Exception as e:
        print(f"\nERROR scanning vault: {e}")
        sys.exit(1)

    # Step 2: Detect private keys and seed phrases
    print("\n" + "="*70)
    print("STEP 2: DETECTING PRIVATE KEYS AND SEED PHRASES")
    print("="*70)

    try:
        detections = detector.scan_all_items(items)
        if not detections:
            print("\nNo private keys or seed phrases detected.")
            print("\n" + "="*70)
            print("SCAN COMPLETE - No matches found")
            print("="*70 + "\n")
            sys.exit(0)
    except Exception as e:
        print(f"\nERROR during detection: {e}")
        sys.exit(1)

    # Step 3: Validate and derive addresses
    print("\n" + "="*70)
    print("STEP 3: VALIDATING AND DERIVING ADDRESSES")
    print("="*70)

    try:
        validated = validator.validate_all_detections(detections)
        if not validated:
            print("\nNo valid private keys or seed phrases found.")
            print("\n" + "="*70)
            print("SCAN COMPLETE - No valid matches")
            print("="*70 + "\n")
            sys.exit(0)
    except Exception as e:
        print(f"\nERROR during validation: {e}")
        sys.exit(1)

    # Step 4: Check blockchain balances (optional)
    results = validated

    if not args.skip_balance_check:
        print("\n" + "="*70)
        print("STEP 4: CHECKING BLOCKCHAIN BALANCES")
        print("="*70)

        try:
            results = blockchain_checker.check_all_addresses(validated)
        except Exception as e:
            print(f"\nERROR checking balances: {e}")
            print("Continuing with validation results only...")
            # Add empty balance data
            for item in results:
                if 'balance_data' not in item:
                    item['balance_data'] = {
                        'address': item.get('address'),
                        'chains': {},
                        'total_eth': 0.0,
                        'has_balance': False
                    }
    else:
        print("\n(Skipping balance check as requested)")
        # Add empty balance data
        for item in results:
            item['balance_data'] = {
                'address': item.get('address'),
                'chains': {},
                'total_eth': 0.0,
                'has_balance': False
            }

    # Step 5: Generate report
    print("\n" + "="*70)
    print("STEP 5: GENERATING REPORT")
    print("="*70)

    try:
        reporter.generate_report(results, args.output)
    except Exception as e:
        print(f"\nERROR generating report: {e}")
        sys.exit(1)


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nScan interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        sys.exit(1)
