import random
import string

def generate_key():
    """
    Generates a random redeem key in the format XXXX-XXXX-XXXX-XXXX.
    """
    characters = string.ascii_uppercase + string.digits
    sections = []
    for _ in range(4):
        section = ''.join(random.choices(characters, k=4))
        sections.append(section)
    return '-'.join(sections)

if __name__ == '__main__':
    # For testing purposes, generate and print one key
    print(generate_key())