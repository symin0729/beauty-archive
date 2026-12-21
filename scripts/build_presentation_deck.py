import os
import sys
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.dml.color import RGBColor

# Initialize presentation with 16:9 widescreen
prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# Color Palette Definitions
C_BG = RGBColor(248, 249, 250)        # #F8F9FA Warm Ivory / Light Neutral
C_WHITE = RGBColor(255, 255, 255)     # #FFFFFF
C_DARK = RGBColor(15, 23, 42)         # #0F172A Deep Charcoal
C_NAVY = RGBColor(30, 27, 75)         # #1E1B4B Deep Navy
C_PRIMARY = RGBColor(67, 56, 202)     # #4338CA Indigo
C_PURPLE = RGBColor(124, 58, 237)     # #7C3AED Purple
C_PINK = RGBColor(225, 29, 72)        # #E11D48 Rose / Pink
C_LIGHT_PURPLE = RGBColor(243, 238, 255) # #F3EEFF
C_LIGHT_PINK = RGBColor(255, 241, 242)   # #FFF1F2
C_LIGHT_BLUE = RGBColor(240, 249, 255)   # #F0F9FF
C_GRAY_TEXT = RGBColor(100, 116, 139) # #64748B Slate Text
C_LIGHT_GRAY = RGBColor(241, 245, 249)# #F1F5F9 Slate 100
C_BORDER = RGBColor(226, 232, 240)    # #E2E8F0 Slate 200
C_CYAN = RGBColor(2, 132, 199)        # #0284C7 Sky Blue
C_GREEN = RGBColor(5, 150, 105)       # #059669 Emerald

def set_slide_background(slide, color=C_BG):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()
    return bg

def add_header(slide, slide_num, category, title, subtitle=None):
    # Top Category Pill
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.8), Inches(0.45), Inches(2.2), Inches(0.32))
    pill.fill.solid()
    pill.fill.fore_color.rgb = C_LIGHT_PURPLE
    pill.line.color.rgb = C_PURPLE
    pill.line.width = Pt(1)
    tf_p = pill.text_frame
    tf_p.word_wrap = True
    tf_p.margin_left = tf_p.margin_right = tf_p.margin_top = tf_p.margin_bottom = 0
    p0 = tf_p.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    run0 = p0.add_run()
    run0.text = f"{slide_num:02d} | {category}"
    run0.font.name = "Pretendard"
    run0.font.size = Pt(10)
    run0.font.bold = True
    run0.font.color.rgb = C_PURPLE

    # Main Action Headline
    tb = slide.shapes.add_textbox(Inches(0.8), Inches(0.82), Inches(11.7), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Pretendard"
    r.font.size = Pt(20)
    r.font.bold = True
    r.font.color.rgb = C_DARK

    if subtitle:
        p_sub = tf.add_paragraph()
        r_sub = p_sub.add_run()
        r_sub.text = subtitle
        r_sub.font.name = "Pretendard"
        r_sub.font.size = Pt(12)
        r_sub.font.color.rgb = C_GRAY_TEXT

def add_card(slide, left, top, width, height, bg_color=C_WHITE, border_color=C_BORDER, corner_radius=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = bg_color
    if border_color:
        shape.line.color.rgb = border_color
        shape.line.width = Pt(1.2)
    else:
        shape.line.fill.background()
    return shape

# ==============================================================================
# SLIDE 01: COVER
# ==============================================================================
s1 = prs.slides.add_slide(blank_layout)
set_slide_background(s1, RGBColor(250, 248, 252))

# Left Content Box
tb1 = s1.shapes.add_textbox(Inches(1.0), Inches(1.8), Inches(7.0), Inches(4.5))
tf1 = tb1.text_frame
tf1.word_wrap = True

# Service Category Tag
p_tag = tf1.paragraphs[0]
r_tag = p_tag.add_run()
r_tag.text = "DATA-DRIVEN BEAUTY ARCHIVE & COMPARISON PLATFORM"
r_tag.font.name = "Pretendard"
r_tag.font.size = Pt(11)
r_tag.font.bold = True
r_tag.font.color.rgb = C_PURPLE

# Brand Name
p_brand = tf1.add_paragraph()
p_brand.space_before = Pt(14)
r_brand = p_brand.add_run()
r_brand.text = "Beauty Archive"
r_brand.font.name = "Pretendard"
r_brand.font.size = Pt(40)
r_brand.font.bold = True
r_brand.font.color.rgb = C_NAVY

# Slogan Headline
p_slogan = tf1.add_paragraph()
p_slogan.space_before = Pt(16)
r_slogan = p_slogan.add_run()
r_slogan.text = "새 화장품을 사기 전,\n이미 가진 제품과 비교하다."
r_slogan.font.name = "Pretendard"
r_slogan.font.size = Pt(24)
r_slogan.font.bold = True
r_slogan.font.color.rgb = C_DARK

# Subtitle Description
p_desc = tf1.add_paragraph()
p_desc.space_before = Pt(16)
r_desc = p_desc.add_run()
r_desc.text = "내 화장대 기반 전성분 교집합 분석 및 스마트 뷰티 소비 의사결정 솔루션"
r_desc.font.name = "Pretendard"
r_desc.font.size = Pt(13)
r_desc.font.color.rgb = C_GRAY_TEXT

# Metadata Pill
p_meta = tf1.add_paragraph()
p_meta.space_before = Pt(28)
r_meta = p_meta.add_run()
r_meta.text = "팀 ROUTINERS  |  발표자 이준형  |  2026.12"
r_meta.font.name = "Pretendard"
r_meta.font.size = Pt(12)
r_meta.font.bold = True
r_meta.font.color.rgb = C_PRIMARY

# Right Hero Device Frame with Real UI Screenshot
if os.path.exists("captured_screens/03_home.png"):
    frame = add_card(s1, Inches(8.8), Inches(1.0), Inches(3.5), Inches(5.6), bg_color=C_DARK, border_color=C_DARK)
    s1.shapes.add_picture("captured_screens/03_home.png", Inches(8.9), Inches(1.1), Inches(3.3), Inches(5.4))


# ==============================================================================
# SLIDE 02: PRESENTATION OVERVIEW
# ==============================================================================
s2 = prs.slides.add_slide(blank_layout)
set_slide_background(s2)
add_header(s2, 2, "PRESENTATION OVERVIEW", "문제를 발견하고, 서비스를 구현하고, 실제 사용 환경에서 검증했습니다.")

cards_data_s2 = [
    ("01", "문제 정의", "Problem Definition", "• 뷰티 소비자의 정보 비대칭\n• 전성분 50종 수작업 대조 피로\n• 중복 구매로 인한 화장대 방치"),
    ("02", "서비스 구현", "Service & LIVE DEMO", "• 5대 핵심 탭 반응형 완성\n• 2분간의 하이브리드 라이브 시연\n• In-place Upgrade 온보딩"),
    ("03", "기술 활용", "Engine & AI Tech", "• 1,600개 DB & 룰 엔진 (Set ∩ Set)\n• Google Gemini 전주기 협업\n• Antigravity & 545개 자동화 테스트"),
    ("04", "프로젝트 성과", "Performance & UT", "• 쿼리 배치화 90% 응답 단축 (15s→1.5s)\n• 20대 여성 4인 심층 UT 피벗\n• 4A 확장 고도화 로드맵")
]

for i, (num, title_kr, title_en, body) in enumerate(cards_data_s2):
    left = Inches(0.8 + i * 2.95)
    c = add_card(s2, left, Inches(1.8), Inches(2.8), Inches(4.8), bg_color=C_WHITE)
    
    # Card Header
    tb = s2.shapes.add_textbox(left + Inches(0.25), Inches(2.0), Inches(2.3), Inches(4.4))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = num
    r0.font.name = "Pretendard"
    r0.font.size = Pt(24)
    r0.font.bold = True
    r0.font.color.rgb = C_PRIMARY if i % 2 == 0 else C_PURPLE
    
    p1 = tf.add_paragraph()
    p1.space_before = Pt(4)
    r1 = p1.add_run()
    r1.text = title_kr
    r1.font.name = "Pretendard"
    r1.font.size = Pt(16)
    r1.font.bold = True
    r1.font.color.rgb = C_DARK
    
    p_en = tf.add_paragraph()
    r_en = p_en.add_run()
    r_en.text = title_en
    r_en.font.name = "Pretendard"
    r_en.font.size = Pt(10)
    r_en.font.color.rgb = C_GRAY_TEXT
    
    p2 = tf.add_paragraph()
    p2.space_before = Pt(16)
    r2 = p2.add_run()
    r2.text = body
    r2.font.name = "Pretendard"
    r2.font.size = Pt(12)
    r2.font.color.rgb = C_DARK


# ==============================================================================
# SLIDE 03: PROJECT INTRODUCTION
# ==============================================================================
s3 = prs.slides.add_slide(blank_layout)
set_slide_background(s3)
add_header(s3, 3, "PROJECT INTRODUCTION", "새로운 제품을 추천하기보다, 이미 보유한 제품을 기준으로 구매 판단을 돕습니다.")

pillars = [
    ("ARCHIVE", "보유 화장품 자산화", "내 화장대 & 루틴 등록", "• 소장 제품 5단계 슬롯(클렌저~선케어) 관리\n• 비회원 즉시 등록 후 영구 보존 동기화\n• 1,600개 품목 실시간 검색 및 등록", C_LIGHT_BLUE, C_CYAN),
    ("ANALYSIS", "표준 데이터 기반 분석", "결정론적 룰 엔진", "• 식약처 고시 3대 기능성(미백/주름/자외선)\n• 25종 알레르기 & 382종 오일류 세분화\n• 환각 없는 Python 집합 연산(Set ∩ Set)", C_LIGHT_PURPLE, C_PURPLE),
    ("COMPARISON", "구매 전 1:1 정밀 비교", "소비 방어 의사결정", "• 구매 후보 제품 vs 내 화장대 1:1 대조\n• 🟣 기능성 🟡 공통 성분 하이라이트\n• 3줄 요약 리포트로 불필요한 지출 차단", C_LIGHT_PINK, C_PINK)
]

for i, (tag, title, sub, bullets, bg_c, accent_c) in enumerate(pillars):
    left = Inches(0.8 + i * 3.95)
    c = add_card(s3, left, Inches(1.8), Inches(3.8), Inches(4.8), bg_color=C_WHITE)
    
    # Pill
    p_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left + Inches(0.3), Inches(2.1), Inches(1.6), Inches(0.3))
    p_box.fill.solid()
    p_box.fill.fore_color.rgb = bg_c
    p_box.line.color.rgb = accent_c
    tf_pb = p_box.text_frame
    p_tag = tf_pb.paragraphs[0]
    p_tag.alignment = PP_ALIGN.CENTER
    r_tag = p_tag.add_run()
    r_tag.text = tag
    r_tag.font.name = "Pretendard"
    r_tag.font.size = Pt(10)
    r_tag.font.bold = True
    r_tag.font.color.rgb = accent_c
    
    tb = s3.shapes.add_textbox(left + Inches(0.3), Inches(2.55), Inches(3.2), Inches(3.8))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p1 = tf.paragraphs[0]
    r1 = p1.add_run()
    r1.text = title
    r1.font.name = "Pretendard"
    r1.font.size = Pt(16)
    r1.font.bold = True
    r1.font.color.rgb = C_DARK
    
    p_sub = tf.add_paragraph()
    r_sub = p_sub.add_run()
    r_sub.text = sub
    r_sub.font.name = "Pretendard"
    r_sub.font.size = Pt(11)
    r_sub.font.color.rgb = C_GRAY_TEXT
    
    p_b = tf.add_paragraph()
    p_b.space_before = Pt(16)
    r_b = p_b.add_run()
    r_b.text = bullets
    r_b.font.name = "Pretendard"
    r_b.font.size = Pt(12)
    r_b.font.color.rgb = C_DARK


# ==============================================================================
# SLIDE 04: PROBLEM DEFINITION
# ==============================================================================
s4 = prs.slides.add_slide(blank_layout)
set_slide_background(s4)
add_header(s4, 4, "PROBLEM DEFINITION", "화장품을 구매할 때 정보는 넘치지만, 내가 이미 가진 제품과 비교하기는 어렵습니다.")

# Left 3 Problem Cards
probs = [
    ("PAIN 01", "제품 정보의 단편화", "랭킹 1위 제품이라도 내 화장대에 있는 제품과 기능성이 겹치는지, 함께 발라도 되는지 알 수 없습니다."),
    ("PAIN 02", "전성분 직접 대조의 번거로움", "평균 30~50개에 달하는 복잡한 화학 성분표를 일일이 캡처하고 육안으로 비교하다 결국 포기합니다."),
    ("PAIN 03", "기존 제품과의 중복 및 방치", "기능성 성분 과다 중복으로 인한 피부 부담과 쓰지 못하고 버려지는 화장품 과소비가 반복됩니다.")
]

for i, (tag, title, desc) in enumerate(probs):
    top = Inches(1.8 + i * 1.6)
    c = add_card(s4, Inches(0.8), top, Inches(6.8), Inches(1.45), bg_color=C_WHITE)
    
    tb = s4.shapes.add_textbox(Inches(1.1), top + Inches(0.15), Inches(6.2), Inches(1.15))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = tag + "  |  " + title
    r0.font.name = "Pretendard"
    r0.font.size = Pt(13)
    r0.font.bold = True
    r0.font.color.rgb = C_PINK if i==0 else (C_PURPLE if i==1 else C_PRIMARY)
    
    p1 = tf.add_paragraph()
    p1.space_before = Pt(4)
    r1 = p1.add_run()
    r1.text = desc
    r1.font.name = "Pretendard"
    r1.font.size = Pt(11.5)
    r1.font.color.rgb = C_DARK

# Right Context Box (Actual Raw Ingredient Complexity Visual)
c_r = add_card(s4, Inches(7.9), Inches(1.8), Inches(4.6), Inches(4.65), bg_color=C_LIGHT_GRAY)
tb_r = s4.shapes.add_textbox(Inches(8.15), Inches(2.0), Inches(4.1), Inches(4.2))
tf_r = tb_r.text_frame
tf_r.word_wrap = True

p_rh = tf_r.paragraphs[0]
r_rh = p_rh.add_run()
r_rh.text = "실제 소비자가 마주하는 전성분표의 현실"
r_rh.font.name = "Pretendard"
r_rh.font.size = Pt(14)
r_rh.font.bold = True
r_rh.font.color.rgb = C_NAVY

p_rt = tf_r.add_paragraph()
p_rt.space_before = Pt(10)
r_rt = p_rt.add_run()
r_rt.text = (
    "정제수, 부틸렌글라이콜, 글리세린, 디프로필렌글라이콜, 1,2-헥산디올, "
    "나이아신아마이드(2.0%), 판테놀, 소듐하이알루로네이트, 하이드롤라이즈드하이알루로닉애씨드, "
    "베타인, 알란토인, 병풀추출물, 마치현추출물, 티트리잎오일, 카보머, 알기닌, "
    "디소듐이디티에이, 에틸헥실글리세린, 리모넨, 리날룰, 시트로넬올 ... (총 48종)"
)
r_rt.font.name = "Consolas"
r_rt.font.size = Pt(10)
r_rt.font.color.rgb = C_GRAY_TEXT

p_callout = tf_r.add_paragraph()
p_callout.space_before = Pt(14)
r_callout = p_callout.add_run()
r_callout.text = "⚠️ 문제점: 일반 소비자가 두 제품의 100개 성분을 대조하여 미백 중복(나이아신아마이드)과 알레르기 유발물질(리모넨)을 찾아내기는 사실상 불가능합니다."
r_callout.font.name = "Pretendard"
r_callout.font.size = Pt(11)
r_callout.font.bold = True
r_callout.font.color.rgb = C_PINK


# ==============================================================================
# SLIDE 05: USER PERSONA & JOURNEY
# ==============================================================================
s5 = prs.slides.add_slide(blank_layout)
set_slide_background(s5)
add_header(s5, 5, "USER PERSONA & JOURNEY", "새로운 제품에 관심이 생겨도 기존 제품과 비교하는 과정에서 포기하게 됩니다.")

# Left Persona Card (Clearly marked as virtual persona)
c_p = add_card(s5, Inches(0.8), Inches(1.8), Inches(3.6), Inches(4.8), bg_color=C_WHITE)
tb_p = s5.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(3.1), Inches(4.4))
tf_p = tb_p.text_frame
tf_p.word_wrap = True

p_p0 = tf_p.paragraphs[0]
r_p0 = p_p0.add_run()
r_p0.text = "TARGET PERSONA (가상 사용자)"
r_p0.font.name = "Pretendard"
r_p0.font.size = Pt(10)
r_p0.font.bold = True
r_p0.font.color.rgb = C_PURPLE

p_p1 = tf_p.add_paragraph()
p_p1.space_before = Pt(6)
r_p1 = p_p1.add_run()
r_p1.text = "이민지 (23세, 대학생)"
r_p1.font.name = "Pretendard"
r_p1.font.size = Pt(18)
r_p1.font.bold = True
r_p1.font.color.rgb = C_DARK

p_p2 = tf_p.add_paragraph()
p_p2.space_before = Pt(10)
r_p2 = p_p2.add_run()
r_p2.text = "• 피부 특성: 수분부족형 지성, 민감성\n• 주요 고민: 트러블 자국, 성분 과다 자극\n• 사용 패턴: SNS 추천템을 자주 구매하나 개봉 후 3개월 내 방치 빈번"
r_p2.font.name = "Pretendard"
r_p2.font.size = Pt(11.5)
r_p2.font.color.rgb = C_DARK

p_quote = tf_p.add_paragraph()
p_quote.space_before = Pt(16)
r_quote = p_quote.add_run()
r_quote.text = "\"유명하다는 세럼을 장바구니에 담았는데, 지금 쓰는 토너랑 같이 발라도 되는지 성분표를 봐도 도저히 모르겠어요.\""
r_quote.font.name = "Pretendard"
r_quote.font.size = Pt(11)
r_quote.font.italic = True
r_quote.font.color.rgb = C_PRIMARY

# Right User Journey (Before vs After)
# Before Journey
c_b = add_card(s5, Inches(4.7), Inches(1.8), Inches(7.8), Inches(2.25), bg_color=C_LIGHT_PINK, border_color=C_PINK)
tb_b = s5.shapes.add_textbox(Inches(4.95), Inches(1.95), Inches(7.3), Inches(1.95))
tf_b = tb_b.text_frame
tf_b.word_wrap = True

p_bh = tf_b.paragraphs[0]
r_bh = p_bh.add_run()
r_bh.text = "❌ 기존 여정 (Before Journey) : 비교 포기 및 충동 구매"
r_bh.font.name = "Pretendard"
r_bh.font.size = Pt(13)
r_bh.font.bold = True
r_bh.font.color.rgb = C_PINK

p_bf = tf_b.add_paragraph()
p_bf.space_before = Pt(8)
r_bf = p_bf.add_run()
r_bf.text = "SNS 인기템 발견 ──▶ 랭킹/리뷰 검색 ──▶ 복잡한 전성분 대조 포기 ──▶ 충동 결제 ──▶ 성분 중복 및 방치"
r_bf.font.name = "Pretendard"
r_bf.font.size = Pt(11.5)
r_bf.font.bold = True
r_bf.font.color.rgb = C_DARK

# After Journey
c_a = add_card(s5, Inches(4.7), Inches(4.35), Inches(7.8), Inches(2.25), bg_color=C_LIGHT_BLUE, border_color=C_CYAN)
tb_a = s5.shapes.add_textbox(Inches(4.95), Inches(4.5), Inches(7.3), Inches(1.95))
tf_a = tb_a.text_frame
tf_a.word_wrap = True

p_ah = tf_a.paragraphs[0]
r_ah = p_ah.add_run()
r_ah.text = "✅ Beauty Archive 도입 후 (After Journey) : 3초 성분 비교 & 합리적 소비"
r_ah.font.name = "Pretendard"
r_ah.font.size = Pt(13)
r_ah.font.bold = True
r_ah.font.color.rgb = C_CYAN

p_af = tf_a.add_paragraph()
p_af.space_before = Pt(8)
r_af = p_af.add_run()
r_af.text = "구매 고민 제품 검색 ──▶ 내 화장대 1:1 비교 (3초) ──▶ 미백 중복 & 알레르기 리포트 확인 ──▶ 합리적 구매 판단"
r_af.font.name = "Pretendard"
r_af.font.size = Pt(11.5)
r_af.font.bold = True
r_af.font.color.rgb = C_DARK


# ==============================================================================
# SLIDE 06: MVP SCOPE
# ==============================================================================
s6 = prs.slides.add_slide(blank_layout)
set_slide_background(s6)
add_header(s6, 6, "MVP SCOPE", "모든 뷰티 문제를 해결하기보다, '구매 전 제품 비교'라는 핵심 문제에 집중했습니다.", "기준 문서: PRD v5.6 / MVP 고정 범위 v1.7 (Must 10개 중 9개 달성, Should 7개 중 5개 달성)")

# In-Scope Card
c_in = add_card(s6, Inches(0.8), Inches(1.8), Inches(5.7), Inches(4.8), bg_color=C_WHITE, border_color=C_PRIMARY)
tb_in = s6.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.2), Inches(4.4))
tf_in = tb_in.text_frame
tf_in.word_wrap = True

p_inh = tf_in.paragraphs[0]
r_inh = p_inh.add_run()
r_inh.text = "🎯 MVP 핵심 확정 범위 (In-Scope)"
r_inh.font.name = "Pretendard"
r_inh.font.size = Pt(15)
r_inh.font.bold = True
r_inh.font.color.rgb = C_PRIMARY

items_in = [
    ("회원가입 & 로그인", "비회원 즉시 이용 + In-place Upgrade 데이터 보존"),
    ("개인 피부 프로필", "피부타입, 민감도, 고민, 5축 밸런스 설정"),
    ("내 화장대 & 루틴 5슬롯", "소장 제품 카테고리별 등록 및 루틴 순서 관리"),
    ("식약처 3대 기능성 분석", "미백/주름/자외선 기능성 성분 중복 자동 감지"),
    ("제품 간 1:1 & 3종 비교표", "오일류 4분할, 알레르기 25종, 공통성분 하이라이트"),
    ("성분 아카이브 (사전)", "2,751개 전성분 검색 및 함유 제품 역추적")
]
for title, desc in items_in:
    p = tf_in.add_paragraph()
    p.space_before = Pt(8)
    r_t = p.add_run()
    r_t.text = f"• {title}: "
    r_t.font.bold = True
    r_t.font.size = Pt(11)
    r_t.font.color.rgb = C_DARK
    r_d = p.add_run()
    r_d.text = desc
    r_d.font.size = Pt(10.5)
    r_d.font.color.rgb = C_GRAY_TEXT

# Out-of-Scope Card
c_out = add_card(s6, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.8), bg_color=C_WHITE, border_color=C_PINK)
tb_out = s6.shapes.add_textbox(Inches(7.05), Inches(2.0), Inches(5.2), Inches(4.4))
tf_out = tb_out.text_frame
tf_out.word_wrap = True

p_outh = tf_out.paragraphs[0]
r_outh = p_outh.add_run()
r_outh.text = "🚫 전략적 비목표 (Out of Scope / Non-Goals)"
r_outh.font.name = "Pretendard"
r_outh.font.size = Pt(15)
r_outh.font.bold = True
r_outh.font.color.rgb = C_PINK

items_out = [
    ("의료적 피부 진단 및 처방", "화장품법상 의학적 오인 방지를 위해 질환 치료 배제"),
    ("사설 안전성/유해도 점수 (0~100점)", "주관적 등급화 대신 식약처 고시 객관적 팩트만 제공"),
    ("인앱 상업 커머스 결제", "광고·구매 유도가 아닌 소비 방어 철학 유지"),
    ("자동 대체 상품 추천 알고리즘", "MVP 이후 데이터 고도화 단계로 배정"),
    ("미구현 실시간 AI 백엔드 스트리밍", "EVE 챗봇은 시연용 모의 위젯으로 안전성 확보"),
    ("OCR 영수증/단상자 실시간 인식", "향후 4A 로드맵 Archive 단계로 계획")
]
for title, desc in items_out:
    p = tf_out.add_paragraph()
    p.space_before = Pt(8)
    r_t = p.add_run()
    r_t.text = f"• {title}: "
    r_t.font.bold = True
    r_t.font.size = Pt(11)
    r_t.font.color.rgb = C_DARK
    r_d = p.add_run()
    r_d.text = desc
    r_d.font.size = Pt(10.5)
    r_d.font.color.rgb = C_GRAY_TEXT


# ==============================================================================
# SLIDE 07: CORE UX/UI
# ==============================================================================
s7 = prs.slides.add_slide(blank_layout)
set_slide_background(s7)
add_header(s7, 7, "CORE UX/UI", "사용자의 보유 제품을 중심으로 탐색부터 분석까지 하나의 흐름으로 연결했습니다.")

screens = [
    ("1. 피부 프로필 & 5축", "captured_screens/04_profile.png", "개인 피부타입과 유수분 5축 밸런스 설정"),
    ("2. 내 화장대 컬렉션", "captured_screens/05_vanity.png", "소장 제품 카테고리별 등록 및 루틴 관리"),
    ("3. 구매 후보 탐색", "captured_screens/06_explore.png", "1,600개 품목 실시간 검색 및 비교 담기"),
    ("4. 성분 비교 분석표", "captured_screens/07_compare.png", "기능성 중복 & 공통 성분 3줄 리포트")
]

for i, (title, img_path, desc) in enumerate(screens):
    left = Inches(0.8 + i * 2.95)
    c = add_card(s7, left, Inches(1.8), Inches(2.8), Inches(4.8), bg_color=C_WHITE)
    
    # Title
    tb = s7.shapes.add_textbox(left + Inches(0.15), Inches(1.9), Inches(2.5), Inches(0.4))
    tf = tb.text_frame
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title
    r.font.name = "Pretendard"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = C_PRIMARY
    
    # Screenshot image
    if os.path.exists(img_path):
        s7.shapes.add_picture(img_path, left + Inches(0.2), Inches(2.35), Inches(2.4), Inches(3.6))
    
    # Description
    tb_d = s7.shapes.add_textbox(left + Inches(0.15), Inches(6.05), Inches(2.5), Inches(0.5))
    tf_d = tb_d.text_frame
    tf_d.word_wrap = True
    p_d = tf_d.paragraphs[0]
    r_d = p_d.add_run()
    r_d.text = desc
    r_d.font.name = "Pretendard"
    r_d.font.size = Pt(9.5)
    r_d.font.color.rgb = C_GRAY_TEXT


# ==============================================================================
# SLIDE 08: LIVE DEMO
# ==============================================================================
s8 = prs.slides.add_slide(blank_layout)
set_slide_background(s8)
add_header(s8, 8, "LIVE DEMO (2분 현장 시연)", "내 화장대를 기준으로 새로운 제품을 비교하고, 실제 데이터에 추가하는 과정을 보여드립니다.")

# Left 2-min Demo Flow Table
c_flow = add_card(s8, Inches(0.8), Inches(1.8), Inches(7.5), Inches(4.8), bg_color=C_WHITE)
tb_fl = s8.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(7.0), Inches(4.4))
tf_fl = tb_fl.text_frame
tf_fl.word_wrap = True

p_flh = tf_fl.paragraphs[0]
r_flh = p_flh.add_run()
r_flh.text = "⏱️ 2분 라이브 시연 체크포인트 (회원 로그인 + 하이브리드 시연)"
r_flh.font.name = "Pretendard"
r_flh.font.size = Pt(14)
r_flh.font.bold = True
r_flh.font.color.rgb = C_PRIMARY

steps = [
    ("00~10초", "데모 회원 로그인", "개인화 프로필 및 서버 화장대 동기화 진입"),
    ("10~30초", "개인화 홈 확인", "피부 프로필, 5축 밸런스, 맞춤 분석 배지 확인"),
    ("30~50초", "구매 후보 탐색", "탐색 탭에서 '아누아 어성초 앰플' 검색"),
    ("50~75초", "EVE 중복 질문", "EVE 위젯에서 기존 앰플과의 중복 여부 확인 (※ Mock 위젯)"),
    ("75~100초", "화장대 새 제품 추가", "구매 결정 시뮬레이션 후 내 화장대에 추가"),
    ("100~120초", "홈 갱신 확인", "화장대 제품 수(3개) 및 분석 리포트 즉시 갱신 확인")
]

for time_str, action, desc in steps:
    p = tf_fl.add_paragraph()
    p.space_before = Pt(6)
    r_time = p.add_run()
    r_time.text = f"[{time_str}] "
    r_time.font.bold = True
    r_time.font.size = Pt(11)
    r_time.font.color.rgb = C_PURPLE
    
    r_act = p.add_run()
    r_act.text = f"{action} : "
    r_act.font.bold = True
    r_act.font.size = Pt(11)
    r_act.font.color.rgb = C_DARK
    
    r_desc = p.add_run()
    r_desc.text = desc
    r_desc.font.size = Pt(10.5)
    r_desc.font.color.rgb = C_GRAY_TEXT

# Right Callout & Image
c_call = add_card(s8, Inches(8.6), Inches(1.8), Inches(3.9), Inches(4.8), bg_color=C_LIGHT_PURPLE, border_color=C_PURPLE)
tb_call = s8.shapes.add_textbox(Inches(8.85), Inches(2.0), Inches(3.4), Inches(4.4))
tf_call = tb_call.text_frame
tf_call.word_wrap = True

p_ch = tf_call.paragraphs[0]
r_ch = p_ch.add_run()
r_ch.text = "시연 시작 멘트"
r_ch.font.name = "Pretendard"
r_ch.font.size = Pt(13)
r_ch.font.bold = True
r_ch.font.color.rgb = C_PURPLE

p_cm = tf_call.add_paragraph()
p_cm.space_before = Pt(8)
r_cm = p_cm.add_run()
r_cm.text = "\"비회원 바로 체험도 지원하지만, 오늘은 개인 프로필과 맞춤 분석, 서버 화장대 동기화까지 보여드리기 위해 준비된 데모 계정으로 로그인하겠습니다.\""
r_cm.font.name = "Pretendard"
r_cm.font.size = Pt(11)
r_cm.font.italic = True
r_cm.font.color.rgb = C_DARK

p_cw = tf_call.add_paragraph()
p_cw.space_before = Pt(14)
r_cw = p_cw.add_run()
r_cw.text = "🛡️ 시연 검증 및 안전성 가이드:\n• EVE 챗봇은 시연 안정성을 위해 3종 핵심 질문 칩 기반 템플릿 모드로 동작합니다.\n• 100% 실제 배포된 Vercel 프로덕션 환경에서 시연을 진행합니다."
r_cw.font.name = "Pretendard"
r_cw.font.size = Pt(10)
r_cw.font.color.rgb = C_GRAY_TEXT


# ==============================================================================
# SLIDE 09: DATA & DETERMINISTIC ANALYSIS ENGINE
# ==============================================================================
s9 = prs.slides.add_slide(blank_layout)
set_slide_background(s9)
add_header(s9, 9, "DATA & DETERMINISTIC ANALYSIS ENGINE", "분석 결과의 일관성을 위해 표준화된 성분 데이터와 결정론적 룰 엔진을 사용했습니다.")

# Top 4 Verified Metrics Cards
db_metrics = [
    ("1,600개", "화장품 마스터 DB", "네이버/올리브영 인기 품목", C_PRIMARY),
    ("2,751종", "표준 전성분 사전", "식약처 표준 원료 매핑", C_PURPLE),
    ("59,598건", "제품-성분 관계 매핑", "N:M 다대다 관계 구축", C_PINK),
    ("1,423건", "식약처 기능성 심사", "3대 기능성(미백/주름/UV)", C_CYAN)
]

for i, (val, title, sub, color) in enumerate(db_metrics):
    left = Inches(0.8 + i * 2.95)
    c = add_card(s9, left, Inches(1.8), Inches(2.8), Inches(1.3), bg_color=C_WHITE)
    tb = s9.shapes.add_textbox(left + Inches(0.15), Inches(1.85), Inches(2.5), Inches(1.15))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = val
    r0.font.name = "Pretendard"
    r0.font.size = Pt(20)
    r0.font.bold = True
    r0.font.color.rgb = color
    
    p1 = tf.add_paragraph()
    r1 = p1.add_run()
    r1.text = title
    r1.font.name = "Pretendard"
    r1.font.size = Pt(10.5)
    r1.font.bold = True
    r1.font.color.rgb = C_DARK
    
    p2 = tf.add_paragraph()
    r2 = p2.add_run()
    r2.text = sub
    r2.font.name = "Pretendard"
    r2.font.size = Pt(9)
    r2.font.color.rgb = C_GRAY_TEXT

# Bottom Left: 4-Step Pipeline Box
c_pipe = add_card(s9, Inches(0.8), Inches(3.3), Inches(6.8), Inches(3.3), bg_color=C_WHITE)
tb_pi = s9.shapes.add_textbox(Inches(1.05), Inches(3.45), Inches(6.3), Inches(3.0))
tf_pi = tb_pi.text_frame
tf_pi.word_wrap = True

p_ph = tf_pi.paragraphs[0]
r_ph = p_ph.add_run()
r_ph.text = "🔄 정규화 데이터 처리 및 분석 파이프라인"
r_ph.font.name = "Pretendard"
r_ph.font.size = Pt(13)
r_ph.font.bold = True
r_ph.font.color.rgb = C_NAVY

pipe_steps = [
    ("1. 원천 데이터 수집", "공공데이터 및 크롤링 원시 전성분 텍스트"),
    ("2. 성분명 정규화", "Gemini 정규표현식 보조로 오탈자/유의어 정제"),
    ("3. 표준 매핑 적재", "표준 ingredient_id 부여 및 59,598건 관계 테이블 적재"),
    ("4. 결정론적 룰 엔진", "Python 집합 연산(Set ∩ Set)으로 공통 성분 추출")
]
for title, desc in pipe_steps:
    p = tf_pi.add_paragraph()
    p.space_before = Pt(4)
    r_t = p.add_run()
    r_t.text = f"• {title}: "
    r_t.font.bold = True
    r_t.font.size = Pt(10.5)
    r_t.font.color.rgb = C_DARK
    r_d = p.add_run()
    r_d.text = desc
    r_d.font.size = Pt(10)
    r_d.font.color.rgb = C_GRAY_TEXT

# Bottom Right: Rule Engine vs LLM Box
c_code = add_card(s9, Inches(7.8), Inches(3.3), Inches(4.7), Inches(3.3), bg_color=C_LIGHT_PURPLE)
tb_cd = s9.shapes.add_textbox(Inches(8.05), Inches(3.45), Inches(4.2), Inches(3.0))
tf_cd = tb_cd.text_frame
tf_cd.word_wrap = True

p_cdh = tf_cd.paragraphs[0]
r_cdh = p_cdh.add_run()
r_cdh.text = "⚡ 결정론적 룰 엔진 (Deterministic Engine)"
r_cdh.font.name = "Pretendard"
r_cdh.font.size = Pt(13)
r_cdh.font.bold = True
r_cdh.font.color.rgb = C_PURPLE

p_cdc = tf_cd.add_paragraph()
p_cdc.space_before = Pt(6)
r_cdc = p_cdc.add_run()
r_cdc.text = (
    "# backend/features/analysis/service.py\n"
    "def calculate_overlap(prod_a_ids, prod_b_ids):\n"
    "    # LLM 환각 없는 100% Python 집합 교집합\n"
    "    common_ids = set(prod_a_ids) & set(prod_b_ids)\n"
    "    return get_verified_functional_tags(common_ids)\n"
    "\n"
    "• 환각(Hallucination) 0% 보장\n"
    "• 데이터 미매핑 시 임의 추정 없이 '판정 보류' 처리"
)
r_cdc.font.name = "Consolas"
r_cdc.font.size = Pt(9.5)
r_cdc.font.color.rgb = C_DARK


# ==============================================================================
# SLIDE 10: GEMINI UTILIZATION
# ==============================================================================
s10 = prs.slides.add_slide(blank_layout)
set_slide_background(s10)
add_header(s10, 10, "GEMINI UTILIZATION", "Gemini를 기획부터 데이터 정리, 개발 검토까지 전 주기의 AI 협업 도구로 활용했습니다.")

gemini_cards = [
    ("Phase 1. 기획 & 리서치", "화장품법 표시기준 및 페인포인트 분석", "• 화장품 전성분 표시제 법령 리서치\n• 20대 여성의 소비 패턴 및 성분 고민 분석\n• PRD v5.6 핵심 기능 범위 구조화 지원", C_LIGHT_BLUE, C_CYAN),
    ("Phase 2. 데이터 전처리", "비정형 전성분 텍스트 정규화", "• 브랜드별 상이한 성분 표기 오탈자 정제\n• 유의어/동의어 매핑용 정규표현식 초안 생성\n• 2,751종 표준 사전 구축 시간 70% 단축", C_LIGHT_PURPLE, C_PURPLE),
    ("Phase 3. 아키텍처 & 로드맵", "Vertex AI 클라우드 전환 설계", "• MVP: Gemini API 기반 빠른 프로토타이핑\n• 엔터프라이즈 보안 & IAM 권한 분리\n• 향후 Google Cloud Vertex AI 전환 로드맵", C_LIGHT_PINK, C_PINK)
]

for i, (title, sub, bullets, bg_c, color) in enumerate(gemini_cards):
    left = Inches(0.8 + i * 3.95)
    c = add_card(s10, left, Inches(1.8), Inches(3.8), Inches(3.2), bg_color=C_WHITE)
    
    tb = s10.shapes.add_textbox(left + Inches(0.25), Inches(2.0), Inches(3.3), Inches(2.8))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = title
    r0.font.name = "Pretendard"
    r0.font.size = Pt(14)
    r0.font.bold = True
    r0.font.color.rgb = color
    
    p_sub = tf.add_paragraph()
    r_sub = p_sub.add_run()
    r_sub.text = sub
    r_sub.font.name = "Pretendard"
    r_sub.font.size = Pt(10.5)
    r_sub.font.color.rgb = C_GRAY_TEXT
    
    p_b = tf.add_paragraph()
    p_b.space_before = Pt(10)
    r_b = p_b.add_run()
    r_b.text = bullets
    r_b.font.name = "Pretendard"
    r_b.font.size = Pt(11)
    r_b.font.color.rgb = C_DARK

# Bottom Disclaimer Bar
c_disc = add_card(s10, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.4), bg_color=C_LIGHT_GRAY)
tb_disc = s10.shapes.add_textbox(Inches(1.05), Inches(5.35), Inches(11.2), Inches(1.1))
tf_disc = tb_disc.text_frame
tf_disc.word_wrap = True

p_dh = tf_disc.paragraphs[0]
r_dh = p_dh.add_run()
r_dh.text = "🛡️ 사실 검증 원칙 준수 고지"
r_dh.font.name = "Pretendard"
r_dh.font.size = Pt(12)
r_dh.font.bold = True
r_dh.font.color.rgb = C_NAVY

p_dt = tf_disc.add_paragraph()
p_dt.space_before = Pt(4)
r_dt = p_dt.add_run()
r_dt.text = (
    "• Gemini는 기획, 정규화, 개발 검토의 지능형 코파일럿으로 활용되었으며, 런타임 성분 분석 계산을 임의로 수행하지 않았습니다.\n"
    "• 성분 중복 판정은 100% Python 결정론적 엔진으로 산출되며, Vertex AI는 엔터프라이즈 보안을 위한 차기 인프라 로드맵입니다."
)
r_dt.font.name = "Pretendard"
r_dt.font.size = Pt(10.5)
r_dt.font.color.rgb = C_DARK


# ==============================================================================
# SLIDE 11: ANTIGRAVITY IMPLEMENTATION
# ==============================================================================
s11 = prs.slides.add_slide(blank_layout)
set_slide_background(s11)
add_header(s11, 11, "ANTIGRAVITY IMPLEMENTATION", "Antigravity를 활용해 기획한 기능을 실제 서비스 코드와 동작하는 프로토타입으로 구현했습니다.")

# Left Workflow Box
c_ag = add_card(s11, Inches(0.8), Inches(1.8), Inches(6.5), Inches(4.8), bg_color=C_WHITE)
tb_ag = s11.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(6.0), Inches(4.4))
tf_ag = tb_ag.text_frame
tf_ag.word_wrap = True

p_agh = tf_ag.paragraphs[0]
r_agh = p_agh.add_run()
r_agh.text = "🤖 Antigravity Agentic 개발 워크플로우"
r_agh.font.name = "Pretendard"
r_agh.font.size = Pt(14)
r_agh.font.bold = True
r_agh.font.color.rgb = C_PRIMARY

ag_steps = [
    ("1. 기획 요구사항 브리프", "PRD 및 화면설계서 기반 기능 명세 전달"),
    ("2. 에이전틱 컨텍스트 추론", "프론트(Jinja2)와 백엔드(FastAPI) 다중 파일 동시 분석"),
    ("3. 풀스택 코드 구현 & 리팩터링", "UI 컴포넌트 모듈화 및 N+1 쿼리 최적화 로직 반영"),
    ("4. 자동화 테스트 스위트 검증", "pytest 545개 테스트 케이스 생성 및 100% 통과 검증")
]
for title, desc in ag_steps:
    p = tf_ag.add_paragraph()
    p.space_before = Pt(8)
    r_t = p.add_run()
    r_t.text = f"{title}\n"
    r_t.font.bold = True
    r_t.font.size = Pt(11.5)
    r_t.font.color.rgb = C_DARK
    r_d = p.add_run()
    r_d.text = f"  └ {desc}"
    r_d.font.size = Pt(10.5)
    r_d.font.color.rgb = C_GRAY_TEXT

# Right Test Result Box
c_test = add_card(s11, Inches(7.5), Inches(1.8), Inches(5.0), Inches(4.8), bg_color=C_LIGHT_GRAY)
tb_ts = s11.shapes.add_textbox(Inches(7.75), Inches(2.0), Inches(4.5), Inches(4.4))
tf_ts = tb_ts.text_frame
tf_ts.word_wrap = True

p_tsh = tf_ts.paragraphs[0]
r_tsh = p_tsh.add_run()
r_tsh.text = "🧪 실제 자동화 테스트 스위트 검증 결과"
r_tsh.font.name = "Pretendard"
r_tsh.font.size = Pt(13)
r_tsh.font.bold = True
r_tsh.font.color.rgb = C_DARK

p_code = tf_ts.add_paragraph()
p_code.space_before = Pt(8)
r_code = p_code.add_run()
r_code.text = (
    "============================= test session =============================\n"
    "platform win32 -- Python 3.11.9, pytest-8.3.5\n"
    "rootdir: C:\\Users\\user\\Desktop\\beauty-archive\n"
    "collected 545 items\n"
    "\n"
    "tests/features/analysis/test_comparison.py ....... [PASSED]\n"
    "tests/features/analysis/test_performance.py ...... [PASSED]\n"
    "tests/features/products/test_products.py ......... [PASSED]\n"
    "tests/features/chatbot/test_gemini_live.py ....... [PASSED]\n"
    "tests/test_check_seed.py ......................... [PASSED]\n"
    "tests/test_postgres_integration.py ............... [SKIPPED]\n"
    "\n"
    "============ 544 passed, 1 skipped in 301.27s (100%) ============"
)
r_code.font.name = "Consolas"
r_code.font.size = Pt(8.5)
r_code.font.color.rgb = C_PRIMARY


# ==============================================================================
# SLIDE 12: PROBLEM SOLVING
# ==============================================================================
s12 = prs.slides.add_slide(blank_layout)
set_slide_background(s12)
add_header(s12, 12, "PROBLEM SOLVING", "실제 개발 과정에서 발생한 성능 병목과 사용자 경험 문제를 분석하고 개선했습니다.")

# Left 15s -> 1.5s Latency Box
c_lat = add_card(s12, Inches(0.8), Inches(1.8), Inches(5.7), Inches(4.8), bg_color=C_WHITE, border_color=C_PRIMARY)
tb_lat = s12.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(5.2), Inches(4.4))
tf_lat = tb_lat.text_frame
tf_lat.word_wrap = True

p_lh = tf_lat.paragraphs[0]
r_lh = p_lh.add_run()
r_lh.text = "⚡ 성능 개선: 응답시간 약 90% 단축"
r_lh.font.name = "Pretendard"
r_lh.font.size = Pt(14)
r_lh.font.bold = True
r_lh.font.color.rgb = C_PRIMARY

p_stat = tf_lat.add_paragraph()
p_stat.space_before = Pt(8)
r_stat = p_stat.add_run()
r_stat.text = "초기 약 15.0초  ──▶  개선 후 약 1.5초"
r_stat.font.name = "Pretendard"
r_stat.font.size = Pt(18)
r_stat.font.bold = True
r_stat.font.color.rgb = C_PINK

lat_bullets = [
    ("1. 병목 원인", "성분 조회 시 N+1 반복 단건 SELECT + 대륙 간 네트워크 RTT(미국 서부 Vercel ↔ 서울 Supabase)"),
    ("2. 쿼리 배치화", "개별 조회를 IN 절 기반 get_product_facts_many 일괄 쿼리로 통합 및 인메모리 캐싱"),
    ("3. 서버 리전 정렬", "Vercel Functions 리전을 Supabase DB와 동일한 서울(ap-northeast-2)로 일치"),
    ("4. 회귀 방지", "before_cursor_execute 이벤트 훅을 통한 쿼리 수 임계값 자동 검증")
]
for title, desc in lat_bullets:
    p = tf_lat.add_paragraph()
    p.space_before = Pt(6)
    r_t = p.add_run()
    r_t.text = f"• {title}: "
    r_t.font.bold = True
    r_t.font.size = Pt(10.5)
    r_t.font.color.rgb = C_DARK
    r_d = p.add_run()
    r_d.text = desc
    r_d.font.size = Pt(10)
    r_d.font.color.rgb = C_GRAY_TEXT

# Right In-place Upgrade Box
c_arch = add_card(s12, Inches(6.8), Inches(1.8), Inches(5.7), Inches(4.8), bg_color=C_WHITE, border_color=C_PURPLE)
tb_ar = s12.shapes.add_textbox(Inches(7.05), Inches(2.0), Inches(5.2), Inches(4.4))
tf_ar = tb_ar.text_frame
tf_ar.word_wrap = True

p_arh = tf_ar.paragraphs[0]
r_arh = p_arh.add_run()
r_arh.text = "🔄 In-place Upgrade 온보딩 아키텍처"
r_arh.font.name = "Pretendard"
r_arh.font.size = Pt(14)
r_arh.font.bold = True
r_arh.font.color.rgb = C_PURPLE

ar_bullets = [
    ("1. 초기 문제", "가입 시 설문 단계가 길어 서비스 체험 전 초기 이탈율 상승 (1차 UT 발견)"),
    ("2. 비회원 체험", "LocalStorage 기반 게스트 세션으로 즉시 화장대 등록 및 성분 비교 지원"),
    ("3. 회원 전환", "가입/로그인 시 비회원으로 작성한 화장대 데이터를 서버 DB로 100% 무손실 이전"),
    ("4. 법적 준수", "개인정보보호법 제22조에 따른 명시적 동의 체크박스 및 전용 약관 모달 적용")
]
for title, desc in ar_bullets:
    p = tf_ar.add_paragraph()
    p.space_before = Pt(8)
    r_t = p.add_run()
    r_t.text = f"• {title}: "
    r_t.font.bold = True
    r_t.font.size = Pt(10.5)
    r_t.font.color.rgb = C_DARK
    r_d = p.add_run()
    r_d.text = desc
    r_d.font.size = Pt(10)
    r_d.font.color.rgb = C_GRAY_TEXT


# ==============================================================================
# SLIDE 13: TEAMWORK
# ==============================================================================
s13 = prs.slides.add_slide(blank_layout)
set_slide_background(s13)
add_header(s13, 13, "TEAMWORK", "각자의 전문 역할이 데이터, 백엔드, 프론트엔드로 연결되어 하나의 서비스로 완성됐습니다.")

team_members = [
    ("H 이준형", "PM / 프론트엔드", "기획 총괄 & UI/UX 디자인", "• PRD v5.6 및 화면설계서 수립\n• 5개 탭 반응형 디자인 시스템\n• Jinja2 템플릿 컴포넌트 모듈화\n• 12/22 최종 발표 총괄", C_LIGHT_BLUE, C_CYAN),
    ("J 이지현", "데이터 엔지니어", "데이터 파이프라인 & QA", "• 1,600개 제품 & 2,751개 성분 정제\n• 59,598건 매핑 무결성 검증\n• 25종 알레르기 & 382종 오일류 태깅\n• 20대 여성 1차 심층 UT 총괄", C_LIGHT_PURPLE, C_PURPLE),
    ("M 민서영", "백엔드 엔지니어", "분석 엔진 & 인프라", "• 결정론적 룰 엔진(Set ∩ Set) 구축\n• FastAPI 6대 라우터 & SQLite/PG 듀얼\n• N+1 쿼리 최적화(15s→1.5s)\n• Vercel/Supabase 배포 & 머지 관리", C_LIGHT_PINK, C_PINK)
]

for i, (name, role, summary, bullets, bg_c, color) in enumerate(team_members):
    left = Inches(0.8 + i * 3.95)
    c = add_card(s13, left, Inches(1.8), Inches(3.8), Inches(4.0), bg_color=C_WHITE)
    
    tb = s13.shapes.add_textbox(left + Inches(0.25), Inches(2.0), Inches(3.3), Inches(3.6))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = name
    r0.font.name = "Pretendard"
    r0.font.size = Pt(16)
    r0.font.bold = True
    r0.font.color.rgb = color
    
    p_role = tf.add_paragraph()
    r_role = p_role.add_run()
    r_role.text = f"{role}  |  {summary}"
    r_role.font.name = "Pretendard"
    r_role.font.size = Pt(11)
    r_role.font.bold = True
    r_role.font.color.rgb = C_DARK
    
    p_b = tf.add_paragraph()
    p_b.space_before = Pt(12)
    r_b = p_b.add_run()
    r_b.text = bullets
    r_b.font.name = "Pretendard"
    r_b.font.size = Pt(11)
    r_b.font.color.rgb = C_DARK

# Bottom Merge History Box
c_merge = add_card(s13, Inches(0.8), Inches(6.0), Inches(11.7), Inches(0.9), bg_color=C_LIGHT_GRAY)
tb_mg = s13.shapes.add_textbox(Inches(1.05), Inches(6.1), Inches(11.2), Inches(0.7))
tf_mg = tb_mg.text_frame
p_mg = tf_mg.paragraphs[0]
r_mg = p_mg.add_run()
r_mg.text = "🤝 체계적 형상 관리 (충돌이력.md) : feature/work_* 브랜치 분리와 중앙 집중식 머지 매니저(M) 제도를 통해 10일간 코드 및 데이터 손실 0건 달성"
r_mg.font.name = "Pretendard"
r_mg.font.size = Pt(11)
r_mg.font.bold = True
r_mg.font.color.rgb = C_NAVY


# ==============================================================================
# SLIDE 14: USER TESTING
# ==============================================================================
s14 = prs.slides.add_slide(blank_layout)
set_slide_background(s14)
add_header(s14, 14, "USER TESTING", "실제 사용자 피드백을 통해 기능의 이해도와 사용 과정의 문제를 확인하고 신속히 피벗했습니다.")

# Left UT Overview
c_ut = add_card(s14, Inches(0.8), Inches(1.8), Inches(3.6), Inches(4.8), bg_color=C_WHITE)
tb_ut = s14.shapes.add_textbox(Inches(1.05), Inches(2.0), Inches(3.1), Inches(4.4))
tf_ut = tb_ut.text_frame
tf_ut.word_wrap = True

p_uth = tf_ut.paragraphs[0]
r_uth = p_uth.add_run()
r_uth.text = "👥 1차 심층 UT 개요"
r_uth.font.name = "Pretendard"
r_uth.font.size = Pt(14)
r_uth.font.bold = True
r_uth.font.color.rgb = C_PRIMARY

p_utd = tf_ut.add_paragraph()
p_utd.space_before = Pt(8)
r_utd = p_utd.add_run()
r_utd.text = (
    "• 대상: 20~24세 여성 4명\n"
    "• 방식: 시나리오 기반 1:1 심층 인터뷰\n"
    "• 주요 검증 동선: 온보딩 → 화장대 등록 → 성분 비교 → 루틴 점검\n\n"
    "👍 긍정 피드백:\n"
    "\"새 제품 살 때 내가 쓰는 제품과 겹치는 성분이 뭔지 바로 보여서 안심돼요.\""
)
r_utd.font.name = "Pretendard"
r_utd.font.size = Pt(11)
r_utd.font.color.rgb = C_DARK

# Right Feedback -> Problem -> Pivot Table
ut_pivots = [
    ("피드백 1: 홈 화면 미니 캘린더 혼란", "달력을 눌러도 실제 다이어리 작성이 안 되어 더미 UI로 인식", "미연동 캘린더 전면 제거 후 '즉시 성분 비교(VS)' 배너로 개편"),
    ("피드백 2: 초기 온보딩 질문 피로", "가입 시 피부 질문이 길어 서비스 진입 전 이탈 위험", "약관 동의 즉시 홈 진입하는 In-place Upgrade 온보딩으로 전환"),
    ("피드백 3: 가격 표기 가독성", "숫자가 붙어 있어 가격을 한눈에 알아보기 어려움", "전체 제품 가격에 천 단위 쉼표 포맷팅 (32,000원) 적용")
]

for i, (fb, prob, sol) in enumerate(ut_pivots):
    top = Inches(1.8 + i * 1.6)
    c = add_card(s14, Inches(4.7), top, Inches(7.8), Inches(1.45), bg_color=C_WHITE)
    tb = s14.shapes.add_textbox(Inches(4.95), top + Inches(0.12), Inches(7.3), Inches(1.2))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = fb
    r0.font.name = "Pretendard"
    r0.font.size = Pt(12)
    r0.font.bold = True
    r0.font.color.rgb = C_PURPLE
    
    p1 = tf.add_paragraph()
    r1 = p1.add_run()
    r1.text = f"• 문제점: {prob}\n• 신속 피벗 조치: {sol}"
    r1.font.name = "Pretendard"
    r1.font.size = Pt(10.5)
    r1.font.color.rgb = C_DARK


# ==============================================================================
# SLIDE 15: LIMITATIONS & ROADMAP
# ==============================================================================
s15 = prs.slides.add_slide(blank_layout)
set_slide_background(s15)
add_header(s15, 15, "LIMITATIONS & ROADMAP", "정확한 데이터 기반을 시작으로 개인의 뷰티 의사결정을 지원하는 서비스로 확장합니다.")

# Top Limitations Card
c_lim = add_card(s15, Inches(0.8), Inches(1.8), Inches(11.7), Inches(1.5), bg_color=C_LIGHT_PINK, border_color=C_PINK)
tb_lim = s15.shapes.add_textbox(Inches(1.05), Inches(1.9), Inches(11.2), Inches(1.3))
tf_lim = tb_lim.text_frame
tf_lim.word_wrap = True

p_lh = tf_lim.paragraphs[0]
r_lh = p_lh.add_run()
r_lh.text = "⚠️ 현재 MVP의 솔직한 기술적 한계 (Honest Limitations)"
r_lh.font.name = "Pretendard"
r_lh.font.size = Pt(12.5)
r_lh.font.bold = True
r_lh.font.color.rgb = C_PINK

p_lt = tf_lim.add_paragraph()
p_lt.space_before = Pt(4)
r_lt = p_lt.add_run()
r_lt.text = (
    "1. 데이터 범위: 1,600개 품목 제한 및 미등록 제품 수기 등록 부재  |  "
    "2. 성분 함량(%): 전성분 표기법상 구체적 농도 비공개(영업비밀)\n"
    "3. 동기화: 게스트 모드 로컬스토리지 의존성  |  "
    "4. AI 연동: EVE 챗봇 런타임 Gemini API 실시간 연동 미연결 (Mock 위젯 상태)"
)
r_lt.font.name = "Pretendard"
r_lt.font.size = Pt(10)
r_lt.font.color.rgb = C_DARK

# Bottom 4A Roadmap Cards
roadmap = [
    ("ARCHIVE", "기록의 확장", "• 단상자 전성분 OCR 인식\n• 올리브영 바코드 스캔\n• 커스텀 제품 직접 등록", C_CYAN),
    ("ANALYZE", "분석의 심화", "• 개인 피부고민 가중치\n• 공인 문헌 기반 성분 상충\n• 레티놀+AHA 배합 주의", C_PURPLE),
    ("ARRANGE", "관리의 자동화", "• 모닝/나이트 루틴 분배\n• 화장품 개봉일자 기록\n• 유효기간 D-Day 알림", C_PRIMARY),
    ("ASSIST", "지능형 조력", "• Gemini 2.5 Flash RAG 연동\n• 내 화장대 기반 팩트 Q&A\n• 의학적 오인 방지 가드레일", C_PINK)
]

for i, (tag, title, bullets, color) in enumerate(roadmap):
    left = Inches(0.8 + i * 2.95)
    c = add_card(s15, left, Inches(3.5), Inches(2.8), Inches(3.1), bg_color=C_WHITE)
    
    tb = s15.shapes.add_textbox(left + Inches(0.2), Inches(3.65), Inches(2.4), Inches(2.8))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p0 = tf.paragraphs[0]
    r0 = p0.add_run()
    r0.text = f"4A Step 0{i+1}"
    r0.font.name = "Pretendard"
    r0.font.size = Pt(10)
    r0.font.bold = True
    r0.font.color.rgb = color
    
    p1 = tf.add_paragraph()
    r1 = p1.add_run()
    r1.text = f"{tag}\n({title})"
    r1.font.name = "Pretendard"
    r1.font.size = Pt(14)
    r1.font.bold = True
    r1.font.color.rgb = C_DARK
    
    p2 = tf.add_paragraph()
    p2.space_before = Pt(8)
    r2 = p2.add_run()
    r2.text = bullets
    r2.font.name = "Pretendard"
    r2.font.size = Pt(10.5)
    r2.font.color.rgb = C_DARK


# ==============================================================================
# SLIDE 16: THANK YOU / Q&A
# ==============================================================================
s16 = prs.slides.add_slide(blank_layout)
set_slide_background(s16, RGBColor(250, 248, 252))

tb16 = s16.shapes.add_textbox(Inches(1.0), Inches(1.5), Inches(11.3), Inches(2.0))
tf16 = tb16.text_frame
tf16.word_wrap = True

p16_tag = tf16.paragraphs[0]
r16_tag = p16_tag.add_run()
r16_tag.text = "SMART BEAUTY CONSUMPTION PLATFORM"
r16_tag.font.name = "Pretendard"
r16_tag.font.size = Pt(12)
r16_tag.font.bold = True
r16_tag.font.color.rgb = C_PURPLE

p16_b = tf16.add_paragraph()
p16_b.space_before = Pt(8)
r16_b = p16_b.add_run()
r16_b.text = "Beauty Archive"
r16_b.font.name = "Pretendard"
r16_b.font.size = Pt(36)
r16_b.font.bold = True
r16_b.font.color.rgb = C_NAVY

p16_s = tf16.add_paragraph()
p16_s.space_before = Pt(8)
r16_s = p16_s.add_run()
r16_s.text = "\"이미 가진 것에서 시작하는 더 나은 뷰티 선택.\""
r16_s.font.name = "Pretendard"
r16_s.font.size = Pt(20)
r16_s.font.bold = True
r16_s.font.color.rgb = C_DARK

# 3 Pre-emptive Q&A Defense Cards
qa_cards = [
    ("Q. EVE 챗봇 실제 연동 상태?", "A. 3종 핵심 질문 칩 기반 템플릿 모드", "발표 안정성을 위해 검증된 응답 구조로 동작하며, 실시간 Gemini API RAG는 4A Assist 로드맵으로 배정되어 있습니다."),
    ("Q. LLM 환각으로 인한 오안내?", "A. 100% Python 집합 룰 엔진", "성분 교집합 연산은 생성형 AI를 배제하고 표준 코드로 정규화된 룰 엔진으로만 산출하여 환각을 원천 차단했습니다."),
    ("Q. 1,600개 외 제품 등록은?", "A. OCR 단상자 촬영 확장 계획", "미등록 제품 요청 UI를 구현하였으며, 4A 로드맵 1단계로 단상자 전성분 OCR 인식 파이프라인을 도입할 예정입니다.")
]

for i, (q, a, desc) in enumerate(qa_cards):
    left = Inches(1.0 + i * 3.85)
    c = add_card(s16, left, Inches(3.8), Inches(3.6), Inches(2.8), bg_color=C_WHITE)
    
    tb = s16.shapes.add_textbox(left + Inches(0.2), Inches(4.0), Inches(3.2), Inches(2.4))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p_q = tf.paragraphs[0]
    r_q = p_q.add_run()
    r_q.text = q
    r_q.font.name = "Pretendard"
    r_q.font.size = Pt(12)
    r_q.font.bold = True
    r_q.font.color.rgb = C_PRIMARY
    
    p_a = tf.add_paragraph()
    p_a.space_before = Pt(4)
    r_a = p_a.add_run()
    r_a.text = a
    r_a.font.name = "Pretendard"
    r_a.font.size = Pt(13)
    r_a.font.bold = True
    r_a.font.color.rgb = C_PINK
    
    p_d = tf.add_paragraph()
    p_d.space_before = Pt(8)
    r_d = p_d.add_run()
    r_d.text = desc
    r_d.font.name = "Pretendard"
    r_d.font.size = Pt(10.5)
    r_d.font.color.rgb = C_DARK

# Save presentation
output_pptx = os.path.join(os.getcwd(), "Beauty_Archive_Final_Presentation.pptx")
prs.save(output_pptx)
print(f"Successfully generated {output_pptx} with 16 slides!")
