from patterns import Mocha, MochaCreator, Extra
from service import EXTRAS


# Factory Method test
def test_mocha_factory():
    drink = MochaCreator().prepare('Mocha', 1500)
    assert isinstance(drink, Mocha)
    assert drink.price == 1500


# Decorator test
def test_chocolate_syrup():
    drink = MochaCreator().prepare('Mocha', 1500)
    decorated = Extra(drink, *EXTRAS['chocolate'])
    assert decorated.price == 1750