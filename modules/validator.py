"""
Validation Module
Validates private keys and seed phrases, derives Ethereum addresses
"""

import sys
from typing import Optional, List, Dict
from eth_account import Account
from config import ETH_DERIVATION_PATH


class CryptoValidator:
    """Validates crypto keys and derives addresses"""

    def __init__(self):
        """Initialize the validator"""
        # Enable unaudited HD wallet features for derivation
        Account.enable_unaudited_hdwallet_features()

    def validate_and_derive_from_private_key(self, private_key: str) -> Optional[str]:
        """
        Validate private key and derive Ethereum address

        Args:
            private_key: Private key string (with or without 0x prefix)

        Returns:
            Ethereum address if valid, None otherwise
        """
        try:
            # Ensure 0x prefix
            if not private_key.startswith('0x'):
                private_key = '0x' + private_key

            # Validate and derive address
            account = Account.from_key(private_key)
            return account.address

        except Exception:
            # Invalid private key
            return None

    def validate_and_derive_from_seed_phrase(self, words: List[str]) -> Optional[Dict[str, any]]:
        """
        Validate seed phrase and derive Ethereum address

        Args:
            words: List of seed phrase words

        Returns:
            Dictionary with address and derivation info if valid, None otherwise
        """
        try:
            from mnemonic import Mnemonic

            # Join words
            mnemonic_phrase = ' '.join(words)

            # Validate mnemonic
            mnemo = Mnemonic("english")
            if not mnemo.check(mnemonic_phrase):
                return None

            # Derive account using BIP44 path for Ethereum
            account = Account.from_mnemonic(
                mnemonic_phrase,
                account_path=ETH_DERIVATION_PATH
            )

            return {
                'address': account.address,
                'derivation_path': ETH_DERIVATION_PATH,
                'word_count': len(words)
            }

        except Exception:
            # Invalid seed phrase or derivation failed
            return None

    def validate_detection(self, detection: Dict[str, any]) -> Optional[Dict[str, any]]:
        """
        Validate a detection and derive address

        Args:
            detection: Detection dictionary from detector module

        Returns:
            Validated detection with address, or None if invalid
        """
        detection_type = detection.get('detection_type')
        detected_value = detection.get('detected_value')

        if not detection_type or not detected_value:
            return None

        result = {
            'item_id': detection.get('item_id'),
            'item_title': detection.get('item_title'),
            'vault': detection.get('vault'),
            'category': detection.get('category'),
            'label': detection.get('label'),
            'section': detection.get('section'),
            'detection_type': detection_type,
            'address': None,
            'derivation_info': None
        }

        if detection_type == 'private_key':
            address = self.validate_and_derive_from_private_key(detected_value)
            if address:
                result['address'] = address
                return result

        elif detection_type == 'seed_phrase':
            derivation = self.validate_and_derive_from_seed_phrase(detected_value)
            if derivation:
                result['address'] = derivation['address']
                result['derivation_info'] = {
                    'path': derivation['derivation_path'],
                    'word_count': derivation['word_count']
                }
                return result

        return None

    def validate_all_detections(self, detections: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """
        Validate all detections and derive addresses

        Args:
            detections: List of detections from detector

        Returns:
            List of validated detections with addresses
        """
        validated = []
        total = len(detections)

        print(f"\nValidating {total} detections...")

        for idx, detection in enumerate(detections, 1):
            if idx % 10 == 0 or idx == total:
                print(f"  Progress: {idx}/{total}", end='\r')

            result = self.validate_detection(detection)
            if result:
                validated.append(result)

        print(f"\n  Successfully validated {len(validated)} addresses")

        # Zero out sensitive data from memory
        # Note: Python doesn't guarantee memory is overwritten, but we try
        for detection in detections:
            if 'detected_value' in detection:
                detection['detected_value'] = None

        return validated
