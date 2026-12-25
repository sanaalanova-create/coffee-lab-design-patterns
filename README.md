# Coffee Lab — Design Patterns Project

A local educational coffee ordering website for a team of three. Python 3.10+, Flask, SQLite, HTML/CSS, pytest.

## Run on Windows (VS Code terminal)

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python app.py
```

Open http://127.0.0.1:5000. SQLite creates and seeds the database automatically. On macOS/Linux use `python3 -m venv .venv` and `.venv/bin/python` instead.

## Tests

```powershell
.venv\Scripts\python -m pytest -q
```

The tests exercise each of the six patterns and the HTTP workflow. To measure line coverage, install pytest-cov and run `python -m pytest --cov=patterns --cov=repository --cov=service --cov=app`. Class coverage should be assessed separately from line coverage.

## Patterns and team tasks

| Member | Pattern | Role |
|---|---|---|
| 1 | Factory Method (creational) | Concrete coffee creators instantiate their product types |
| 1 | Decorator (structural) | Extras wrap drinks and extend price and description |
| 2 | Strategy (behavioral) | Regular or student discount |
| 2 | State (behavioral) | Each order status determines its next state |
| 3 | Observer (behavioral) | Order events notify a subscribed persistence listener |
| 3 | Repository (data access) | Encapsulates SQL and connection lifecycle |

## Data model

```mermaid
erDiagram
    CUSTOMERS ||--o{ ORDERS : places
    ORDERS ||--o{ ORDER_ITEMS : contains
    PRODUCTS ||--o{ ORDER_ITEMS : references
    ORDERS ||--o{ NOTIFICATIONS : generates
```

Five linked tables plus a seed settings table. Customer identity, product catalog, orders, purchased line snapshots and notifications are separated. Line prices and descriptions are historical snapshots, not live catalog fields. Product and order CRUD are available: orders are created via checkout, read in Orders, updated by status transitions, and deleted via Admin. Product deletion is restricted if referenced by orders. Each repository operation uses a short-lived connection with foreign keys enabled, transaction management and explicit close; a connection pool is unnecessary for this local demo.

## Class overview

```mermaid
classDiagram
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

## SOLID discussion

SRP: repository handles persistence; service handles ordering; routes handle HTTP. OCP: new extras and discount implementations can extend existing abstractions, though registering them requires configuration changes. LSP: concrete creators implement the creator contract and coffee variants share the product contract. ISP: listeners need only update(), pricing strategies only total(). DIP: service receives a repository and event publisher through its constructor; Python duck typing supports test doubles. These are practical examples, not a claim that every class is perfectly SOLID.

## GitHub

Create an empty repository at https://github.com/new named `coffee-lab-design-patterns`, then in the extracted folder run:

```bash
git init -b main
git add .
git commit -m "Initialize Coffee Lab project"
git remote add origin https://github.com/YOUR_USERNAME/coffee-lab-design-patterns.git
git push -u origin main
```

Invite both teammates under repository Settings > Collaborators. Each teammate clones the repository, creates their feature branch (`feature/coffee-catalog`, `feature/order-system`, `feature/database-notifications`), makes their own meaningful improvements and tests, commits, pushes and opens a pull request. Do not fabricate commit authors or history. The starter already contains a baseline implementation; each student should understand, review and independently improve their assigned portion.

## Demo sequence

1. Select Latte and vanilla, add to cart (Factory Method and Decorator).
2. Compare regular and student totals (Strategy).
3. Place an order, open Admin and advance status (State).
4. Refresh the order detail and see notifications (Observer).
5. Create/edit/delete an unreferenced drink and inspect the persistent data (Repository).

## Limitations

Local classroom demo only: no authentication, CSRF protection, real payments, or production deployment. Admin and order history are publicly accessible in the demo, so use fictitious data. Flask was unavailable in the build environment; the HTTP test must be run after installing dependencies locally. GitHub publication requires your own account access. Confirm Python approval with the instructor.

## Payment and languages
Checkout supports Kaspi, bank card and Apple Pay as demonstration methods only. No payment provider is contacted and no funds are collected. The selected method is stored in SQLite. Existing databases are upgraded automatically. The KZ / RUS / ENG switch stores the preferred language in the session; built-in menu names and interface labels are translated. Custom admin-entered names are displayed as entered.

## V4 demo
Register a customer account (password at least 8 characters), choose a pickup branch, and order. Five branch addresses are fictional demo locations. Admin login: `admin` / `coffee-demo-admin` (local demonstration only); override with ADMIN_PASSWORD environment variable. Use SECRET_KEY environment variable for persistent sessions. The card screen uses fixed test data only; it does not accept, transmit or store actual card numbers or CVC. Existing SQLite databases migrate automatically; legacy orders without an account remain visible only to admin. This is not a production payment or authentication system.

### Menu photography
The four menu photographs are loaded from Wikimedia Commons. Author and license links are displayed beneath each photograph. Internet access is required; local SVG illustrations are used if a photograph fails to load.

## V6 — interface upgrade

- Two cookie products, seeded once in existing and new databases; `SnackCreator` extends Factory Method.
- Existing team contributions (Mocha, chocolate syrup, 15% Strategy, order filtering and Observer messages) retained. The existing 15% strategy is presented as a demonstration loyalty card, not an issued or verified card.
- One sign-in form at `/login`; registration remains available. Local demonstration accounts: `admin` / `coffee-demo-admin` and `guest` / `coffee-demo-user` (guest is created on first successful login if the username is unused). Set `ADMIN_PASSWORD` and `GUEST_PASSWORD` for local configuration; existing guest passwords are not overwritten. Do not deploy these demonstration credentials or use this shared account for private information.
- Quantity controls in catalog and cart, floating cart with total item count, Beanie FAQ support, translated footer with five demonstration addresses. Beanie is a local FAQ widget, not an AI or live operator.
- Payment remains simulated. Never enter real card details.
- Verification in packaging environment: 18 non-web tests passed; 3 web tests require Flask/Werkzeug and must be run locally. Existing web tests retained; one added for unified login and quantity controls. JavaScript clicks require manual browser verification.
