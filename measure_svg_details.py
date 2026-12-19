import os, re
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

def parse_svg(filename):
    path = os.path.join(folder, filename)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    root = ET.fromstring(content)
    
    print("=" * 60)
    print(f"FILE: {filename}")
    
    # Let's inspect main groups
    # Find all groups with an id
    for g in root.iter():
        tag = g.tag.split('}')[-1]
        gid = g.attrib.get('id')
        if gid:
            # Print group info and its direct or immediate children
            print(f"\n--- Group/Element id='{gid}' tag='{tag}' ---")
            for k in ['x', 'y', 'width', 'height', 'transform']:
                if k in g.attrib:
                    print(f"  {k}: {g.attrib[k]}")
            
            # Print text children
            texts = []
            for t in g.iter():
                ttag = t.tag.split('}')[-1]
                if ttag == 'text':
                    texts.append({
                        'text': ''.join(t.itertext()).strip(),
                        'x': t.attrib.get('x'),
                        'y': t.attrib.get('y'),
                        'font-size': t.attrib.get('font-size'),
                        'font-weight': t.attrib.get('font-weight'),
                        'fill': t.attrib.get('fill'),
                        'transform': t.attrib.get('transform')
                    })
            if texts:
                print(f"  Texts ({len(texts)}):")
                for item in texts[:15]:
                    print(f"    {item}")
            
            # Print rect or path children
            shapes = []
            for s in g.iter():
                stag = s.tag.split('}')[-1]
                if stag == 'rect':
                    shapes.append({
                        'tag': 'rect',
                        'x': s.attrib.get('x'),
                        'y': s.attrib.get('y'),
                        'w': s.attrib.get('width'),
                        'h': s.attrib.get('height'),
                        'rx': s.attrib.get('rx'),
                        'fill': s.attrib.get('fill'),
                        'stroke': s.attrib.get('stroke')
                    })
                elif stag == 'path':
                    d = s.attrib.get('d', '')
                    # extract M x y if present
                    m = re.match(r'[Mm]\s*(-?\d+(?:\.\d+)?)[,\s]+(-?\d+(?:\.\d+)?)', d)
                    first_pt = m.groups() if m else None
                    shapes.append({
                        'tag': 'path',
                        'id': s.attrib.get('id'),
                        'first_pt': first_pt,
                        'd_preview': d[:35],
                        'fill': s.attrib.get('fill'),
                        'stroke': s.attrib.get('stroke')
                    })
            if shapes:
                print(f"  Shapes ({len(shapes)}):")
                for sh in shapes[:15]:
                    print(f"    {sh}")

if __name__ == '__main__':
    for f in files:
        parse_svg(f)
