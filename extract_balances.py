#!/usr/bin/env python3
"""
Extract addresses with balances from results.json and export to CSV
"""

import json
import csv
import sys


def extract_balances_to_csv(input_file, output_file):
    """
    Extract items with balances from JSON and save to CSV

    Args:
        input_file: Path to results.json
        output_file: Path to output CSV file
    """
    try:
        # Read JSON file
        with open(input_file, 'r') as f:
            data = json.load(f)

        results = data.get('results', [])

        # Filter items with balances and extract required fields
        csv_data = []
        seen_addresses = set()  # To deduplicate addresses

        for item in results:
            balance_data = item.get('balance_data', {})
            if balance_data.get('has_balance', False):
                address = item.get('address', '')

                # Skip if we've already seen this address (same address from private key + seed phrase)
                if address in seen_addresses:
                    continue

                seen_addresses.add(address)

                csv_data.append({
                    'item_title': item.get('item_title', ''),
                    'address': address,
                    'total_eth': balance_data.get('total_eth', 0.0),
                    'vault': item.get('vault', ''),
                    'detection_type': item.get('detection_type', ''),
                })

        # Sort by total_eth descending
        csv_data.sort(key=lambda x: x['total_eth'], reverse=True)

        # Write to CSV
        if csv_data:
            with open(output_file, 'w', newline='') as f:
                fieldnames = ['item_title', 'address', 'total_eth', 'vault', 'detection_type']
                writer = csv.DictWriter(f, fieldnames=fieldnames)

                writer.writeheader()
                writer.writerows(csv_data)

            print(f"✓ Extracted {len(csv_data)} unique addresses with balances")
            print(f"✓ CSV saved to: {output_file}")

            # Print summary
            total_value = sum(item['total_eth'] for item in csv_data)
            print(f"\nSummary:")
            print(f"  Total addresses with balance: {len(csv_data)}")
            print(f"  Total ETH across all addresses: {total_value:.6f}")

            # Top 5 by balance
            print(f"\nTop 5 by balance:")
            for i, item in enumerate(csv_data[:5], 1):
                print(f"  {i}. {item['item_title'][:40]:<40} {item['total_eth']:.6f} ETH")
        else:
            print("No addresses with balances found")
            sys.exit(1)

    except FileNotFoundError:
        print(f"ERROR: Input file '{input_file}' not found")
        sys.exit(1)
    except json.JSONDecodeError:
        print(f"ERROR: Invalid JSON in '{input_file}'")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == '__main__':
    input_file = 'results.json'
    output_file = 'balances.csv'

    if len(sys.argv) > 1:
        input_file = sys.argv[1]
    if len(sys.argv) > 2:
        output_file = sys.argv[2]

    print(f"Extracting balances from {input_file}...\n")
    extract_balances_to_csv(input_file, output_file)
