"""Tests for the rfind guard in capture_serial boot-banner parsing."""


def _extract_boot_banner(text: str) -> str:
    """Reproduce the boot-banner extraction logic from capture_serial.py."""
    start = text.rfind("(", 0, text.index("_RESET),boot:"))
    if start == -1:
        start = 0
    return text[start:]


def test_normal_banner():
    """Normal ESP32 boot banner with '(' before '_RESET),boot:'."""
    text = "rst:0x1 (POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)"
    result = _extract_boot_banner(text)
    assert result.startswith("(POWERON_RESET),boot:")


def test_corrupted_no_paren():
    """Stale bytes corrupt the banner so no '(' appears before '_RESET),boot:'.

    Before the fix, rfind returned -1 and text[-1:] silently dropped
    the entire line except its last character.
    """
    text = "garbage_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)"
    result = _extract_boot_banner(text)
    # Must keep the full line, not just the last char
    assert result == text
    assert len(result) > 1


def test_stale_prefix_with_paren():
    """Stale bytes before a valid banner still strip correctly."""
    text = "\xff\xfe(POWERON_RESET),boot:0x13 (SPI_FAST_FLASH_BOOT)"
    result = _extract_boot_banner(text)
    assert result.startswith("(POWERON_RESET),boot:")
