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

def analyze_svg(filename):
    path = os.path.join(folder, filename)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    root = ET.fromstring(content)
    
    print("="*80)
    print(f"SPECIFICATION FOR: {filename}")
    print(f"ViewBox: {root.attrib.get('viewBox')}  Width: {root.attrib.get('width')}  Height: {root.attrib.get('height')}")
    
    # We want to identify the sections:
    # 1. Header (back button, title, home button)
    # 2. Search mode pill toggle (제품·브랜드 검색 vs 성분 검색)
    # 3. Search input box (container, input, clear/search icons)
    # 4. Recent searches section (title, clear all, chips, empty state)
    # 5. Popular searches section (title, 2-column grid items 1-10)
    # 6. Autocomplete dropdown panel (rows, highlighted words, match text)
    # 7. Bottom navigation (for verification)

    # Let's inspect all direct or nested children with ids
    for elem in root.iter():
        tag = elem.tag.split('}')[-1]
        eid = elem.attrib.get('id', '')
        if tag == 'g' and eid:
            print(f"\n[GROUP: {eid}]")
            # print all children
            for child in elem:
                ctag = child.tag.split('}')[-1]
                cid = child.attrib.get('id', '')
                if ctag == 'text':
                    for tspan in child.iter():
                        if tspan.tag.split('}')[-1] == 'tspan':
                            txt = tspan.text or ''
                            print(f"  TEXT: '{txt.strip()}' at x={tspan.attrib.get('x')}, y={tspan.attrib.get('y')}, fs={child.attrib.get('font-size')}, fw={child.attrib.get('font-weight')}, fill={child.attrib.get('fill')}")
                elif ctag == 'path':
                    d = child.attrib.get('d', '')
                    bb = bbox_from_path(d)
                    fill = child.attrib.get('fill')
                    stroke = child.attrib.get('stroke')
                    sw = child.attrib.get('stroke-width')
                    print(f"  PATH '{cid}': bbox={bb} (w={round(bb[2]-bb[0], 2) if bb else 0}, h={round(bb[3]-bb[1], 2) if bb else 0}) fill={fill} stroke={stroke} sw={sw}")
                elif ctag == 'rect':
                    x = float(child.attrib.get('x', 0))
                    y = float(child.attrib.get('y', 0))
                    w = float(child.attrib.get('width', 0))
                    h = float(child.attrib.get('height', 0))
                    rx = child.attrib.get('rx')
                    fill = child.attrib.get('fill')
                    stroke = child.attrib.get('stroke')
                    print(f"  RECT '{cid}': x={x}, y={y}, w={w}, h={h}, rx={rx}, fill={fill}, stroke={stroke}")

if __name__ == '__main__':
    for f in files:
        analyze_svg(f)
