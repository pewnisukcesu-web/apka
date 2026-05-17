import streamlit as st
import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

# CONFIGURATION & THEME
st.set_page_config(page_title="LOGISYNCH TMS v1.0", layout="wide", initial_sidebar_state="expanded")

# --- INITIALIZE DATABASE SIMULATION (SESSION STATE) ---
if 'initialized' not in st.state_session:
    st.state_session.initialized = True
    st.state_session.orders = [
        {
            "internal_id": "ZL/2026/05/001", "client_ref": "REF-ABC-99", "client_email": "biuro@klient.pl",
            "from_code": "60-100", "to_code": "DE-10115", "km": 280, "fracht": 450, "currency": "EUR",
            "status": "Przypisane", "cmr_load": None, "cmr_unload": None, "invoice_generated": False, "invoice_sent": False
        }
    ]
    st.state_session.drivers = [
        {"name": "Jan Kowalski", "truck": "WI 12345", "adr": "2027-12-31", "badania": "2026-09-15", "prawo_jazdy": "2030-01-01"},
        {"name": "Piotr Nowak", "truck": "WE 98765", "adr": "2026-06-20", "badania": "2026-05-30", "prawo_jazdy": "2028-11-12"}
    ]
    st.state_session.custom_tabs = ["Ogólne", "Ustawienia Floty"]

# --- POINT 11: ROLE-BASED ACCESS CONTROL (RBAC) ---
st.sidebar.title("🔐 LOGISYNCH TMS")
st.sidebar.subheader("System Zarządzania Uprawnieniami")
current_user_role = st.sidebar.selectbox("Zaloguj jako:", ["Spedytor / Admin", "Kierowca", "Księgowość"])

st.sidebar.markdown("---")

# --- SPEDYTOR & ADMIN PANEL ---
if current_user_role == "Spedytor / Admin":
    
    # --- POINTS 1, 2, 3: EXCHANGE TOGGLES ---
    st.sidebar.subheader("🌐 Integracja z Giełdami")
    trans_on = st.sidebar.checkbox("Połącz z Trans.eu", value=True)
    timo_on = st.sidebar.checkbox("Połącz z TimoCom", value=True)
    teleroute_on = st.sidebar.checkbox("Połącz z Teleroute", value=False)
    
    app_tabs = st.tabs([
        "📊 Giełda i Autowyszukiwanie", "📝 Kartoteka Zleceń (AI)", 
        "🚚 Widok Kierowców & Dokumenty", "🏢 Konfiguracja Firmy"
    ])
    
    # --- POINT 4 & 5: AUTO SEARCHING & FREIGHT PRICING ---
    with app_tabs[0]:
        st.header("🤖 Inteligentne Odpytywanie Giełd")
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            search_zip = st.text_input("Kod pocztowy aktualnej pozycji pojazdu:", "60-100")
        with col2:
            search_radius = st.slider("Zakres wyszukiwania w obrębie (km):", 10, 200, 50)
        with col3:
            execute_search = st.button("🔴 Odpytaj aktywne giełdy")
            
        if execute_search:
            active_exchanges = []
            if trans_on: active_exchanges.append("Trans.eu")
            if timo_on: active_exchanges.append("TimoCom")
            if teleroute_on: active_exchanges.append("Teleroute")
            
            if not active_exchanges:
                st.error("Brak aktywnych giełd! Włącz giełdy w panelu bocznym.")
            else:
                st.success(f"Pomyślnie przeszukano: {', '.join(active_exchanges)} w promieniu {search_radius} km od {search_zip}.")
                
                # Dynamic load generation
                mock_loads = [
                    {"Giełda": random.choice(active_exchanges), "Relacja": f"{search_zip} -> Berlin (DE)", "Dystans": "270 km", "Sugerowany Fracht": "420 EUR"},
                    {"Giełda": random.choice(active_exchanges), "Relacja": f"{search_zip} -> Warszawa (PL)", "Dystans": "310 km", "Sugerowany Fracht": "1900 PLN"},
                    {"Giełda": random.choice(active_exchanges), "Relacja": f"{search_zip} -> Praga (CZ)", "Dystans": "420 km", "Sugerowany Fracht": "650 EUR"}
                ]
                st.dataframe(pd.DataFrame(mock_loads), use_container_width=True)
                
                # Point 5: Pricing analytics tab
                st.subheader("📈 Analiza stawek rynkowych dla wybranej relacji")
                chart_data = pd.DataFrame(np.random.uniform(1.05, 1.35, size=(10, 1)), columns=['Średnia stawka za km (EUR)'])
                st.line_chart(chart_data)

    # --- POINT 6, 7 & 13: ORDER ISSUANCE & AI AUTO-PARSING & EMAIL INTEGRATION ---
    with app_tabs[1]:
        st.header("📝 Moduł Zleceń i Automatyzacji AI")
        
        st.subheader("📥 Automatyczny Parser Zleceń (E-mail / PDF / Scan)")
        uploaded_doc = st.file_uploader("Przeciągnij zlecenie otrzymane od klienta (PDF/JPG):", type=["pdf", "png", "jpg"])
        
        # Simulated AI engine filling fields automatically
        if uploaded_doc:
            st.info("🤖 AI analizuje dokument... Odczytywanie danych...")
            ai_data = {
                "ref": f"REF-AUT-{random.randint(10000,99999)}", "from": "50-100 Wrocław", 
                "to": "DE-80331 München", "km": 620, "fracht": 950, "email": "invoice-trigger@client-logistics.de"
            }
            st.success("✅ Dane wyodrębnione przez AI podstawione poniżej!")
        else:
            ai_data = {"ref": "", "from": "", "to": "", "km": 0, "fracht": 0, "email": ""}
            
        with st.form("order_form"):
            col_a, col_b = st.columns(2)
            with col_a:
                v_int_id = st.text_input("Wewnętrzny numer zlecenia (Generowany automatycznie):", f"ZL/2026/05/{len(st.state_session.orders)+1:03d}")
                v_client_ref = st.text_input("Numer zlecenia zleceniodawcy (Do fakturowania):", value=ai_data["ref"])
                v_from = st.text_input("Kod i miejsce załadunku:", value=ai_data["from"])
                v_to = st.text_input("Kod i miejsce rozładunku:", value=ai_data["to"])
            with col_b:
                v_km = st.number_input("Liczba kilometrów:", value=ai_data["km"])
                v_fracht = st.number_input("Wartość frachtu:", value=ai_data["fracht"])
                v_currency = st.selectbox("Waluta:", ["EUR", "PLN", "USD"])
                v_email = st.text_input("Adres e-mail kontrahenta do wysyłki faktury:", value=ai_data["email"])
                
            submit_order = st.form_submit_button("💾 Wystaw i zapisz zlecenie w systemie")
            if submit_order:
                st.state_session.orders.append({
                    "internal_id": v_int_id, "client_ref": v_client_ref, "client_email": v_email,
                    "from_code": v_from, "to_code": v_to, "km": v_km, "fracht": v_fracht, "currency": v_currency,
                    "status": "Przypisane", "cmr_load": None, "cmr_unload": None, "invoice_generated": False, "invoice_sent": False
                })
                st.success(f"Pomyślnie dodano zlecenie wewnętrzne {v_int_id}!")

        # --- POINT 10: DASHBOARD WITH ORDERS & 1-CLICK SENDING ---
        st.subheader("📋 Monitor i Zarządzanie Statusami Zleceń")
        for idx, o in enumerate(st.state_session.orders):
            with st.expander(f"🔹 {o['internal_id']} (Klient Ref: {o['client_ref']}) | Status: {o['status']}"):
                st.write(f"**Trasa:** {o['from_code']} ➔ {o['to_code']} ({o['km']} km) | **Fracht:** {o['fracht']} {o['currency']}")
                
                # Documents status indicators
                c1, c2, c3 = st.columns(3)
                c1.write(f"📄 Zlecenie Klienta: ✅ Załączone")
                c2.write(f"📸 CMR Załadunek: {'✅ Obecna' if o['cmr_load'] else '❌ Brak'}")
                c3.write(f"📸 CMR Rozładunek: {'✅ Obecna' if o['cmr_unload'] else '❌ Brak'}")
                
                if o['status'] == "Rozładowane" or (o['cmr_load'] and o['cmr_unload']):
                    st.success("🧾 Faktura gotowa do wysyłki! Wszystkie dokumenty zostały skompletowane.")
                    # Point 10: One click email dispatch
                    if st.button(f"📧 Wyślij komplet (Faktura + CMR + Zlecenie) do {o['client_email']}", key=f"send_mail_{idx}"):
                        o['invoice_sent'] = True
                        o['status'] = "Zakończone i Zafakturowane"
                        st.success("🚀 Mail wysłany automatycznie do księgowości kontrahenta!")
                        st.rerun()

    # --- POINT 14: DRIVERS DOCUMENT EXPIRATION TRACKING ---
    with app_tabs[2]:
        st.header("🪪 Ważność Dokumentów Kierowców")
        df_drivers = pd.DataFrame(st.state_session.drivers)
        st.dataframe(df_drivers, use_container_width=True)
        
        st.subheader("➕ Dodaj nowy dokument/kierowcę")
        with st.form("driver_form"):
            d_name = st.text_input("Imię i Nazwisko kierowcy:")
            d_truck = st.text_input("Numer rejestracyjny ciągnika:")
            d_adr = st.date_input("Ważność certyfikatu ADR:")
            d_bad = st.date_input("Ważność badań lekarskich:")
            submit_driver = st.form_submit_button("Zapisz kierowcę")
            if submit_driver:
                st.state_session.drivers.append({
                    "name": d_name, "truck": d_truck, "adr": str(d_adr), "badania": str(d_bad), "prawo_jazdy": "2030-01-01"
                })
                st.success("Kierowca dodany do bazy.")
                st.rerun()

    # --- POINT 15: CUSTOM MANAGEMENT TABS ---
    with app_tabs[3]:
        st.header("🏢 Zarządzanie Strukturą Firmy")
        st.write("Aktualne dynamiczne zakładki systemu:")
        for ct in st.state_session.custom_tabs:
            st.info(f"📁 Zakładka: {ct}")
            
        new_tab_name = st.text_input("Wpisz nazwę nowej zakładki, którą chcesz utworzyć w systemie:")
        if st.button("➕ Dodaj zakładkę") and new_tab_name:
            st.state_session.custom_tabs.append(new_tab_name)
            st.success(f"Utworzono nową dedykowaną przestrzeń: {new_tab_name}")
            st.rerun()

# --- POINT 12: DRIVER MOBILE APP VERSION ---
elif current_user_role == "Kierowca":
    st.title("📱 LOGISYNCH Driver App")
    st.info("Widok smartfona kierowcy. Dostęp zoptymalizowany pod ekrany urządzeń mobilnych.")
    
    # Take the latest uncompleted order for simulation
    active_order = None
    for o in st.state_session.orders:
        if o['status'] != "Zakończone i Zafakturowane":
            active_order = o
            break
            
    if not active_order:
        st.success("🎉 Brak aktywnych zadań. Masz wolne!")
    else:
        st.warning(f"🚀 Aktywne zlecenie: {active_order['internal_id']}")
        
        # Step 1: Loading phase
        if not active_order['cmr_load']:
            st.subheader("ETAP 1: Załadunek")
            st.write(f"📍 **Miejsce załadunku:** {active_order['from_code']}")
            st.info("ℹ️ Dokładne dane rozładunku zostaną odblokowane automatycznie po wgraniu CMR z załadunku.")
            
            # Simulated GPS Route Parameters
            st.caption("🚛 Trasa dopasowana do parametrów pojazdu: Wysokość: 4.0m, DMC: 40t, Osie: 5")
            
            # Point 9: Upload photo simulation
            uploaded_cmr_l = st.file_uploader("📷 Zrób zdjęcie / Wgraj CMR z załadunku:", type=["jpg", "png"], key="driver_load_upload")
            if uploaded_cmr_l:
                # Point 9: OCR Analysis simulation based on stamps/dates
                st.success("🤖 AI-OCR przeanalizowało zdjęcie: Pieczątka załadunku wykryta, data prawidłowa!")
                if st.button("Zatwierdź załadunek i pobierz trasę rozładunkową"):
                    active_order['cmr_load'] = "Obecna_Foto_Zaladunek.jpg"
                    active_order['status'] = "W trasie"
                    st.rerun()
                    
        # Step 2: Unloading phase (unlocked after loading step completed)
        elif active_order['cmr_load'] and not active_order['cmr_unload']:
            st.subheader("ETAP 2: Rozładunek (Odblokowany 🔓)")
            st.write(f"🏁 **Miejsce docelowe rozładunku:** {active_order['to_code']}")
            
            # Map parameters
            st.info("🗺️ Nawigacja Ciężarowa aktywna. Omijanie wiaduktów poniżej 4m.")
            
            uploaded_cmr_u = st.file_uploader("📷 Zrób zdjęcie / Wgraj CMR końcową (Rozładunek):", type=["jpg", "png"], key="driver_unload_upload")
            if uploaded_cmr_u:
                st.success("🤖 AI-OCR przeanalizowało zdjęcie rozładunku: Dokument zgodny ze zleceniem!")
                # Point 8 & 9: Auto invoicing on status change
                if st.button("🏁 Kliknij 'Rozładowane' i wyślij"):
                    active_order['cmr_unload'] = "Obecna_Foto_Rozladunek.jpg"
                    active_order['status'] = "Rozładowane"
                    active_order['invoice_generated'] = True
                    st.balloons()
                    st.success("Zlecenie rozładowane. Faktura została automatycznie wystawiona przez system backendowy!")

# --- POINT 8 & 11: ACCOUNTING ONLY VIEW ---
elif current_user_role == "Księgowość":
    st.header("🗄️ Panel Księgowy i Faktury")
    st.write("Lista zleceń zamkniętych, oczekujących na rozliczenie finansowe:")
    
    billing_data = []
    for o in st.state_session.orders:
        billing_data.append({
            "Zlecenie": o["internal_id"], "Ref Klienta": o["client_ref"],
            "Kwota": f"{o['fracht']} {o['currency']}", "Status Dokumentów": "Komplet (CMR + Zlecenie)",
            "Faktura Wygenerowana": "✅ TAK" if o["invoice_generated"] or o["status"]=="Rozładowane" else "❌ Oczekiwanie na rozładunek"
        })
    st.table(pd.DataFrame(billing_data))
