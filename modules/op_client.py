"""
1Password Client Module
Handles secure interaction with 1Password CLI
"""

import json
import subprocess
import sys
from typing import List, Dict, Any


class OnePasswordClient:
    """Client for interacting with 1Password CLI"""

    def __init__(self):
        """Initialize the 1Password client"""
        self._check_cli_installed()

    def _check_cli_installed(self):
        """Check if 1Password CLI is installed"""
        try:
            subprocess.run(
                ['op', '--version'],
                capture_output=True,
                check=True,
                timeout=5
            )
        except (subprocess.CalledProcessError, FileNotFoundError):
            print("ERROR: 1Password CLI is not installed or not in PATH")
            print("Please install from: https://developer.1password.com/docs/cli/get-started/")
            sys.exit(1)
        except subprocess.TimeoutExpired:
            print("ERROR: 1Password CLI command timed out")
            sys.exit(1)

    def list_vaults(self) -> List[Dict[str, Any]]:
        """
        List all accessible vaults

        Returns:
            List of vault dictionaries with id and name
        """
        try:
            result = subprocess.run(
                ['op', 'vault', 'list', '--format=json'],
                capture_output=True,
                check=True,
                text=True,
                timeout=30
            )
            return json.loads(result.stdout)
        except subprocess.CalledProcessError as e:
            print(f"ERROR: Failed to list vaults: {e.stderr}")
            return []
        except json.JSONDecodeError:
            print("ERROR: Failed to parse vault list response")
            return []
        except subprocess.TimeoutExpired:
            print("ERROR: Vault list command timed out")
            return []

    def list_items(self, vault_id: str = None) -> List[Dict[str, Any]]:
        """
        List all items in a vault or all vaults

        Args:
            vault_id: Optional vault ID to filter items

        Returns:
            List of item dictionaries
        """
        try:
            cmd = ['op', 'item', 'list', '--format=json']
            if vault_id:
                cmd.extend(['--vault', vault_id])

            result = subprocess.run(
                cmd,
                capture_output=True,
                check=True,
                text=True,
                timeout=60
            )
            return json.loads(result.stdout)
        except subprocess.CalledProcessError as e:
            print(f"ERROR: Failed to list items: {e.stderr}")
            return []
        except json.JSONDecodeError:
            print("ERROR: Failed to parse item list response")
            return []
        except subprocess.TimeoutExpired:
            print("ERROR: Item list command timed out")
            return []

    def get_item(self, item_id: str, vault_id: str = None) -> Dict[str, Any]:
        """
        Get full details of a specific item

        Args:
            item_id: The item ID to retrieve
            vault_id: Optional vault ID (required for service accounts)

        Returns:
            Item dictionary with all fields
        """
        try:
            cmd = ['op', 'item', 'get', item_id, '--format=json']
            if vault_id:
                cmd.extend(['--vault', vault_id])

            result = subprocess.run(
                cmd,
                capture_output=True,
                check=True,
                text=True,
                timeout=30
            )
            return json.loads(result.stdout)
        except subprocess.CalledProcessError as e:
            # Silently skip items that can't be accessed
            return {}
        except json.JSONDecodeError:
            return {}
        except subprocess.TimeoutExpired:
            return {}

    def extract_text_fields(self, item: Dict[str, Any]) -> List[Dict[str, str]]:
        """
        Extract all text fields from an item

        Args:
            item: Item dictionary from 1Password

        Returns:
            List of dictionaries with 'label', 'value', and 'section' keys
        """
        fields = []

        # Extract from fields array
        if 'fields' in item:
            for field in item['fields']:
                if field.get('type') in ['STRING', 'CONCEALED', 'EMAIL', 'URL']:
                    value = field.get('value', '')
                    if value and isinstance(value, str):
                        fields.append({
                            'label': field.get('label', field.get('id', 'unknown')),
                            'value': value,
                            'section': field.get('section', {}).get('label', 'default')
                        })

        # Extract from notes
        if 'notes' in item and item['notes']:
            fields.append({
                'label': 'notes',
                'value': item['notes'],
                'section': 'notes'
            })

        return fields

    def scan_vault(self, vault_id: str = None) -> List[Dict[str, Any]]:
        """
        Scan a vault and extract all text fields from all items

        Args:
            vault_id: Optional vault ID to scan (None for all vaults)

        Returns:
            List of dictionaries with item metadata and extracted fields
        """
        # If no vault specified, scan all vaults
        if vault_id is None:
            vaults = self.list_vaults()
            if not vaults:
                print("\nERROR: No accessible vaults found")
                print("HINT: When using a service account, ensure it has access to at least one vault")
                return []

            print(f"\nFound {len(vaults)} accessible vault(s)")
            all_results = []

            for vault in vaults:
                vault_name = vault.get('name', 'Unknown')
                vault_id_current = vault.get('id')
                print(f"\nScanning vault: {vault_name}")
                vault_results = self._scan_single_vault(vault_id_current)
                all_results.extend(vault_results)

            return all_results
        else:
            # Scan specific vault
            return self._scan_single_vault(vault_id)

    def _scan_single_vault(self, vault_id: str) -> List[Dict[str, Any]]:
        """
        Scan a single vault and extract all text fields

        Args:
            vault_id: Vault ID to scan

        Returns:
            List of dictionaries with item metadata and extracted fields
        """
        items = self.list_items(vault_id)
        results = []

        total = len(items)
        print(f"  Found {total} items in vault")

        for idx, item_summary in enumerate(items, 1):
            item_id = item_summary.get('id')
            if not item_id:
                continue

            # Progress indicator
            if idx % 10 == 0 or idx == total:
                print(f"  Progress: {idx}/{total}", end='\r')

            # Get full item details (pass vault_id for service accounts)
            item_details = self.get_item(item_id, vault_id)
            if not item_details:
                continue

            # Extract text fields
            fields = self.extract_text_fields(item_details)
            if not fields:
                continue

            results.append({
                'id': item_id,
                'title': item_details.get('title', 'Untitled'),
                'vault': item_details.get('vault', {}).get('name', 'Unknown'),
                'category': item_details.get('category', 'UNKNOWN'),
                'fields': fields
            })

        print(f"\n  Extracted fields from {len(results)} items")
        return results
