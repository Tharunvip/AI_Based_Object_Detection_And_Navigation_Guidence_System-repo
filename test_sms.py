# ============================================================
#  test_sms.py  –  Test the Emergency Email (SMTP) System
# ============================================================
"""
Sends a test emergency email using the same SMTP pathway
as emergency.py to verify the configuration works.
"""

from emergency import send_emergency_sos


def test_emergency_email():
    print("Testing Emergency Email (SMTP) System...")
    success = send_emergency_sos()
    if success:
        print("\nSUCCESS! Emergency email was sent.")
    else:
        print("\nFAILED! Check your SMTP credentials and network connection.")


if __name__ == "__main__":
    test_emergency_email()
