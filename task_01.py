from collections import UserDict
from datetime import datetime, timedelta


class Field:
    """
    Базовий клас для полів запису.

    Args:
        value: Значення поля.
    """

    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    """
    Зберегти ім'я контакту.
    """
    pass


class Phone(Field):
    """
    Зберегти та валідувати телефонний номер контакту.

    Args:
        value (str): Рядок з номером телефону (рівно 10 цифр).

    Raises:
        ValueError: Якщо номер не складається з 10 цифр.
    """

    def __init__(self, value):
        # Перевірити що номер складається рівно з 10 цифр
        if not value.isdigit() or len(value) != 10:
            raise ValueError("Phone number must contain exactly 10 digits.")
        super().__init__(value)


class Birthday(Field):
    """
    Зберегти та валідувати дату народження контакту.

    Args:
        value (str): Рядок дати у форматі DD.MM.YYYY.

    Raises:
        ValueError: Якщо формат дати некоректний.
    """

    def __init__(self, value):
        # Спробувати розібрати рядок як дату у форматі DD.MM.YYYY
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    """
    Зберігати інформацію про контакт: ім'я, список телефонів, день народження.

    Args:
        name (str): Ім'я контакту.
    """

    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        # День народження за замовчуванням відсутній
        self.birthday = None

    def add_phone(self, phone):
        """
        Додати телефонний номер до контакту.

        Args:
            phone (str): Номер телефону (10 цифр).
        """
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        """
        Видалити телефонний номер з контакту.

        Args:
            phone (str): Номер телефону для видалення.

        Raises:
            ValueError: Якщо телефон не знайдено.
        """
        # Знайти об'єкт Phone з відповідним значенням
        phone_obj = self.find_phone(phone)
        if phone_obj is None:
            raise ValueError(f"Phone {phone} not found.")
        self.phones.remove(phone_obj)

    def edit_phone(self, old_phone, new_phone):
        """
        Змінити існуючий телефонний номер.

        Args:
            old_phone (str): Старий номер телефону.
            new_phone (str): Новий номер телефону.

        Raises:
            ValueError: Якщо старий номер не знайдено.
        """
        # Знайти старий номер у списку
        phone_obj = self.find_phone(old_phone)
        if phone_obj is None:
            raise ValueError(f"Phone {old_phone} not found.")
        # Замінити значення на новий номер (Phone валідує сам)
        index = self.phones.index(phone_obj)
        self.phones[index] = Phone(new_phone)

    def find_phone(self, phone):
        """
        Знайти об'єкт Phone за значенням номера.

        Args:
            phone (str): Номер телефону для пошуку.

        Returns:
            Phone | None: Об'єкт Phone або None якщо не знайдено.
        """
        # Перебрати всі телефони та порівняти значення
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday):
        """
        Додати день народження до контакту.

        Args:
            birthday (str): Дата народження у форматі DD.MM.YYYY.
        """
        self.birthday = Birthday(birthday)

    def __str__(self):
        # Сформувати рядок з телефонами
        phones_str = ", ".join(p.value for p in self.phones)
        # Додати день народження якщо він є
        if self.birthday:
            birthday_str = self.birthday.value.strftime("%d.%m.%Y")
            return f"Contact name: {self.name.value}, phones: {phones_str}, birthday: {birthday_str}"
        return f"Contact name: {self.name.value}, phones: {phones_str}"


class AddressBook(UserDict):
    """
    Зберігати та керувати колекцією контактів (записів Record).
    """

    def add_record(self, record):
        """
        Додати запис до адресної книги.

        Args:
            record (Record): Об'єкт запису для додавання.
        """
        self.data[record.name.value] = record

    def find(self, name):
        """
        Знайти запис за ім'ям.

        Args:
            name (str): Ім'я контакту для пошуку.

        Returns:
            Record | None: Знайдений запис або None.
        """
        return self.data.get(name)

    def delete(self, name):
        """
        Видалити запис за ім'ям.

        Args:
            name (str): Ім'я контакту для видалення.

        Raises:
            KeyError: Якщо контакт не знайдено.
        """
        if name not in self.data:
            raise KeyError(f"Contact {name} not found.")
        del self.data[name]

    def get_upcoming_birthdays(self):
        """
        Повернути список контактів з днями народження протягом наступних 7 днів.

        Returns:
            list[dict]: Список словників виду {"name": name, "congratulation_date": date_str}.
        """
        today = datetime.today().date()
        # Кінець діапазону — через 7 днів від сьогодні
        end_date = today + timedelta(days=7)
        upcoming = []

        for record in self.data.values():
            # Пропустити контакти без дня народження
            if record.birthday is None:
                continue

            birthday = record.birthday.value.date()
            # Перенести день народження на поточний рік
            try:
                birthday_this_year = birthday.replace(year=today.year)
            except ValueError:
                # Обробити випадок 29 лютого у невисокосному році
                birthday_this_year = birthday.replace(year=today.year, day=28)

            # Якщо день народження вже минув цього року — взяти наступний рік
            if birthday_this_year < today:
                try:
                    birthday_this_year = birthday.replace(year=today.year + 1)
                except ValueError:
                    birthday_this_year = birthday.replace(year=today.year + 1, day=28)

            # Перевірити чи потрапляє день народження у діапазон 7 днів
            if today <= birthday_this_year <= end_date:
                # Перенести привітання з вихідних на понеділок
                congratulation_date = birthday_this_year
                if congratulation_date.weekday() == 5:
                    # Субота → понеділок
                    congratulation_date = congratulation_date + timedelta(days=2)
                elif congratulation_date.weekday() == 6:
                    # Неділя → понеділок
                    congratulation_date = congratulation_date + timedelta(days=1)

                upcoming.append({
                    "name": record.name.value,
                    "congratulation_date": congratulation_date.strftime("%d.%m.%Y")
                })

        return upcoming


def input_error(func):
    """
    Декоратор для обробки помилок вводу у функціях-обробниках команд.

    Args:
        func: Функція для декорування.

    Returns:
        Callable: Обгортка функції з обробкою помилок.
    """
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except KeyError:
            return "Contact not found."
        except ValueError as e:
            return str(e)
        except IndexError:
            return "Not enough arguments."
    return wrapper


def parse_input(user_input):
    """
    Розбити введений рядок на команду та аргументи.

    Args:
        user_input (str): Рядок, введений користувачем.

    Returns:
        tuple[str, list[str]]: Команда (в нижньому регістрі) та список аргументів.
    """
    # Розбити введений рядок на частини
    parts = user_input.strip().split()
    # Перша частина — команда, решта — аргументи
    command = parts[0].lower()
    args = parts[1:]
    return command, args


@input_error
def add_contact(args, book: AddressBook):
    """
    Додати новий контакт або оновити телефон існуючого.
    Команда: add [ім'я] [телефон]

    Args:
        args (list): Список аргументів [ім'я, телефон].
        book (AddressBook): Адресна книга.

    Returns:
        str: Повідомлення про результат операції.
    """
    # Розпакувати аргументи
    name, phone, *_ = args
    record = book.find(name)
    message = "Contact updated."
    # Якщо контакт не знайдено — створити новий
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Contact added."
    # Додати телефон якщо він наданий
    if phone:
        record.add_phone(phone)
    return message


@input_error
def change_contact(args, book: AddressBook):
    """
    Змінити телефонний номер контакту.
    Команда: change [ім'я] [старий телефон] [новий телефон]

    Args:
        args (list): Список аргументів [ім'я, старий телефон, новий телефон].
        book (AddressBook): Адресна книга.

    Returns:
        str: Повідомлення про результат операції.
    """
    # Розпакувати ім'я та обидва номери телефонів
    name, old_phone, new_phone = args
    record = book.find(name)
    # Перевірити що контакт існує
    if record is None:
        return "Contact not found."
    record.edit_phone(old_phone, new_phone)
    return "Phone updated."


@input_error
def show_phone(args, book: AddressBook):
    """
    Показати телефонні номери контакту.
    Команда: phone [ім'я]

    Args:
        args (list): Список аргументів [ім'я].
        book (AddressBook): Адресна книга.

    Returns:
        str: Рядок з телефонними номерами або повідомлення про відсутність.
    """
    # Отримати ім'я з аргументів
    name = args[0]
    record = book.find(name)
    # Повернути помилку якщо контакт не знайдено
    if record is None:
        return "Contact not found."
    # Зібрати всі номери телефонів у рядок
    phones = ", ".join(p.value for p in record.phones)
    return phones if phones else "No phones saved."


@input_error
def show_all(book: AddressBook):
    """
    Показати всі збережені контакти.
    Команда: all

    Args:
        book (AddressBook): Адресна книга.

    Returns:
        str: Рядок з усіма контактами або повідомлення про відсутність.
    """
    # Перевірити чи є хоч один контакт
    if not book.data:
        return "No contacts saved."
    # Зібрати рядки для кожного запису
    result = []
    for record in book.data.values():
        result.append(str(record))
    return "\n".join(result)


@input_error
def add_birthday(args, book: AddressBook):
    """
    Додати день народження до контакту.
    Команда: add-birthday [ім'я] [DD.MM.YYYY]

    Args:
        args (list): Список аргументів [ім'я, дата].
        book (AddressBook): Адресна книга.

    Returns:
        str: Повідомлення про результат операції.
    """
    # Отримати ім'я та дату народження
    name, birthday = args
    record = book.find(name)
    # Перевірити що контакт існує
    if record is None:
        return "Contact not found."
    record.add_birthday(birthday)
    return "Birthday added."


@input_error
def show_birthday(args, book: AddressBook):
    """
    Показати день народження контакту.
    Команда: show-birthday [ім'я]

    Args:
        args (list): Список аргументів [ім'я].
        book (AddressBook): Адресна книга.

    Returns:
        str: Дата народження або повідомлення про відсутність.
    """
    # Отримати ім'я контакту
    name = args[0]
    record = book.find(name)
    # Перевірити що контакт існує
    if record is None:
        return "Contact not found."
    # Перевірити чи задано день народження
    if record.birthday is None:
        return "Birthday not set."
    return record.birthday.value.strftime("%d.%m.%Y")


@input_error
def birthdays(args, book: AddressBook):
    """
    Показати список контактів з днями народження на наступному тижні.
    Команда: birthdays

    Args:
        args (list): Порожній список аргументів.
        book (AddressBook): Адресна книга.

    Returns:
        str: Список іменинників або повідомлення про відсутність.
    """
    # Отримати список майбутніх іменинників
    upcoming = book.get_upcoming_birthdays()
    # Перевірити чи є іменинники наступного тижня
    if not upcoming:
        return "No birthdays next week."
    # Сформувати рядок для кожного іменинника
    result = []
    for item in upcoming:
        result.append(f"{item['name']}: {item['congratulation_date']}")
    return "\n".join(result)


def main():
    """
    Запустити головний цикл роботи бота-помічника.
    """
    # Створити нову адресну книгу
    book = AddressBook()
    print("Welcome to the assistant bot!")

    while True:
        user_input = input("Enter a command: ")

        # Захистити від порожнього вводу
        if not user_input.strip():
            continue

        # Розібрати команду та аргументи
        command, *args = parse_input(user_input)

        # Обробити команди виходу
        if command in ["close", "exit"]:
            print("Good bye!")
            break

        elif command == "hello":
            print("How can I help you?")

        elif command == "add":
            print(add_contact(args, book))

        elif command == "change":
            print(change_contact(args, book))

        elif command == "phone":
            print(show_phone(args, book))

        elif command == "all":
            print(show_all(book))

        elif command == "add-birthday":
            print(add_birthday(args, book))

        elif command == "show-birthday":
            print(show_birthday(args, book))

        elif command == "birthdays":
            print(birthdays(args, book))

        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
