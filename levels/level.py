from rich import print


class Level:
    def __init__(self, id, name, description, choices):
        self.id = id
        self.name = name
        self.description = description
        self.choices = choices

    def display(self):
        print(self.description)
