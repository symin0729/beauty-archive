import os
import xml.etree.ElementTree as ET

folder = r'frontend/assets/search-reference'
files = [
    '제품 브랜드 검색 최근 검색어 o.svg',
    '제품 브랜드 검색 최근 검색어 x.svg',
    '제품 브랜드 검색 자동완성.svg',
    '성분 검색 최근검색어 o.svg',
    '성분 검색 최근검색어 x.svg',
    '성분 검색 자동완성.svg'
]

def analyze_file(filename):
    path = os.path.join(folder, filename)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    root = ET.fromstring(content)
    print('='*80)
    print(f"FILE: {filename}")
    print(f"Root: width={root.attrib.get('width')}, height={root.attrib.get('height')}, viewBox={root.attrib.get('viewBox')}")
    
    # Iterate through child groups and elements
    for child in root:
        tag = child.tag.split('}')[-1]
        cid = child.attrib.get('id', '')
        print(f"\nTop child: <{tag}> id='{cid}' attrib={child.attrib}")
        for sub in child.iter():
            stag = sub.tag.split('}')[-1]
            sid = sub.attrib.get('id', '')
            text = ''.join(sub.itertext()).strip()
            if stag in ['text', 'rect', 'path', 'g'] and (text or sid or stag in ['rect', 'text']):
                # Only print significant attributes
                pos_attrs = {k: v for k, v in sub.attrib.items() if k in ['x', 'y', 'width', 'height', 'rx', 'fill', 'stroke', 'font-size', 'font-family', 'font-weight', 'transform', 'd']}
                if 'd' in pos_attrs:
                    pos_attrs['d'] = pos_attrs['d'][:30] + '...'
                if text or stag in ['rect', 'text'] or sid:
                    print(f"  <{stag}> id='{sid}' text='{text}' attrs={pos_attrs}")

if __name__ == '__main__':
    for f in files:
        analyze_file(f)
