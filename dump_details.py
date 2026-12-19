import xml.etree.ElementTree as ET
import re

files = [
    '제품 브랜드 검색 최근 검색어 o.svg',
    '제품 브랜드 검색 최근 검색어 x.svg',
    '제품 브랜드 검색 자동완성.svg',
    '성분 검색 최근검색어 o.svg',
    '성분 검색 최근검색어 x.svg',
    '성분 검색 자동완성.svg'
]

def dump_file_details(f):
    tree = ET.parse('frontend/assets/search-reference/' + f)
    root = tree.getroot()
    print("="*80)
    print("FILE:", f)
    for elem in root.iter():
        eid = elem.attrib.get('id', '')
        tag = elem.tag.split('}')[-1]
        
        # Mode pill toggle
        if eid == 'search-mode-pill-toggle':
            print("\n[SEARCH MODE PILL TOGGLE]")
            for c in elem.iter():
                ctag = c.tag.split('}')[-1]
                if ctag == 'path':
                    d = c.attrib.get('d', '')
                    print(f"  Path id={c.attrib.get('id')}: fill={c.attrib.get('fill')} stroke={c.attrib.get('stroke')} d={d[:60]}")
                elif ctag == 'text':
                    tspans = [f"'{t.text.strip()}' at ({t.attrib.get('x')},{t.attrib.get('y')})" for t in c.iter() if t.tag.split('}')[-1] == 'tspan']
                    print(f"  Text id={c.attrib.get('id')}: fill={c.attrib.get('fill')} fs={c.attrib.get('font-size')} fw={c.attrib.get('font-weight')} : {', '.join(tspans)}")
                    
        # Search input
        elif 'search-input' in eid:
            print(f"\n[SEARCH INPUT: {eid}]")
            for c in elem.iter():
                ctag = c.tag.split('}')[-1]
                if ctag == 'path':
                    print(f"  Path id={c.attrib.get('id')}: fill={c.attrib.get('fill')} stroke={c.attrib.get('stroke')} sw={c.attrib.get('stroke-width')} d={c.attrib.get('d', '')[:60]}")
                elif ctag == 'text':
                    tspans = [f"'{t.text.strip()}' at ({t.attrib.get('x')},{t.attrib.get('y')})" for t in c.iter() if t.tag.split('}')[-1] == 'tspan']
                    print(f"  Text id={c.attrib.get('id')}: fill={c.attrib.get('fill')} fs={c.attrib.get('font-size')} fw={c.attrib.get('font-weight')} : {', '.join(tspans)}")

        # Autocomplete
        elif 'autocomplete' in eid:
            print(f"\n[AUTOCOMPLETE: {eid}]")
            for c in elem.iter():
                ctag = c.tag.split('}')[-1]
                if ctag == 'text':
                    tspans = [f"'{t.text.strip()}' at ({t.attrib.get('x')},{t.attrib.get('y')})" for t in c.iter() if t.tag.split('}')[-1] == 'tspan']
                    print(f"  Text id={c.attrib.get('id')}: fill={c.attrib.get('fill')} fs={c.attrib.get('font-size')} fw={c.attrib.get('font-weight')} : {', '.join(tspans)}")

        # Popular list
        elif 'popular' in eid and ('products' in eid or 'ingredients' in eid):
            print(f"\n[POPULAR: {eid}]")
            for c in elem.iter():
                ctag = c.tag.split('}')[-1]
                if ctag == 'text':
                    tspans = [f"'{t.text.strip()}' at ({t.attrib.get('x')},{t.attrib.get('y')})" for t in c.iter() if t.tag.split('}')[-1] == 'tspan']
                    print(f"  Text: fill={c.attrib.get('fill')} fs={c.attrib.get('font-size')} fw={c.attrib.get('font-weight')} : {', '.join(tspans)}")

for f in files:
    dump_file_details(f)
