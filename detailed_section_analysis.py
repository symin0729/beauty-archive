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
    # Quick regex extraction of numbers
    nums = [float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)', d)]
    # pair them up roughly or find min/max of coords
    # Note: svg d has commands and coordinates. Usually x coords are at even index, y at odd, but commands vary.
    # Let's extract tokens
    tokens = re.findall(r'[A-Za-z]|[-+]?(?:\d*\.\d+|\d+)', d)
    coords_x = []
    coords_y = []
    curr_x, curr_y = 0.0, 0.0
    i = 0
    cmd = ''
    while i < len(tokens):
        t = tokens[i]
        if t.isalpha():
            cmd = t
            i += 1
            continue
        # number
        if cmd in ['M', 'L', 'C', 'S', 'Q', 'T']:
            # absolute coords
            x = float(t)
            y = float(tokens[i+1])
            coords_x.append(x)
            coords_y.append(y)
            curr_x, curr_y = x, y
            i += 2
            if cmd == 'C':
                # skip next 4 points or read all
                pass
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
        elif cmd == 'Z' or cmd == 'z':
            i += 1
        else:
            # other commands like A, a, etc. Just collect numbers
            coords_x.append(float(t))
            i += 1
    if coords_x and coords_y:
        return min(coords_x), min(coords_y), max(coords_x), max(coords_y)
    return None

def analyze_named_groups(filename):
    path = os.path.join(folder, filename)
    with open(path, 'r', encoding='utf-8') as f:
        content = f.read()
    root = ET.fromstring(content)
    print(f"\n{'#'*30} {filename} {'#'*30}")
    
    # Let's inspect all elements with id or text or rect
    for elem in root.iter():
        eid = elem.attrib.get('id', '')
        tag = elem.tag.split('}')[-1]
        
        # If text
        if tag == 'text':
            t_content = ''.join(elem.itertext()).strip()
            # find bbox or position
            # check transform matrix or x, y
            x = elem.attrib.get('x')
            y = elem.attrib.get('y')
            transform = elem.attrib.get('transform')
            fs = elem.attrib.get('font-size')
            fw = elem.attrib.get('font-weight')
            fill = elem.attrib.get('fill')
            print(f"TEXT: '{t_content}' | id='{eid}' | x={x} y={y} transform={transform} fs={fs} fw={fw} fill={fill}")
            
        elif eid and tag in ['g', 'path', 'rect']:
            # check if it's a structural group
            d = elem.attrib.get('d')
            bbox = None
            if d:
                bbox = bbox_from_path(d)
            x = elem.attrib.get('x')
            y = elem.attrib.get('y')
            w = elem.attrib.get('width')
            h = elem.attrib.get('height')
            fill = elem.attrib.get('fill')
            stroke = elem.attrib.get('stroke')
            print(f"ELEM: tag=<{tag}> id='{eid}' x={x} y={y} w={w} h={h} bbox={bbox} fill={fill} stroke={stroke}")

for f in files:
    analyze_named_groups(f)
