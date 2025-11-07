import streamlit as st
import math

st.set_page_config(page_title="แอพแชร์ค่ากิน", page_icon="🍽️", layout="wide")

# Initialize session state
if 'people' not in st.session_state:
    st.session_state.people = []
if 'dishes' not in st.session_state:
    st.session_state.dishes = []
if 'consumption' not in st.session_state:
    st.session_state.consumption = {}

st.title("🍽️ หารกับข้าววว")
st.markdown("---")

# Section 1: Add People
st.header("👥 เพิ่มคนในกลุ่ม")
col1, col2 = st.columns([3, 1])
with col1:
    person_name = st.text_input("ชื่อคน", key="person_input")
with col2:
    st.write("")
    st.write("")
    if st.button("เพิ่มคน", type="primary"):
        if person_name and person_name not in st.session_state.people:
            st.session_state.people.append(person_name)
            st.rerun()
        elif person_name in st.session_state.people:
            st.error("ชื่อนี้มีอยู่แล้ว!")

if st.session_state.people:
    st.write("**คนในกลุ่ม:**", ", ".join(st.session_state.people))
    if st.button("ลบคนทั้งหมด"):
        st.session_state.people = []
        st.session_state.consumption = {}
        st.rerun()

st.markdown("---")

# Section 2: Add Dishes
st.header("🍲 เพิ่มเมนูอาหาร")
col1, col2, col3 = st.columns([2, 1, 1])
with col1:
    dish_name = st.text_input("ชื่อเมนู", key="dish_input")
with col2:
    dish_price = st.number_input("ราคา (บาท)", min_value=0.0, step=1.0, key="price_input")
with col3:
    st.write("")
    st.write("")
    if st.button("เพิ่มเมนู", type="primary"):
        if dish_name and dish_price > 0:
            dish_id = len(st.session_state.dishes)
            st.session_state.dishes.append({"id": dish_id, "name": dish_name, "price": dish_price})
            # Initialize consumption for this dish
            for person in st.session_state.people:
                if person not in st.session_state.consumption:
                    st.session_state.consumption[person] = []
            st.rerun()

if st.session_state.dishes:
    st.write("**เมนูอาหาร:**")
    for dish in st.session_state.dishes:
        col1, col2, col3 = st.columns([2, 1, 1])
        with col1:
            st.write(f"**{dish['name']}**")
        with col2:
            st.write(f"{dish['price']:.0f} บาท")
        with col3:
            if st.button("ลบ", key=f"del_dish_{dish['id']}"):
                st.session_state.dishes = [d for d in st.session_state.dishes if d['id'] != dish['id']]
                # Remove from consumption
                for person in st.session_state.consumption:
                    st.session_state.consumption[person] = [d for d in st.session_state.consumption[person] if d != dish['id']]
                st.rerun()

st.markdown("---")

# Section 3: Mark who ate what
if st.session_state.people and st.session_state.dishes:
    st.header("✅ เลือกว่าแต่ละคนกินเมนูไหนบ้าง")
    
    for person in st.session_state.people:
        st.subheader(f"👤 {person}")
        cols = st.columns(min(len(st.session_state.dishes), 4))
        
        if person not in st.session_state.consumption:
            st.session_state.consumption[person] = []
        
        for idx, dish in enumerate(st.session_state.dishes):
            with cols[idx % len(cols)]:
                is_checked = dish['id'] in st.session_state.consumption[person]
                checked = st.checkbox(
                    f"{dish['name']} ({dish['price']:.0f}฿)",
                    value=is_checked,
                    key=f"{person}_{dish['id']}"
                )
                
                if checked and dish['id'] not in st.session_state.consumption[person]:
                    st.session_state.consumption[person].append(dish['id'])
                elif not checked and dish['id'] in st.session_state.consumption[person]:
                    st.session_state.consumption[person].remove(dish['id'])
    
    st.markdown("---")
    
    # Section 4: Calculate and Display Results
    st.header("💰 สรุปค่าใช้จ่าย")
    
    # Calculate each person's share
    results = {}
    total_collected = 0
    
    for person in st.session_state.people:
        person_total = 0
        person_dishes = []
        
        for dish in st.session_state.dishes:
            if dish['id'] in st.session_state.consumption[person]:
                # Count how many people ate this dish
                eaters = sum(1 for p in st.session_state.people if dish['id'] in st.session_state.consumption[p])
                if eaters > 0:
                    share = math.ceil(dish['price'] / eaters)
                    person_total += share
                    person_dishes.append({
                        "name": dish['name'],
                        "price": dish['price'],
                        "eaters": eaters,
                        "share": share
                    })
        
        results[person] = {
            "total": person_total,
            "dishes": person_dishes
        }
        total_collected += person_total
    
    # Display results
    for person, data in results.items():
        with st.expander(f"👤 {person} - ต้องจ่าย **{data['total']:.0f} บาท**", expanded=True):
            if data['dishes']:
                st.write("**รายการที่กิน:**")
                for dish in data['dishes']:
                    st.write(f"- {dish['name']}: {dish['price']:.0f}฿ ÷ {dish['eaters']} คน = **{dish['share']:.0f} บาท**")
            else:
                st.write("_ไม่ได้กินอะไร_")
    
    # Show total
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    with col1:
        actual_total = sum(dish['price'] for dish in st.session_state.dishes)
        st.metric("ราคารวมจริง", f"{actual_total:.0f} บาท")
    with col2:
        st.metric("ยอดรวมที่เก็บได้", f"{total_collected:.0f} บาท")
    with col3:
        difference = total_collected - actual_total
        st.metric("ส่วนต่าง", f"{difference:.0f} บาท", 
                 delta=f"{difference:.0f}" if difference != 0 else "0",
                 delta_color="off" if difference >= 0 else "inverse")
    
    if difference > 0:
        st.info(f"ℹ️ เก็บเงินเกินมา {difference:.0f} บาท เนื่องจากการปัดเศษขึ้น")
    elif difference < 0:
        st.warning(f"⚠️ เก็บเงินขาด {abs(difference):.0f} บาท (ไม่น่าจะเกิดขึ้น กรุณาตรวจสอบ)")

else:
    st.info("👆 เริ่มต้นด้วยการเพิ่มคนในกลุ่มและเมนูอาหารด้านบน")

# Footer
st.markdown("---")
st.caption("💡 เคล็ดลับ: ปัดเศษขึ้นทุกครั้งเพื่อให้แน่ใจว่าเก็บเงินครบ")