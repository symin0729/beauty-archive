import glob

for p in glob.glob('backend/**/*.py', recursive=True):
    with open(p, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    if 'ba_guest' in content or 'GUEST_COOKIE' in content:
        print(p)
