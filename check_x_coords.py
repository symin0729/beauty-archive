import xml.etree.ElementTree as ET

for f in ['제품 브랜드 검색 최근 검색어 o.svg', '제품 브랜드 검색 최근 검색어 x.svg', '성분 검색 최근검색어 o.svg', '성분 검색 최근검색어 x.svg']:
    print('===', f, '===')
    tree = ET.parse('frontend/assets/search-reference/' + f)
    for elem in tree.iter():
        tag = elem.tag.split('}')[-1]
        eid = elem.attrib.get('id', '')
        if tag == 'text':
            for tsp in elem.iter():
                if tsp.tag.split('}')[-1] == 'tspan':
                    txt = (tsp.text or '').strip()
                    if txt in ['인기 제품', '인기 성분', '1', '2', '6', '최근 검색어', '지우기']:
                        print(f"  Text '{txt}': x={tsp.attrib.get('x')} y={tsp.attrib.get('y')} fs={elem.attrib.get('font-size')}")
