import qrcode

# 生成四张二维码
for text in ["SUN", "CLOUD", "START", "STOP"]:
    img = qrcode.make(text)
    img.save(f"qr_{text.lower()}.png")
    print(f"已生成 qr_{text.lower()}.png")