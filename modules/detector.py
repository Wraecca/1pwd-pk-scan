"""
Detection Module
Detects potential private keys and seed phrases in text
"""

import re
from typing import List, Dict, Optional
from config import PRIVATE_KEY_PATTERN, VALID_SEED_PHRASE_LENGTHS, CRYPTO_KEYWORDS


class CryptoDetector:
    """Detects private keys and seed phrases in text"""

    def __init__(self):
        """Initialize the detector"""
        self.private_key_regex = re.compile(PRIVATE_KEY_PATTERN)
        # Load BIP39 wordlist
        self.bip39_wordlist = self._load_bip39_wordlist()

    def _load_bip39_wordlist(self) -> set:
        """
        Load BIP39 English wordlist

        Returns:
            Set of valid BIP39 words
        """
        # Using the mnemonic library's wordlist
        try:
            from mnemonic import Mnemonic
            mnemo = Mnemonic("english")
            return set(mnemo.wordlist)
        except Exception as e:
            print(f"WARNING: Failed to load BIP39 wordlist: {e}")
            return set()

    def _has_crypto_context(self, label: str) -> bool:
        """
        Check if field label suggests crypto-related content

        Args:
            label: Field label to check

        Returns:
            True if label contains crypto keywords
        """
        label_lower = label.lower()
        return any(keyword in label_lower for keyword in CRYPTO_KEYWORDS)

    def detect_private_key(self, text: str, label: str = "") -> Optional[str]:
        """
        Detect if text matches private key pattern

        Args:
            text: Text to check
            label: Field label for context

        Returns:
            Detected private key or None
        """
        if not text or not isinstance(text, str):
            return None

        # Clean the text
        text = text.strip()

        # Check pattern
        if self.private_key_regex.match(text):
            return text

        # Check for private key in multi-line text
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if self.private_key_regex.match(line):
                return line

        return None

    def detect_seed_phrase(self, text: str, label: str = "") -> Optional[List[str]]:
        """
        Detect if text matches seed phrase pattern

        Args:
            text: Text to check
            label: Field label for context

        Returns:
            List of words if valid seed phrase detected, None otherwise
        """
        if not text or not isinstance(text, str):
            return None

        if not self.bip39_wordlist:
            return None

        # Clean and split text
        text = text.strip().lower()
        # Split by spaces, commas, newlines, or tabs
        words = re.split(r'[\s,\n\t]+', text)
        # Filter empty strings
        words = [w for w in words if w]

        # Check if word count matches valid lengths
        if len(words) not in VALID_SEED_PHRASE_LENGTHS:
            return None

        # Check if all words are in BIP39 wordlist
        if all(word in self.bip39_wordlist for word in words):
            return words

        return None

    def scan_field(self, field: Dict[str, str]) -> Dict[str, any]:
        """
        Scan a single field for private keys or seed phrases

        Args:
            field: Dictionary with 'label', 'value', 'section'

        Returns:
            Detection result dictionary
        """
        label = field.get('label', '')
        value = field.get('value', '')
        section = field.get('section', '')

        result = {
            'label': label,
            'section': section,
            'has_crypto_context': self._has_crypto_context(label),
            'detection_type': None,
            'detected_value': None
        }

        # Try to detect private key first
        private_key = self.detect_private_key(value, label)
        if private_key:
            result['detection_type'] = 'private_key'
            result['detected_value'] = private_key
            return result

        # Try to detect seed phrase
        seed_phrase = self.detect_seed_phrase(value, label)
        if seed_phrase:
            result['detection_type'] = 'seed_phrase'
            result['detected_value'] = seed_phrase
            return result

        return result

    def scan_item(self, item: Dict[str, any]) -> List[Dict[str, any]]:
        """
        Scan all fields in an item

        Args:
            item: Item dictionary with 'fields' list

        Returns:
            List of detection results (only positive detections)
        """
        detections = []
        fields = item.get('fields', [])

        for field in fields:
            result = self.scan_field(field)
            # Only include if something was detected
            if result['detection_type']:
                # Add item metadata
                result['item_id'] = item.get('id')
                result['item_title'] = item.get('title')
                result['vault'] = item.get('vault')
                result['category'] = item.get('category')
                detections.append(result)

        return detections

    def scan_all_items(self, items: List[Dict[str, any]]) -> List[Dict[str, any]]:
        """
        Scan all items for private keys and seed phrases

        Args:
            items: List of items from 1Password

        Returns:
            List of all detections across all items
        """
        all_detections = []
        total = len(items)

        print(f"\nScanning for private keys and seed phrases...")

        for idx, item in enumerate(items, 1):
            if idx % 10 == 0 or idx == total:
                print(f"  Progress: {idx}/{total}", end='\r')

            detections = self.scan_item(item)
            all_detections.extend(detections)

        print(f"\n  Found {len(all_detections)} potential matches")

        return all_detections
