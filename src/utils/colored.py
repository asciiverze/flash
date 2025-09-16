import random

COLORS = [
    "\033[91m",  # rot
    "\033[92m",  # grün
    "\033[93m",  # gelb
    "\033[94m",  # blau
    "\033[95m",  # magenta
    "\033[96m",  # cyan
    "\033[97m",  # weiß
]

RESET = "\033[0m"

def println(text):
    words = text.split()
    colored_words = [random.choice(COLORS) + word + RESET for word in words]
    print(" ".join(colored_words))
