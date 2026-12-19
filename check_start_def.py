with open('backend/features/profile/pages.py', 'r', encoding='utf-8') as f:
    text = f.read()
idx = text.find('def start(')
print(text[idx:idx+1000])
