"""Read the two public sources used by the lesson film player."""
import json


def load_published_studies(directory):
    catalogue = json.loads((directory / 'recorded-studies.json').read_text(encoding='utf8'))
    additions = json.loads((directory / 'published-lesson-films.json').read_text(encoding='utf8'))
    catalogue['lessons'].update(additions['lessons'])
    return catalogue
