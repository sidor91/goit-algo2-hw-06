import mmh3

class BloomFilter:
    def __init__(self, size, num_hashes):
        self.size = size
        self.num_hashes = num_hashes
        # Використовуємо bytearray для мінімізації витрат пам'яті
        self.bit_array = bytearray(size)

    def add(self, item):
        # Приводимо до рядка, щоб уникнути помилок хешування
        item_str = str(item)
        for i in range(self.num_hashes):
            # Хешуємо та отримуємо індекс
            index = mmh3.hash(item_str, i) % self.size
            self.bit_array[index] = 1

    def contains(self, item):
        item_str = str(item)
        for i in range(self.num_hashes):
            index = mmh3.hash(item_str, i) % self.size
            # Якщо хоча б один біт дорівнює 0, елемента точно немає
            if self.bit_array[index] == 0:
                return False
        # Якщо всі перевірені біти дорівнюють 1, елемент МОЖЛИВО є
        return True


def check_password_uniqueness(bloom, passwords):
    results = {}
    for password in passwords:
        # Перевірка на порожні або некоректні значення (наприклад, None)
        if password is None or not str(password).strip():
            results[str(password)] = "некоректне значення"
            continue

        # Визначаємо статус за допомогою фільтра Блума
        if bloom.contains(password):
            results[password] = "вже використаний"
        else:
            results[password] = "унікальний"

    return results


if __name__ == "__main__":
    # Ініціалізація фільтра Блума
    bloom = BloomFilter(size=1000, num_hashes=3)

    # Додавання існуючих паролів
    existing_passwords = ["password123", "admin123", "qwerty123"]
    for password in existing_passwords:
        bloom.add(password)

    # Перевірка нових паролів
    new_passwords_to_check = ["password123", "newpassword", "admin123", "guest"]
    results = check_password_uniqueness(bloom, new_passwords_to_check)

    # Виведення результатів
    for password, status in results.items():
        # Використовуємо тире (—) для ідеального збігу з прикладом результату
        print(f"Пароль '{password}' — {status}.")
