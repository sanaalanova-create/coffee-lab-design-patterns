import sqlite3
from contextlib import contextmanager

# Pattern: Repository — all SQL is confined to this data layer.
class ShopRepository:
    def __init__(self, path): self.path = path
    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path)
        db.row_factory = sqlite3.Row
        db.execute('PRAGMA foreign_keys = ON')
        try:
            with db: yield db
        finally: db.close()
    def initialize(self):
        with self.connection() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS products(id INTEGER PRIMARY KEY, name TEXT NOT NULL, price INTEGER NOT NULL CHECK(price>0), kind TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS customers(id INTEGER PRIMARY KEY, name TEXT NOT NULL UNIQUE);
            CREATE TABLE IF NOT EXISTS orders(id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL REFERENCES customers(id), status TEXT NOT NULL, discount TEXT NOT NULL, payment TEXT NOT NULL DEFAULT 'unspecified');
            CREATE TABLE IF NOT EXISTS order_items(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE, product_id INTEGER NOT NULL REFERENCES products(id), description TEXT NOT NULL, unit_price INTEGER NOT NULL, quantity INTEGER NOT NULL CHECK(quantity>0));
            CREATE TABLE IF NOT EXISTS notifications(id INTEGER PRIMARY KEY, order_id INTEGER NOT NULL REFERENCES orders(id) ON DELETE CASCADE, message TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY);
            ''')
            db.execute('CREATE TABLE IF NOT EXISTS accounts(id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, password_hash TEXT NOT NULL)')
            db.execute('CREATE TABLE IF NOT EXISTS branches(id INTEGER PRIMARY KEY, address TEXT NOT NULL UNIQUE)')
            for address in ('Abay Ave 100','Dostyk Ave 85','Al-Farabi Ave 77','Satpayev St 30','Zhibek Zholy Ave 50'):
                db.execute('INSERT OR IGNORE INTO branches(address) VALUES(?)',(address,))
            columns={r[1] for r in db.execute('PRAGMA table_info(orders)')}
            if 'account_id' not in columns: db.execute('ALTER TABLE orders ADD COLUMN account_id INTEGER REFERENCES accounts(id)')
            if 'branch_id' not in columns: db.execute('ALTER TABLE orders ADD COLUMN branch_id INTEGER REFERENCES branches(id)')
            if not any(row[1] == "payment" for row in db.execute("PRAGMA table_info(orders)")):
                db.execute("ALTER TABLE orders ADD COLUMN payment TEXT NOT NULL DEFAULT 'unspecified'")
            if not db.execute("SELECT 1 FROM settings WHERE key='seeded'").fetchone():
                db.executemany('INSERT INTO products(name,price,kind) VALUES(?,?,?)', [('Espresso',800,'espresso'),('Cappuccino',1200,'milk'),('Latte',1400,'milk'),('Americano',900,'espresso')])
                db.execute("INSERT INTO settings VALUES('seeded')")
            
            if not db.execute("SELECT 1 FROM settings WHERE key='mocha_added'").fetchone():
                db.execute("INSERT INTO products(name,price,kind) SELECT 'Mocha',1500,'mocha' WHERE NOT EXISTS (SELECT 1 FROM products WHERE kind='mocha')")
                db.execute("INSERT INTO settings VALUES('mocha_added')")
            if not db.execute("SELECT 1 FROM settings WHERE key='cookies_added'").fetchone():
                for name, price in [('Classic cookie', 600), ('Chocolate cookie', 700)]:
                    db.execute('INSERT INTO products(name,price,kind) SELECT ?,?,? WHERE NOT EXISTS (SELECT 1 FROM products WHERE name=?)',(name,price,'snack',name))
                db.execute("INSERT INTO settings VALUES('cookies_added')")
    def products(self):
        with self.connection() as db: return db.execute('SELECT * FROM products ORDER BY id').fetchall()
    def product(self, id):
        with self.connection() as db: return db.execute('SELECT * FROM products WHERE id=?',(id,)).fetchone()
    def save_product(self,name,price,kind,id=None):
        with self.connection() as db:
            if id is None: return db.execute('INSERT INTO products(name,price,kind) VALUES(?,?,?)',(name,price,kind)).lastrowid
            db.execute('UPDATE products SET name=?,price=?,kind=? WHERE id=?',(name,price,kind,id))
    def delete_product(self,id):
        with self.connection() as db: db.execute('DELETE FROM products WHERE id=?',(id,))
    def create_order(self,customer,discount,items,payment="unspecified",account_id=None,branch_id=None):
        with self.connection() as db:
            db.execute('INSERT OR IGNORE INTO customers(name) VALUES(?)',(customer,))
            cid=db.execute('SELECT id FROM customers WHERE name=?',(customer,)).fetchone()[0]
            oid=db.execute('INSERT INTO orders(customer_id,status,discount,payment,account_id,branch_id) VALUES(?,?,?,?,?,?)',(cid,'New',discount,payment,account_id,branch_id)).lastrowid
            db.executemany('INSERT INTO order_items(order_id,product_id,description,unit_price,quantity) VALUES(?,?,?,?,?)',[(oid,*item) for item in items])
            return oid
    def orders(self):
        with self.connection() as db: return db.execute('SELECT orders.*,customers.name AS customer FROM orders JOIN customers ON customers.id=orders.customer_id ORDER BY orders.id DESC').fetchall()
    def order(self,id):
        with self.connection() as db: return db.execute('SELECT * FROM orders WHERE id=?',(id,)).fetchone()
    def items(self,id):
        with self.connection() as db: return db.execute('SELECT * FROM order_items WHERE order_id=?',(id,)).fetchall()
    def set_status(self,id,status):
        with self.connection() as db: db.execute('UPDATE orders SET status=? WHERE id=?',(status,id))
    def delete_order(self,id):
        with self.connection() as db: db.execute('DELETE FROM orders WHERE id=?',(id,))
    def notify(self,id,message):
        with self.connection() as db: db.execute('INSERT INTO notifications(order_id,message) VALUES(?,?)',(id,message))
    def notifications(self,id):
        with self.connection() as db: return db.execute('SELECT * FROM notifications WHERE order_id=? ORDER BY id DESC',(id,)).fetchall()

    def branches(self):
        with self.connection() as db: return db.execute('SELECT * FROM branches ORDER BY id').fetchall()
    def account(self, username):
        with self.connection() as db: return db.execute('SELECT * FROM accounts WHERE username=?',(username,)).fetchone()
    def register(self, username, password_hash):
        with self.connection() as db: return db.execute('INSERT INTO accounts(username,password_hash) VALUES(?,?)',(username,password_hash)).lastrowid
    def account_orders(self, account_id):
        return [o for o in self.orders() if o['account_id']==account_id]
    def orders_by_status(self,status):
        with self.connection() as db: return db.execute('SELECT orders.*,customers.name AS customer FROM orders JOIN customers ON customers.id=orders.customer_id WHERE orders.status=? ORDER BY orders.id DESC',(status,)).fetchall()
