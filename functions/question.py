class Question:
    def __init__(self, id, difficulty, question, options, answer, explanation):
        self.id = id
        self.difficulty = difficulty
        self.question = question
        self.options = options
        self.answer = answer
        self.explanation = explanation

    def display(self):
        string = self.question + "\n"
        labels = ["A", "B", "C", "D"]
        for i, opt in enumerate(self.options):
            string += f"{labels[i]} {opt}\n"
        return string
