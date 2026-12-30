"""Create a personal copy outside the project, separate from QR playback."""
import argparse
import json
from pathlib import Path

def attach(html, text):
    marker = '/*LOCAL_LETTER*/""'
    if html.count(marker) != 1 or not text.strip() or len(text.encode()) > 250000:
        raise ValueError('Use a fresh replay and a nonempty letter up to 250 KB.')
    return html.replace(marker, json.dumps(text.strip()).replace('<', r'\u003c'))

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ['replay', 'letter', 'output']:
        parser.add_argument(key, type=Path)
    args = parser.parse_args()
    target = args.output.resolve()
    if target.is_relative_to(Path(__file__).resolve().parents[1]) or target.suffix != '.html':
        parser.error('Choose an HTML file outside this repository.')
    result = attach(args.replay.read_text(), args.letter.read_text())
    with target.open('x', encoding='utf-8') as stream:
        target.chmod(0o600)
        stream.write(result)
