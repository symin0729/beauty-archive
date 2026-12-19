import glob

for p in glob.glob('backend/**/*.py', recursive=True):
    with open(p, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    if '"/search"' in content or "'/search'" in content:
        print(p)
