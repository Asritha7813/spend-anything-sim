
import streamlit as st
import openai
import requests
import pandas as pd

# Set your OpenAI API key here or use Streamlit secrets
openai.api_key = st.secrets.get("OPENAI_API_KEY", "")

# Exchange rates (mocked, can be replaced with real API later)
currency_rates = {
    "USD ($)": 1,
    "INR (₹)": 83.0,
    "EUR (€)": 0.92,
    "GBP (£)": 0.79,
    "JPY (¥)": 142.0
}

currency_symbols = {
    "USD ($)": "$",
    "INR (₹)": "₹",
    "EUR (€)": "€",
    "GBP (£)": "£",
    "JPY (¥)": "¥"
}

# Fetch image using DuckDuckGo Instant Answer API (simple version)
def fetch_image_url(query):
    try:
        res = requests.get(f"https://api.duckduckgo.com/?q={query}&format=json&no_html=1&skip_disambig=1")
        data = res.json()
        if data.get("Image"):
            return data["Image"]
        else:
            return None
    except Exception as e:
        return None

# Get estimated price from OpenAI
def get_estimated_price(query):
    prompt = f"What is the average market price of {query} in US dollars? Just give me the number, no currency symbol or explanation."
    try:
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}]
        )
        price = float(response['choices'][0]['message']['content'].strip().split()[0].replace(',', ''))
        return price
    except Exception as e:
        return None

# Title and setup
st.set_page_config(page_title="Spend Anything Simulator", layout="wide")
st.title("🛍️ Spend Anything Simulator")
st.caption("Search anything you want, see its real-world price, and pretend you're a billionaire.")

# Currency selection
currency = st.selectbox("Choose your currency:", list(currency_rates.keys()))
rate = currency_rates[currency]
symbol = currency_symbols[currency]

# Session state for cart
if "cart" not in st.session_state:
    st.session_state.cart = []

# Search box
query = st.text_input("Search for any item you want to buy:")
if st.button("Add to Cart") and query:
    with st.spinner("Fetching price and image..."):
        price_usd = get_estimated_price(query)
        img_url = fetch_image_url(query)
        if price_usd is not None:
            price_local = price_usd * rate
            st.session_state.cart.append({
                "item": query,
                "price": price_local,
                "image": img_url
            })
        else:
            st.warning("Couldn't fetch the price. Try another item.")

# Display cart
if st.session_state.cart:
    st.subheader("🧾 Your Cart")
    total = 0
    for item in st.session_state.cart:
        cols = st.columns([1, 3])
        if item["image"]:
            cols[0].image(item["image"], width=100)
        cols[1].markdown(f"**{item['item']}** — {symbol}{item['price']:.2f}")
        total += item["price"]
    st.markdown("---")
    st.markdown(f"### 💰 Total Spent: {symbol}{total:,.2f}")

    if st.button("🗑️ Clear Cart"):
        st.session_state.cart = []
