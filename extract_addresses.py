#!/usr/bin/env python3
"""
Extract addresses from balances.csv and output as comma-separated string
"""

import csv
import sys


def extract_addresses(csv_file):
    """
    Extract all addresses from CSV and format as comma-separated string

    Args:
        csv_file: Path to balances.csv
    """
    try:
        addresses = []

        with open(csv_file, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                address = row.get('address', '').strip()
                if address:
                    addresses.append(address)

        if addresses:
            # Create comma-separated string
            address_string = ','.join(addresses)

            print(f"Extracted {len(addresses)} addresses\n")
            print("Comma-separated addresses:")
            print("=" * 80)
            print(address_string)
            print("=" * 80)

            # Also save to file
            output_file = 'addresses.txt'
            with open(output_file, 'w') as f:
                f.write(address_string)

            print(f"\n✓ Also saved to: {output_file}")

        else:
            print("No addresses found in CSV")
            sys.exit(1)

    except FileNotFoundError:
        print(f"ERROR: File '{csv_file}' not found")
        sys.exit(1)
    except Exception as e:
        print(f"ERROR: {e}")
        sys.exit(1)


if __name__ == '__main__':
    csv_file = 'balances.csv'

    if len(sys.argv) > 1:
        csv_file = sys.argv[1]

    extract_addresses(csv_file)
