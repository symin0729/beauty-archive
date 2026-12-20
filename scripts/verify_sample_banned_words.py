# scripts/verify_sample_banned_words.py
# 명세서 §8.9 스크립트를 Mock JSON 파일을 직접 읽도록 바꾼 버전. 실행: python scripts/verify_sample_banned_words.py
import json,sys
path=sys.argv[1] if len(sys.argv)>1 else "frontend/assets/data/eve_demo_mock_v1.json"
mock=json.load(open(path,encoding="utf-8"))
texts=[]
for it in mock["items"]:
    texts.append(it["answer"]); texts+=list(it.get("states",{}).values()); texts+=it.get("limits",[])
    texts+=[a.get("label","") for a in it.get("actions",[])]; texts+=it.get("must_say",[])
    texts.append(json.dumps(it.get("facts",{}),ensure_ascii=False))
BANNED=["안전","위험","위험도","충돌","시너지","진단","처방","치료","피부에 맞음","피부에 안 맞음","피부에 맞아요","효과가 두 배","효능이 같음","향료 프리","무향","알레르기 성분 없음","알레르기 안전","바꾸세요","사지 마세요","이게 더 나아요","모낭염을 유발","트러블을 유발","원인입니다","원인이에요","사용 가능","자극 없음","모공 막힘"]
hits=[(w,t[:60]) for t in texts for w in BANNED if w in t]
eve=sum(1 for t in texts if "EVE" in t)
print("json_parse: OK items:",len(mock["items"]),"display_name:",mock.get("character_display_name"))
print("checked_texts:",len(texts),"banned_terms:",len(BANNED),"hits:",len(hits),"EVE_in_response:",eve)
for h in hits: print(h)
