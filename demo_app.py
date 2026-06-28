import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import time

st.set_page_config(page_title="DIT AI Builder Demo", page_icon="🟢", layout="wide", initial_sidebar_state="expanded")

# --- RTL and Custom CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=Heebo:wght@400;600;800&display=swap');
    
    html, body, [class*="css"]  {
        font-family: 'Heebo', 'Inter', sans-serif;
        direction: rtl;
        text-align: right;
    }
    
    .dit-header { 
        background: linear-gradient(90deg, #1a1a1a 0%, #2c2c2c 100%);
        padding: 20px 30px; 
        border-radius: 12px; 
        margin-bottom: 30px; 
        color: white; 
        display: flex; 
        justify-content: space-between; 
        align-items: center; 
        border-bottom: 4px solid #3d7a4a;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    .dit-logo { font-size: 32px; font-weight: 900; letter-spacing: 1px; margin-bottom: -5px; }
    .dit-sub { font-size: 11px; letter-spacing: 4px; color: #6ab87a; font-weight: 600; font-family: 'Inter', sans-serif;}
    .app-title { font-size: 22px; font-weight: 600; margin: 0; }
    
    /* Buttons */
    .stButton>button { background-color: #3d7a4a; color: white; border: none; font-weight: 600; border-radius: 6px; }
    .stButton>button:hover { background-color: #4e9960; color: white; }
    
    /* Cards */
    .metric-card {
        background: white; border: 1px solid #e8e8e8; border-radius: 10px; padding: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04); text-align: center;
    }
    .metric-title { font-size: 14px; color: #666; margin-bottom: 10px; font-weight: 600;}
    .metric-val { font-size: 32px; font-weight: 800; color: #3d7a4a; }
    
    /* Inbox Item */
    .inbox-card {
        background: white; border: 1px solid #e1e4e8; border-radius: 10px; padding: 20px;
        margin-bottom: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.05);
        border-right: 5px solid #e67e22;
    }
    .inbox-card.approved { border-right-color: #3d7a4a; opacity: 0.7; }
    .inbox-card.rejected { border-right-color: #c62828; opacity: 0.7; }
    
    /* Status Badges */
    .badge { padding: 4px 10px; border-radius: 20px; font-size: 12px; font-weight: bold; }
    .badge-auto { background-color: #e8f5e9; color: #2e7d32; }
    .badge-warn { background-color: #fff8f0; color: #e67e22; }
    .badge-err { background-color: #fdecea; color: #c62828; }
    .badge-info { background-color: #e3f2fd; color: #1565c0; }
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("""
<div class="dit-header">
    <div>
        <div class="dit-logo">DIT</div>
        <div class="dit-sub">DESIGN IT RIGHT</div>
    </div>
    <div class="app-title">AI Bid Comparison Platform</div>
</div>
""", unsafe_allow_html=True)


# --- Data & State Initialization ---
if 'data' not in st.session_state:
    st.session_state.data = [
        {
            "id": 1,
            "category": "תשתיות",
            "item_desc": "מאריך HDMI למרחק 70 מטר",
            "c1_model": "Msolutions MS-070", "c1_price": 1500,
            "c2_model": "Msolutions MS-070", "c2_price": 1500,
            "ai_logic": "Layer 1 (Exact Match)", "ai_status": "Auto-Approved",
            "pm_decision": "Approved" # Auto approved
        },
        {
            "id": 2,
            "category": "שילוט דיגיטלי",
            "item_desc": "מסך 65 אינץ' לחדר ישיבות",
            "c1_model": "SAMSUNG QB65C-N", "c1_price": 2900,
            "c2_model": "LG 65UM5N-H", "c2_price": 2800,
            "ai_logic": "Layer 2 (Brand Mismatch: SAMSUNG ≠ LG)", "ai_status": "Flagged",
            "pm_decision": "Pending"
        },
        {
            "id": 3,
            "category": "רישוי ותוכנה",
            "item_desc": "רישיון תוכנת שילוט",
            "c1_model": "MAGIC INFO LITE", "c1_price": 800,
            "c2_model": "MI LITE", "c2_price": 750,
            "ai_logic": "Layer 3 (Fuzzy Match: 88%)", "ai_status": "Flagged",
            "pm_decision": "Pending"
        },
        {
            "id": 4,
            "category": "תשתיות",
            "item_desc": "קופסת חיבורים לשולחן",
            "c1_model": "FT2-700-Elec", "c1_price": 4500,
            "c2_model": "RTBUS Kremer", "c2_price": 2250,
            "ai_logic": "Price Spread Alert (100% diff)", "ai_status": "Alert",
            "pm_decision": "Approved" # Just an alert, models are different but accepted
        },
        {
            "id": 5,
            "category": "מולטימדיה",
            "item_desc": "מערכת VC משולבת",
            "c1_model": "POLY X52 + TC10", "c1_price": 22700,
            "c2_model": "POLY X32 + TC10", "c2_price": 15000,
            "ai_logic": "Layer 2 (Model Series Mismatch: X52 ≠ X32)", "ai_status": "Flagged",
            "pm_decision": "Pending"
        },
        {
            "id": 6,
            "category": "תצוגה",
            "item_desc": "קיר LED (אופציה לשנה הבאה)",
            "c1_model": "SAMSUNG IEA 1.5", "c1_price": 120000,
            "c2_model": "SAMSUNG IEA 1.5", "c2_price": 115000,
            "ai_logic": "Tag: Option (Not in total)", "ai_status": "Auto-Approved",
            "pm_decision": "Approved"
        }
    ]

def update_decision(item_id, decision):
    for idx, item in enumerate(st.session_state.data):
        if item['id'] == item_id:
            st.session_state.data[idx]['pm_decision'] = decision
    st.rerun()

# --- Navigation ---
menu = ["📁 העלאה אוטומטית (Trigger)", "📥 תיבת אישורים (PM Inbox)", "📊 טבלת השוואה וחישוב", "📈 דשבורד מנהלים"]
choice = st.sidebar.radio("ניווט", menu)

pending_items = [item for item in st.session_state.data if item['pm_decision'] == 'Pending']

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="font-size: 13px; color: #666; text-align: center; direction: ltr;">
<b>DIT AI Builder</b><br>
Streamlit Demo App<br>
Phase 1
</div>
""", unsafe_allow_html=True)


# --- Page 1: Upload ---
if choice == menu[0]:
    st.subheader("1. קליטה ועיבוד אוטומטי (Trigger -> Extraction -> Validation)")
    st.markdown("כאשר קבלן מעלה קובץ ל-SharePoint, המערכת מתעוררת, שואבת את הנתונים, ומריצה **3 שכבות של ולידציה** באופן אוטומטי לחלוטין. במציאות, מנהל הפרויקט לא רואה את המסך הזה – הכל קורה ברקע.")
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        <div style="border: 2px dashed #ccc; border-radius: 10px; padding: 40px; text-align: center; background: #fafafa;">
            <div style="font-size: 40px;">📄</div>
            <h4 style="margin: 10px 0;">הצעת מחיר - קבלן A.xlsx</h4>
            <p style="color: #2e7d32; font-weight: bold;">✓ Processed successfully</p>
        </div>
        """, unsafe_allow_html=True)
        
    with col2:
        st.markdown("""
        <div style="border: 2px dashed #ccc; border-radius: 10px; padding: 40px; text-align: center; background: #fafafa;">
            <div style="font-size: 40px;">📄</div>
            <h4 style="margin: 10px 0;">הצעת מחיר - קבלן B.xlsx</h4>
            <p style="color: #2e7d32; font-weight: bold;">✓ Processed successfully</p>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("▶ צפה בתהליך הוולידציה של ה-AI"):
        with st.status("מריץ שרשרת סוכנים...", expanded=True) as status:
            st.write("מפעיל את Extraction Agent... ממיר Excel ל-JSON...")
            time.sleep(1)
            st.write("מפעיל את Validation Agent...")
            time.sleep(0.5)
            st.write("בודק שכבה 1 (Exact Match) מול Azure AI Search...")
            time.sleep(1)
            st.write("בודק שכבה 2 (Structured Parse) לאיתור שינויי סדרות/יצרנים...")
            time.sleep(1)
            st.write("מפעיל שכבה 3 (Vector + Fuzzy) על פריטים שנכשלו...")
            time.sleep(1)
            status.update(label="עיבוד הושלם! נשלחו התראות ל-Teams על חריגים.", state="complete", expanded=False)
        st.success("התהליך הסתיים. עבור ל'תיבת אישורים'.")


# --- Page 2: Inbox ---
elif choice == menu[1]:
    st.subheader("2. Human-in-the-Loop: תיבת אישורים")
    st.markdown("המערכת הצליחה לאשר 3 פריטים באופן אוטומטי, אך **זיהתה 3 חריגים** שדורשים את התערבותך (כמנהל הפרויקט). ממשק זה מדמה את מה שתקבל ישירות כ-Adaptive Card ב-Teams.")
    
    if not pending_items:
        st.success("🎉 איזה כיף! אין חריגים שממתינים לאישור. הכל טופל.")
    
    for item in pending_items:
        st.markdown(f"""
        <div class="inbox-card">
            <h4 style="margin-top: 0; color: #333;">{item['category']} - {item['item_desc']}</h4>
            <div style="display: flex; gap: 20px; margin-top: 15px;">
                <div style="flex: 1; background: #f9f9f9; padding: 10px; border-radius: 6px; border: 1px solid #eee;">
                    <div style="font-size: 12px; color: #888;">קבלן 1</div>
                    <div style="font-weight: 600;">{item['c1_model']}</div>
                    <div style="color: #555; font-size: 14px;">₪{item['c1_price']:,}</div>
                </div>
                <div style="flex: 1; background: #f9f9f9; padding: 10px; border-radius: 6px; border: 1px solid #eee;">
                    <div style="font-size: 12px; color: #888;">קבלן 2</div>
                    <div style="font-weight: 600;">{item['c2_model']}</div>
                    <div style="color: #555; font-size: 14px;">₪{item['c2_price']:,}</div>
                </div>
            </div>
            <div style="margin-top: 15px;">
                <span class="badge badge-warn">🤖 AI Alert: {item['ai_logic']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col1, col2, col3, col4 = st.columns([1.5, 1.5, 2, 4])
        with col1:
            if st.button("✅ אשר (Equivalent)", key=f"app_{item['id']}"):
                update_decision(item['id'], "Approved")
        with col2:
            if st.button("❌ דחה (Mismatch)", key=f"rej_{item['id']}"):
                update_decision(item['id'], "Rejected")
        with col3:
            if st.button("🧠 אשר והוסף ל-DB", key=f"db_{item['id']}"):
                update_decision(item['id'], "Approved")
        st.markdown("<hr style='margin: 15px 0; border: none; border-bottom: 1px solid #eee;'>", unsafe_allow_html=True)

# --- Page 3: Comparison Table ---
elif choice == menu[2]:
    st.subheader("3. טבלת השוואה מסכמת (Merge & Calc Agent)")
    st.markdown("כאן ניתן לראות את התוצר הסופי שנבנה אוטומטית כקובץ Excel. שים לב שפריטים שנדחו בתיבת האישורים, יסומנו באדום, ופריטים שהוגדרו כאופציה לא נכנסים לסיכום הכולל.")
    
    table_data = []
    total_c1 = 0
    total_c2 = 0
    
    for item in st.session_state.data:
        # Determine styling based on decision
        c2_model_display = item['c2_model']
        c2_price_display = f"₪{item['c2_price']:,}"
        
        if item['pm_decision'] == 'Rejected':
            c2_model_display = f"❌ {item['c2_model']} (נדחה)"
            c2_price_display = "-"
        elif item['pm_decision'] == 'Pending':
            c2_model_display = f"⏳ ממתין לאישור"
            c2_price_display = "⏳"
        
        row = {
            "קטגוריה": item['category'],
            "תיאור פריט": item['item_desc'],
            "קבלן 1 (דגם)": item['c1_model'],
            "קבלן 1 (מחיר)": f"₪{item['c1_price']:,}",
            "קבלן 2 (דגם)": c2_model_display,
            "קבלן 2 (מחיר)": c2_price_display,
            "הערות AI": item['ai_logic']
        }
        table_data.append(row)
        
        # Calculations (excluding 'Option')
        if "Option" not in item['ai_logic'] and "אופציה" not in item['item_desc']:
            total_c1 += item['c1_price']
            if item['pm_decision'] == 'Approved':
                total_c2 += item['c2_price']

    df = pd.DataFrame(table_data)
    st.dataframe(df, use_container_width=True, hide_index=True)
    
    st.markdown("### סיכום כספי סופי (ללא אופציות)")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">סה"כ קבלן 1</div>
            <div class="metric-val">₪{total_c1:,}</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">סה"כ קבלן 2</div>
            <div class="metric-val">₪{total_c2:,}</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
        diff = total_c1 - total_c2
        color = "#2e7d32" if diff > 0 else "#c62828"
        winner = "קבלן 2 משתלם יותר" if diff > 0 else "קבלן 1 משתלם יותר"
        if pending_items:
            diff_text = "טרם הושלם (יש חריגים)"
            color = "#e67e22"
        else:
            diff_text = f"₪{abs(diff):,}"
            
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">הפרש במחיר ({winner if not pending_items else 'ממתין'})</div>
            <div class="metric-val" style="color: {color};">{diff_text}</div>
        </div>
        """, unsafe_allow_html=True)

# --- Page 4: Dashboard ---
elif choice == menu[3]:
    st.subheader("4. דשבורד מנהלים (Reporting Agent)")
    st.markdown("דשבורד בזמן אמת שמיועד להנהלה. מוצג ב-Power BI במציאות. מציג נתוני רווחיות, פערי מחירים, ומדדי יעילות של המערכת עצמה.")
    
    col1, col2, col3 = st.columns(3)
    
    auto_approved = len([x for x in st.session_state.data if x['pm_decision'] == 'Approved' and x['ai_status'] == 'Auto-Approved'])
    total_items = len(st.session_state.data)
    automation_rate = int((auto_approved / total_items) * 100)
    
    with col1:
         st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">אחוזי אוטומציה (Zero-Touch)</div>
            <div class="metric-val">{automation_rate}%</div>
        </div>
        """, unsafe_allow_html=True)
    with col2:
         st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">חיסכון זמן PM (פרויקט זה)</div>
            <div class="metric-val">3.5 שעות</div>
        </div>
        """, unsafe_allow_html=True)
    with col3:
         st.markdown(f"""
        <div class="metric-card">
            <div class="metric-title">הפרש מחירים מירבי למוצר</div>
            <div class="metric-val">100%</div>
        </div>
        """, unsafe_allow_html=True)
         
    st.markdown("<br>", unsafe_allow_html=True)
    
    # Chart 1: Price spread
    df_chart = pd.DataFrame(st.session_state.data)
    # filter out options and rejected
    df_chart = df_chart[(df_chart['pm_decision'] == 'Approved') & (~df_chart['item_desc'].str.contains('אופציה'))]
    
    if not df_chart.empty:
        fig1 = go.Figure()
        fig1.add_trace(go.Bar(x=df_chart['item_desc'], y=df_chart['c1_price'], name='קבלן 1', marker_color='#1f77b4'))
        fig1.add_trace(go.Bar(x=df_chart['item_desc'], y=df_chart['c2_price'], name='קבלן 2', marker_color='#ff7f0e'))
        
        fig1.update_layout(
            title='השוואת מחירים לפי פריט (מוצרים מאושרים בלבד)',
            barmode='group',
            template='plotly_white',
            font=dict(family="Heebo", size=14),
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        st.plotly_chart(fig1, use_container_width=True)
    else:
        st.info("אנא אשר את הפריטים בתיבת האישורים כדי לראות את הגרף.")
