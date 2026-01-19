import qrcode
import io

try:
    img = qrcode.make("test")
    print("QR Code Generated!")
except Exception as e:
    print(f"QR Error: {e}")
