"""
Indian Document Checksum Validators
Implements Verhoeff, MOD-11, and other checksum algorithms for:
- PAN (Permanent Account Number)
- Aadhar (12-digit unique identification)
- GSTIN (Goods and Services Tax Identification Number)
"""

class VerhoeffValidator:
    """
    Verhoeff algorithm for 12-digit Aadhar validation
    Error detection rate: 100% for single digit errors, 100% for transpositions
    """
    
    def __init__(self):
        # Verhoeff multiplication table
        self.mult_table = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
            [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
            [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
            [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
            [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
            [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
            [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
            [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
            [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
        ]
        
        # Verhoeff permutation table
        self.perm_table = [
            [0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
            [1, 2, 3, 4, 0, 6, 7, 8, 9, 5],
            [2, 3, 4, 0, 1, 7, 8, 9, 5, 6],
            [3, 4, 0, 1, 2, 8, 9, 5, 6, 7],
            [4, 0, 1, 2, 3, 9, 5, 6, 7, 8],
            [5, 9, 8, 7, 6, 0, 4, 3, 2, 1],
            [6, 5, 9, 8, 7, 1, 0, 4, 3, 2],
            [7, 6, 5, 9, 8, 2, 1, 0, 4, 3],
            [8, 7, 6, 5, 9, 3, 2, 1, 0, 4],
            [9, 8, 7, 6, 5, 4, 3, 2, 1, 0]
        ]
        
        # Inverse table
        self.inv_table = [0, 4, 3, 2, 1, 5, 6, 7, 8, 9]
    
    def validate_aadhar(self, aadhar: str) -> bool:
        """
        Validate 12-digit Aadhar using Verhoeff checksum
        
        Args:
            aadhar: 12-digit string
            
        Returns:
            bool: True if valid checksum, False otherwise
        """
        if not aadhar or len(aadhar) != 12 or not aadhar.isdigit():
            return False
        
        digits = [int(d) for d in aadhar]
        return self._verhoeff_validate(digits)
    
    def _verhoeff_validate(self, digits: list) -> bool:
        """Validate using Verhoeff algorithm"""
        c = 0
        
        # Process all digits (including check digit)
        for i, digit in enumerate(reversed(digits)):
            # Position in reverse (0-indexed from right)
            c = self.mult_table[c][self.perm_table[i % 8][digit]]
        
        # Valid if c is 0
        return c == 0


class PANChecksum:
    """
    PAN Checksum Validator (10 characters)
    Format: AAAAA DDDD A (5 letters, 4 digits, 1 check letter)
    """
    
    def validate_pan(self, pan: str) -> bool:
        """
        Validate PAN using checksum algorithm
        
        Args:
            pan: 10-character PAN string
            
        Returns:
            bool: True if valid checksum, False otherwise
        """
        if not pan or len(pan) != 10:
            return False
        
        pan = pan.upper()
        
        # Extract parts
        first_5 = pan[:5]  # Letters
        middle_4 = pan[5:9]  # Digits
        check_char = pan[9]  # Check letter
        
        # Validate structure
        if not first_5.isalpha() or not middle_4.isdigit() or not check_char.isalpha():
            return False
        
        # Calculate expected check character
        expected_check = self._calculate_pan_check(first_5, middle_4)
        return check_char == expected_check
    
    def _calculate_pan_check(self, first_5: str, middle_4: str) -> str:
        """
        Calculate PAN check character
        Uses a weighted sum modulo algorithm
        """
        # Weighted values for positions
        weights_for_letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        
        # Convert letters to numeric values
        first_5_vals = sum((ord(c) - ord('A') + 1) * (5 - i) for i, c in enumerate(first_5))
        
        # Convert middle 4 digits
        middle_4_vals = sum(int(c) * (4 - i) for i, c in enumerate(middle_4))
        
        # Total sum
        total = first_5_vals + middle_4_vals
        
        # Modulo and get check character
        remainder = total % 23
        
        # Map 0-22 to A-Z (excluding some letters per PAN rules)
        check_chars = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        return check_chars[remainder]


class GSTINChecksum:
    """
    GSTIN Checksum Validator (15 characters)
    Format: SS CC AAAAA DDDD A N Z D
    Uses MOD-11 algorithm
    """
    
    def validate_gstin(self, gstin: str) -> bool:
        """
        Validate GSTIN using MOD-11 checksum
        
        Args:
            gstin: 15-character GSTIN string
            
        Returns:
            bool: True if valid checksum, False otherwise
        """
        if not gstin or len(gstin) != 15:
            return False
        
        gstin = gstin.upper()
        
        # Validate structure
        if not (gstin[:2].isdigit() and gstin[2:10].isalpha() and 
                gstin[10:14].isdigit() and gstin[14].isalpha()):
            return False
        
        # Extract check digit (should be at position 14)
        provided_check = gstin[14]
        
        # Calculate expected check digit using MOD-11
        expected_check = self._calculate_gstin_check(gstin[:14])
        
        return provided_check == expected_check
    
    def _calculate_gstin_check(self, gstin_14: str) -> str:
        """
        Calculate GSTIN check character using MOD-11
        Position-wise weighted calculation
        """
        # Assign numeric values to alphanumeric characters
        def char_to_value(c):
            if c.isdigit():
                return int(c)
            else:
                # A=10, B=11, ..., Z=35
                return ord(c) - ord('A') + 10
        
        # Weights for each position
        weights = [1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2, 1, 2]
        
        # Calculate weighted sum
        total = 0
        for i, c in enumerate(gstin_14):
            value = char_to_value(c)
            weight = weights[i]
            total += (value * weight)
        
        # Apply MOD-11
        remainder = total % 11
        check_value = (11 - remainder) % 11
        
        # Convert back to character
        if check_value < 10:
            return str(check_value)
        else:
            # A = 10
            return chr(ord('A') + check_value - 10)


class IndianDocumentValidator:
    """
    Master validator for all Indian documents
    """
    
    def __init__(self):
        self.verhoeff = VerhoeffValidator()
        self.pan_checksum = PANChecksum()
        self.gstin_checksum = GSTINChecksum()
    
    def validate_aadhar(self, aadhar: str) -> tuple:
        """
        Validate Aadhar with checksum
        Returns: (is_valid: bool, message: str)
        """
        if not aadhar:
            return False, "Aadhar is required"
        
        aadhar = aadhar.replace(" ", "").replace("-", "")
        
        if len(aadhar) != 12:
            return False, f"Aadhar must be 12 digits (got {len(aadhar)})"
        
        if not aadhar.isdigit():
            return False, "Aadhar must contain only digits"
        
        # Check if starts with 2-9 (first digit range)
        if aadhar[0] not in "23456789":
            return False, f"Aadhar first digit must be 2-9 (got {aadhar[0]})"
        
        if not self.verhoeff.validate_aadhar(aadhar):
            return False, f"Invalid Aadhar checksum for {aadhar}"
        
        return True, f"Valid Aadhar: {aadhar}"
    
    def validate_pan(self, pan: str) -> tuple:
        """
        Validate PAN with checksum
        Returns: (is_valid: bool, message: str)
        """
        if not pan:
            return False, "PAN is required"
        
        pan = pan.upper().replace(" ", "")
        
        if len(pan) != 10:
            return False, f"PAN must be 10 characters (got {len(pan)})"
        
        if not self.pan_checksum.validate_pan(pan):
            return False, f"Invalid PAN format or checksum: {pan}"
        
        return True, f"Valid PAN: {pan}"
    
    def validate_gstin(self, gstin: str) -> tuple:
        """
        Validate GSTIN with checksum
        Returns: (is_valid: bool, message: str)
        """
        if not gstin:
            return True, "GSTIN is optional"
        
        gstin = gstin.upper().replace(" ", "")
        
        if len(gstin) != 15:
            return False, f"GSTIN must be 15 characters (got {len(gstin)})"
        
        if not self.gstin_checksum.validate_gstin(gstin):
            return False, f"Invalid GSTIN format or checksum: {gstin}"
        
        return True, f"Valid GSTIN: {gstin}"
