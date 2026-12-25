from patterns import *

EXTRAS = {
    'vanilla': ('Vanilla', 200),
    'caramel': ('Caramel', 250),
    'oat': ('Oat milk', 300),
    'chocolate': ('Chocolate Syrup', 250)
}
PAYMENTS = {"kaspi": "Kaspi", "card": "Bank card", "apple_pay": "Apple Pay"}
DISCOUNTS = {
    'regular': RegularPrice(),
    'student': StudentDiscount(),
    'discount15': Discount15Strategy()
}

class CoffeeService:
    def __init__(self, repository, events): self.repo,self.events=repository,events
    def drink(self, product, extras):
        if product['kind'] == 'espresso':
            creator = EspressoCreator()
        elif product['kind'] == 'mocha':
            creator = MochaCreator()
        elif product['kind'] == 'snack':
            creator = SnackCreator()
            if extras: raise ValueError('Cookies have no extras.')
        else:
            creator = MilkCoffeeCreator()
        drink = creator.prepare(product['name'], product['price'])
        for key in extras:
            drink = Extra(drink, *EXTRAS[key])
        return drink
    def checkout(self, customer, discount, cart, payment="card",account_id=None,branch_id=None):
        if payment not in PAYMENTS: raise ValueError("Choose a payment method.")
        if not customer.strip() or not cart or discount not in DISCOUNTS: raise ValueError('Enter a name and choose a drink.')
        items=[]
        for item in cart:
            product=self.repo.product(item['id'])
            if not product: raise ValueError('A drink is no longer available.')
            drink=self.drink(product,item['extras'])
            items.append((product['id'],drink.name,drink.price,item['quantity']))
        oid=self.repo.create_order(customer.strip(),discount,items,payment,account_id,branch_id)
        self.events.publish(oid,'New')
        return oid
    def advance(self,id):
        order=self.repo.order(id)
        if not order: raise ValueError('Order not found')
        state=STATES[order['status']]().advance().label
        if state != order['status']:
            self.repo.set_status(id,state)
            self.events.publish(id,state)
        return state
    def total(self,items,discount):
        return DISCOUNTS[discount].total(sum(i['unit_price']*i['quantity'] for i in items))
