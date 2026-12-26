# Coffee Lab

Учебный сайт для заказа кофе и печенья с самовывозом. Покупатель выбирает напиток и добавки, видит сумму со скидкой и отслеживает готовность заказа.

[Презентация в PDF](Coffee_Lab_Final_8.pdf) · [Скачать PowerPoint](Coffee_Lab_Final_8.pptx)

![Coffee Lab. Покупатель оформляет заказ, администратор меняет статус, покупатель получает уведомления](coffee-lab.gif)

В демонстрации покупатель заказывает два латте с шоколадным сиропом и шоколадное печенье. С учётом скидки 15% заказ стоит 3 400 ₸. Администратор отмечает готовность и выдачу заказа.

## Возможности V6

- В меню 5 напитков, 2 вида печенья и 4 добавки. Количество можно менять в меню и корзине.
- Интерфейс доступен на казахском, русском и английском языках.
- При оформлении можно выбрать один из 5 филиалов и скидку 10% или 15%.
- Администратор меняет статус заказа. Покупатель получает уведомления.
- Beanie отвечает на частые вопросы о заказах, скидках и оплате.

Kaspi, банковская карта и Apple Pay работают в демонстрационном режиме. Деньги не списываются. Не вводите настоящие данные карты. Адреса филиалов учебные.

## Шесть паттернов проектирования

| Паттерн | Применение |
|---|---|
| Factory Method | Создаёт напитки и печенье через общий интерфейс |
| Decorator | Добавляет к напитку сироп или молоко и меняет цену |
| Strategy | Выбирает правило расчёта скидки |
| State | Определяет переходы между статусами заказа |
| Observer | Уведомляет покупателя при смене статуса |
| Repository | Отделяет запросы к SQLite от логики заказа |

## Локальный запуск на Windows

Для запуска нужны Python 3.10 или новее и PowerShell. Откройте терминал в папке с файлом `app.py`.

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

Откройте http://127.0.0.1:5000. При первом запуске приложение создаст базу SQLite и заполнит меню. Для остановки нажмите Ctrl+C.

Для локальной демонстрации используйте гостевой аккаунт `guest` с паролем `coffee-demo-user` или аккаунт администратора `admin` с паролем `coffee-demo-admin`. Эти данные предназначены только для локального показа.

## Тестирование

В проверенной версии V6 прошёл 21 тест из 21, в том числе 3 веб-теста. Для повторной проверки в папке проекта выполните команду

```powershell
.venv\Scripts\python -m pytest -q
```

## Команда

Проект защищают Сыбайласова Айсана и Сембек Дарина.

| Участник разработки | Вклад |
|---|---|
| Сыбайласова Айсана | Каталог, мокка, шоколадный сироп и тесты |
| Сембек Дарина | Фильтрация заказов и уведомления |
| Черниязов Артур | Скидки и статусы заказов |

## Архитектура

Серверная часть использует Python и Flask, интерфейс работает на HTML, CSS и JavaScript. В SQLite восемь таблиц. На схеме показаны основные связи.

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : references
    ORDERS ||--o{ NOTIFICATIONS : generates
 ```
## Диаграмма классов

```mermaid
classDiagram
    CoffeeCreator <|-- MochaCreator
    CoffeeCreator <|-- SnackCreator
    Coffee <|-- Mocha
    Coffee <|-- Snack
    CoffeeService ..> Discount15Strategy
    CoffeeCreator <|-- EspressoCreator
    CoffeeCreator <|-- MilkCoffeeCreator
    Coffee <|-- Espresso
    Coffee <|-- MilkCoffee
    EspressoCreator ..> Espresso
    MilkCoffeeCreator ..> MilkCoffee
    Extra --> Coffee : wraps
    Extra --> Extra : may wrap
    CoffeeService --> CoffeeCreator
    CoffeeService --> Extra
    CoffeeService --> ShopRepository
    CoffeeService --> OrderEvents
    CoffeeService ..> RegularPrice
    CoffeeService ..> StudentDiscount
    CoffeeService ..> New
    New ..> Preparing
    Preparing ..> Ready
    Ready ..> Completed
    OrderEvents --> NotificationListener
    NotificationListener --> ShopRepository
```

## SOLID

Обработчики Flask принимают запросы, CoffeeService рассчитывает заказ, а ShopRepository работает с хранилищем (SRP). Новые стратегии скидок можно подключать через общий метод total (OCP). Фабрики используют единый контракт создания товаров (LSP). Слушателю событий достаточно метода update (ISP). Сервис получает репозиторий и издателя событий через конструктор (DIP).

## Изображения

Фотографии кофе загружаются с Wikimedia Commons. Авторы и лицензии указаны под фотографиями. При недоступности фотографий сайт показывает локальные иллюстрации.
## 🎓 Final Project Defense

**Project:** Coffee Lab — Design Patterns Project

**Presenters:** Aisana Sybailassova and Darina Sembek

**Video recording:**

[▶ Watch our Coffee Lab project defense on YouTube](https://youtu.be/MmQulUWKucg?si=VeF8LZlYMQBRd52b)
