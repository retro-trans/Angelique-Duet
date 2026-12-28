"""Check that no Japanese script text would reach git: strip_jp.py
The translation files (work/translation/en/*.en.json) only hold id -> English, so nothing has to be stripped; this tool proves it.
It reads every file git would track (`git ls-files -co --exclude-standard`) and reports lines with long runs of Japanese."""
import subprocess, re, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUN = re.compile('[\u3040-\u30ff\u3400-\u9fff\uff66-\uff9f\u3000-\u3002\uff01-\uff5e]{13,}')     # names and UI terms are shorter
def main():
    fs = subprocess.run(['git', 'ls-files', '-co', '--exclude-standard', '-z'], cwd=ROOT, capture_output=True).stdout.decode('utf-8').split('\0'); bad = 0; n = 0
    for f in filter(None, fs):
        try: t = open(os.path.join(ROOT, f), encoding='utf-8').read()
        except (UnicodeDecodeError, FileNotFoundError): continue
        if f.startswith('docs/fusion-pixel'): continue      # font licences, multilingual
        n += 1
        for i, l in enumerate(t.split('\n'), 1):
            m = RUN.search(l.replace('アンジェリーク・リモージュ', ''))      # a name
            if m: bad += 1; print('%s:%d run of %d' % (f, i, len(m.group())))
    print(n, 'text files,', bad, 'lines with Japanese runs'); return bad
if __name__ == '__main__': sys.exit(1 if main() else 0)
