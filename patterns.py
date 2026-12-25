from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class Coffee:
    name: str
    price: int

# Pattern: Factory Method
class CoffeeCreator(ABC):
    @abstractmethod
    def create(self, name, price): ...
    def prepare(self, name, price):
        return self.create(name, price)

class EspressoCreator(CoffeeCreator):
    def create(self, name, price): return Espresso(name, price)
class MilkCoffeeCreator(CoffeeCreator):
    def create(self, name, price): return MilkCoffee(name, price)
class Espresso(Coffee): pass
class MilkCoffee(Coffee): pass

class Mocha(Coffee): pass

class MochaCreator(CoffeeCreator):
    def create(self, name, price):
        return Mocha(name, price)

class Snack(Coffee): pass

class SnackCreator(CoffeeCreator):
    def create(self, name, price): return Snack(name, price)

# Pattern: Decorator
class Extra:
    def __init__(self, drink, name, price):
        self.drink, self.extra_name, self.extra_price = drink, name, price
    @property
    def name(self): return self.drink.name + ' + ' + self.extra_name
    @property
    def price(self): return self.drink.price + self.extra_price

# Pattern: Strategy
class RegularPrice:
    def total(self, amount): return amount
class StudentDiscount:
    def total(self, amount): return amount * 90 // 100

# Pattern: State
class New:
    label = 'New'
    def advance(self): return Preparing()
class Preparing:
    label = 'Preparing'
    def advance(self): return Ready()
class Ready:
    label = 'Ready'
    def advance(self): return Completed()
class Completed:
    label = 'Completed'
    def advance(self): return self
STATES = {s.label:s for s in (New, Preparing, Ready, Completed)}

# Pattern: Observer
class OrderEvents:
    def __init__(self): self.listeners = []
    def subscribe(self, listener): self.listeners.append(listener)
    def publish(self, order_id, status):
        for listener in self.listeners: listener.update(order_id, status)

STATUS_MESSAGES = {
    'New': 'Order accepted successfully.',
    'Preparing': 'Your coffee is being prepared.',
    'Ready': 'Your order is ready for pickup.',
    'Completed': 'Order completed successfully.',
}

class NotificationListener:
    def __init__(self, repository): self.repository = repository
    def update(self, order_id, status):
        message = STATUS_MESSAGES.get(status, status)
        self.repository.notify(order_id, f'Order #{order_id}: {message}')
    
#скидка 15% для постояннных клиентов
class Discount15Strategy:
    def total(self, amount):
        return amount * 85 // 100

    def apply_discount(self, price):
        return self.total(price)
    
