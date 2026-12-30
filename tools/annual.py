"""Local helper for browser-driven annual workflows. Never opens or signs into a service."""
import argparse
from pathlib import Path
from attach_letter import attach

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('year', type=int)
    parser.add_argument('--folder', type=Path, default=Path.home()/'Library/Application Support/My Life on Earth/Private')
    parser.add_argument('--replay', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--prompt', action='store_true')
    args = parser.parse_args()
    folder = args.folder.resolve()
    if folder.is_relative_to(Path(__file__).resolve().parents[1]):
        parser.error('Keep private preferences outside this repository.')
    name = (folder/'name.txt').read_text().strip() if (folder/'name.txt').exists() else ''
    year = str(args.year)
    letter = folder/(year+'.txt')
    if args.prompt or not letter.exists():
        prompt = (folder/'prompt.txt').read_text()
        print(prompt.replace('{year}', year).replace('{name}', name or 'the reader'))
        return
    if not args.replay or not args.output:
        parser.error('A final letter exists. Specify --replay and --output to attach it or --prompt to request a new draft.')
    dest = args.output.resolve()
    if dest.is_relative_to(Path(__file__).resolve().parents[1]) or dest.suffix!='.html':
        parser.error('Choose a new private HTML outside the repository.')
    html=args.replay.read_text()
    if 'Date.UTC('+year+',0,1)' not in html:
        parser.error('The replay year does not match.')
    text=letter.read_text()
    if name and name not in text:
        parser.error('Check the preferred spelling in the letter before attaching it.')
    result=attach(html,text)
    with dest.open('x',encoding='utf-8') as stream:
        dest.chmod(0o600)
        stream.write(result)

if __name__=='__main__':
    main()
