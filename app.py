import streamlit as st
import numpy as np
import matplotlib.pyplot as plt

st.title("我的財富分配 App")
num = st.slider("人數", 10, 500, 100)
wealth = np.random.normal(100, 20, num)

fig, ax = plt.subplots()
ax.hist(wealth, bins=20)
st.pyplot(fig)
