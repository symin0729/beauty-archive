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

def bbox_from_path(d):
    tokens = re.findall(r'[A-Za-z]|[-+]?(?:\d*\.\d+|\d+)', d)
    coords_x, coords_y = [], []
    curr_x, curr_y = 0.0, 0.0
    i = 0
    cmd = ''
    while i < len(tokens):
        t = tokens[i]
        if t.isalpha():
            cmd = t
            i += 1
            continue
        if cmd in ['M', 'L', 'C', 'S', 'Q', 'T']:
            x = float(t)
            y = float(tokens[i+1])
            coords_x.append(x)
            coords_y.append(y)
            curr_x, curr_y = x, y
            i += 2
        elif cmd in ['m', 'l']:
            x = curr_x + float(t)
            y = curr_y + float(tokens[i+1])
            coords_x.append(x)
            coords_y.append(y)
            curr_x, curr_y = x, y
            i += 2
        elif cmd == 'H':
            x = float(t)
            coords_x.append(x)
            curr_x = x
            i += 1
        elif cmd == 'h':
            x = curr_x + float(t)
            coords_x.append(x)
            curr_x = x
            i += 1
        elif cmd == 'V':
            y = float(t)
            coords_y.append(y)
            curr_y = y
            i += 1
        elif cmd == 'v':
            y = curr_y + float(t)
            coords_y.append(y)
            curr_y = y
            i += 1
        else:
            coords_x.append(float(t))
            i += 1
    if coords_x and coords_y:
        return (round(min(coords_x), 2), round(min(coords_y), 2), round(max(coords_x), 2), round(max(coords_y), 2))
    return None

for f in files:
    path = os.path.join(folder, f)
    with open(path, 'r', encoding='utf-8') as fp:
        content = fp.read()
    root = ET.fromstring(content)
    print("="*70)
    print(f"FILE: {f}")
    
    # Check top-level elements inside the main artboard
    for elem in root.iter():
        tag = elem.tag.split('}')[-1]
        eid = elem.attrib.get('id', '')
        if not eid: continue
        
        # Check specific groups of interest
        if eid in [
            'top-header', 'search-mode-pill-toggle', 'empty-search-input', 
            'active-search-input', 'active-search-input-ing',
            'recent-searches', 'popular-products-5x5', 'popular-ingredients-5x5',
            'full-white-autocomplete-product', 'full-white-autocomplete-ingredient',
            'bottom-nav'
        ] or 'popular' in eid or 'recent' in eid or 'autocomplete' in eid or 'search-input' in eid:
            print(f"\n--- Section: {eid} ---")
            for sub in elem.iter():
                stag = sub.tag.split('}')[-1]
                sid = sub.attrib.get('id', '')
                if stag == 'text':
                    for tsp in sub.iter():
                        if tsp.tag.split('}')[-1] == 'tspan':
                            print(f"  TEXT: '{tsp.text.strip()}' at ({tsp.attrib.get('x')}, {tsp.attrib.get('y')}) fs={sub.attrib.get('font-size')} fw={sub.attrib.get('font-weight')} fill={sub.attrib.get('fill')}")
                elif stag == 'path':
                    d = sub.attrib.get('d', '')
                    bb = bbox_from_path(d)
                    print(f"  PATH '{sid}': bbox={bb} w={round(bb[2]-bb[0], 2) if bb else 0} h={round(bb[3]-bb[1], 2) if bb else 0} fill={sub.attrib.get('fill')} stroke={sub.attrib.get('stroke')} sw={sub.attrib.get('stroke-width')}")
                elif stag == 'rect':
                    print(f"  RECT '{sid}': x={sub.attrib.get('x')} y={sub.attrib.get('y')} w={sub.attrib.get('width')} h={sub.attrib.get('height')} rx={sub.attrib.get('rx')} fill={sub.attrib.get('fill')} stroke={sub.attrib.get('stroke')}")
