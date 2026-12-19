import xml.etree.ElementTree as ET

tree = ET.parse('frontend/assets/search-reference/제품 브랜드 검색 자동완성.svg')
root = tree.getroot()
for elem in root.iter():
    eid = elem.attrib.get('id', '')
    if 'autocomplete' in eid or 'search-input' in eid:
        print('===', eid, '===')
        for c in elem.iter():
            if c.tag.split('}')[-1] == 'text':
                tspans = [f"'{t.text.strip()}' at ({t.attrib.get('x')},{t.attrib.get('y')})" for t in c.iter() if t.tag.split('}')[-1] == 'tspan']
                print(f"  Text: fill={c.attrib.get('fill')} fs={c.attrib.get('font-size')} fw={c.attrib.get('font-weight')} : {', '.join(tspans)}")
            elif c.tag.split('}')[-1] == 'path':
                print(f"  Path: fill={c.attrib.get('fill')} stroke={c.attrib.get('stroke')} d={c.attrib.get('d', '')[:40]}")
