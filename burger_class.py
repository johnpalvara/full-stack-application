class Burger:
    def __init__(self, id, name, ingredients, price, category):
        self.id = id
        self.name = name
        self.ingredients = ingredients
        self.price = price
        self.category = category

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'ingredients': self.ingredients,
            'price': self.price,
            'category': self.category
        }
