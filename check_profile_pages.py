with open('backend/features/profile/pages.py', 'r', encoding='utf-8') as f:
    text = f.read()
for line in text.splitlines():
    if 'GUEST_COOKIE' in line or 'ba_guest' in line or 'def ' in line:
        print(line)
