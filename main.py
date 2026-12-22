from pathlib import Path


def encrypt(data, key):
    return bytes(
        (value + key[i % len(key)]) % 256
        for i, value in enumerate(data)
    )


def decrypt(data, key):
    return bytes(
        (value - key[i % len(key)]) % 256
        for i, value in enumerate(data)
    )


key = "Tymchenko".encode("utf-8")

data = Path("personal.txt.txt").read_bytes()

encrypted = encrypt(data, key)
decrypted = decrypt(encrypted, key)

print("Шифрування виконано.")
print("Розмір даних:", len(encrypted), "байт")
print("Розшифрування виконано.")
print("Дані збігаються:", data == decrypted)

from PIL import Image

image = Image.open("image.png").convert("RGB")

width, height = image.size
capacity = width * height * 3 // 8

print("\nДругий рівень захисту")
print("Розмір зображення:", width, "x", height)
print("Місткість LSB:", capacity, "байт")
print("Розмір зашифрованих даних:", len(encrypted), "байт")
print("Достатньо місця:", capacity >= len(encrypted))

pixel = image.getpixel((0, 0))

r, g, b = pixel
bit = 0

new_r = (r & 254) | bit

result = image.copy()
result.putpixel((0, 0), (new_r, g, b))
result.save("protected_image.png")

saved = Image.open("protected_image.png")
extracted_bit = saved.getpixel((0, 0))[0] & 1

print("\nТестування методу LSB")
print("Початковий піксель:", pixel)
print("Змінений піксель:", (new_r, g, b))
print("Вбудований біт:", bit)
print("Отриманий біт:", extracted_bit)
print("Перевірка:", bit == extracted_bit)

test_byte = encrypted[0]
demo = image.copy()

for i in range(8):
    r, g, b = demo.getpixel((i, 0))
    bit = (test_byte >> (7 - i)) & 1
    demo.putpixel((i, 0), ((r & 254) | bit, g, b))

demo.save("combined_demo.png")

restored = Image.open("combined_demo.png")
value = 0

for i in range(8):
    bit = restored.getpixel((i, 0))[0] & 1
    value = (value << 1) | bit

decoded = decrypt(bytes([value]), key)

print("\nКомбінований захист")
print("Зашифрований байт:", test_byte)
print("Відновлений байт:", value)
print("Перевірка LSB:", value == test_byte)
print("Перевірка розшифрування:", decoded == data[:1])

wrong_key = "WrongKey".encode("utf-8")
wrong_data = decrypt(encrypted, wrong_key)

print("\nТестування надійності захисту")
print("Правильний ключ:", decrypt(encrypted, key) == data)
print("Неправильний ключ:", wrong_data == data)
import hashlib

damaged = bytearray(encrypted)
damaged[0] ^= 1

original_hash = hashlib.sha256(data).hexdigest()
restored_hash = hashlib.sha256(decrypted).hexdigest()
damaged_hash = hashlib.sha256(
    decrypt(damaged, key)
).hexdigest()

print("\nПеревірка цілісності даних")
print("Початковий SHA-256:", original_hash)
print("Відновлений SHA-256:", restored_hash)
print("Цілісність збережено:", original_hash == restored_hash)
print("Пошкодження виявлено:", original_hash != damaged_hash)

Path("restored.txt").write_bytes(decrypted)

restored_data = Path("restored.txt").read_bytes()

print("\nВідновлення початкового файлу")
print("Файл створено: restored.txt")
print("Розмір:", len(restored_data), "байт")
print("Файли ідентичні:", restored_data == data)

Path("encrypted.bin").write_bytes(encrypted)

loaded = Path("encrypted.bin").read_bytes()
recovered = decrypt(loaded, key)

Path("final_restored.txt").write_bytes(recovered)

print("\nКомплексне тестування")
print("Зашифровано:", len(loaded), "байт")
print("Відновлено:", len(recovered), "байт")
print("Дані ідентичні:", recovered == data)
print("SHA-256 збігається:",
      hashlib.sha256(recovered).digest() ==
      hashlib.sha256(data).digest())

from PIL import ImageChops

original = Image.open("image.png").convert("RGB")
modified = Image.open("combined_demo.png").convert("RGB")

difference = ImageChops.difference(original, modified)

changed_pixels = sum(
    pixel != (0, 0, 0)
for pixel in difference.get_flattened_data()
)

total_pixels = original.width * original.height

print("\nПорівняння зображень")
print("Загальна кількість пікселів:", total_pixels)
print("Кількість змінених пікселів:", changed_pixels)
print(f"Частка змінених пікселів: "
      f"{changed_pixels / total_pixels * 100:.6f}%")
print("Розміри збігаються:",
      original.size == modified.size)