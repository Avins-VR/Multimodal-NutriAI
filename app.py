import time
import streamlit as st
import torch
import os
import gdown
import torch.nn as nn
import torchvision.transforms as transforms
from torchvision import models
from PIL import Image
import numpy as np
import cv2
import pandas as pd
import joblib
import requests
import markdown
import bleach
import html
import base64
from pathlib import Path

from dotenv import load_dotenv
load_dotenv()

# ================================
# PAGE SETTINGS
# ================================
# st.set_page_config(
#     page_title="Multimodal NutriAI",
#     page_icon="🌿",
#     layout="wide",
#     initial_sidebar_state="expanded"
# )

BASE_DIR = Path(__file__).resolve().parent
LOGO_PATH = BASE_DIR / "assets" / "logo.png"
def get_logo_base64(path):
    try:
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    except Exception:
        return ""

LOGO_B64 = get_logo_base64(LOGO_PATH)
st.set_page_config(
    page_title="Multimodal NutriAI",
    page_icon=f"data:image/png;base64,{LOGO_B64}",
    layout="wide",
    initial_sidebar_state="expanded",
)

MODEL_PATH = "image_model.pth"

def download_model():
    if not os.path.exists(MODEL_PATH):
        file_id = "1QQuBf5gwGVR36Bn3HanBU5H5gGbaYznA"
        url = f"https://drive.google.com/uc?id={file_id}"

        gdown.download(
            url,
            MODEL_PATH,
            quiet=False
        )
# ================================
# CUSTOM CSS — REDESIGNED UI
# ================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&family=JetBrains+Mono:wght@400;500&display=swap');

    /* ── Reset & Base ── */
    /* Remove Streamlit header completely */
    header[data-testid="stHeader"] {
        background: transparent !important;
        height: 0 !important;
        min-height: 0 !important;
    }

    /* Keep the sidebar expand (>>) button always reachable */
    [data-testid="stExpandSidebarButton"],
    [data-testid="stSidebarCollapsedControl"],
    [data-testid="collapsedControl"] {
        display: flex !important;
        visibility: visible !important;
        position: fixed !important;
        top: 14px !important;
        left: 14px !important;
        z-index: 999999 !important;
    }

    #MainMenu {
        display: none !important;
    }

    footer {
        display: none !important;
    }

    /* Remove the top gap */
    .block-container {
        padding-top: 2rem !important;
        padding-right: 1.5rem !important;
        max-width: 100% !important;
    }

    .stAppViewContainer {
        padding-top: 0 !important;
    }

    [data-testid="stAppViewContainer"] {
        padding-top: 0 !important;
    }

    /* Sidebar collapse/expand arrow button is hidden ONLY on large screens
       (Large Desktop / Desktop / Laptop / Small Laptop), where the sidebar
       stays permanently pinned and visible. On Tablet/iPad/Mobile it is
       restored further down so users can toggle the sidebar. */


    * { box-sizing: border-box; }

    html, body { overflow-x: hidden; }


    .stApp {
        background-color: #080c0a;
        background-image:
            radial-gradient(ellipse 80% 50% at 20% 0%, rgba(34, 90, 50, 0.18) 0%, transparent 60%),
            radial-gradient(ellipse 60% 40% at 80% 100%, rgba(16, 60, 35, 0.12) 0%, transparent 55%);
        font-family: 'DM Sans', sans-serif;
        overflow-x: hidden;
    }

    /* ── Sidebar ── */
    [data-testid="stSidebar"] {
        background-color: #0b100d;
        border-right: 1px solid rgba(74, 150, 100, 0.15);
    }

    [data-testid="stSidebar"] .block-container {
        padding: 0 !important;
    }

    /* ── Sidebar brand strip ── */
    .sidebar-brand {
        padding: 1.4rem 1.5rem 1rem;
        border-bottom: 1px solid rgba(74, 150, 100, 0.15);
        background: linear-gradient(135deg, rgba(34,90,50,0.25) 0%, rgba(11,16,13,0) 60%);
        margin-bottom: 0;
    }

    .sidebar-brand-icon {
        font-size: 1.8rem;
        line-height: 1;
    }

    .sidebar-brand-logo {
        height: 2.2rem;
        width: auto;
        display: block;
        object-fit: contain;
    }
    
    .sidebar-brand-title {
        font-family: 'DM Serif Display', serif;
        color: #7dd9a8;
        font-size: clamp(1rem, 1.15rem, 1.15rem);
        letter-spacing: 0.01em;
        margin-top: 4px;
        line-height: 1.2;
    }

    .sidebar-brand-sub {
        color: rgba(180, 220, 195, 0.45);
        font-size: 0.7rem;
        font-weight: 300;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        margin-top: 2px;
    }

    /* ── Chat section label ── */
    .section-label {
        font-size: 0.65rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.14em;
        color: rgba(125, 217, 168, 0.55);
        padding: 1rem 1.5rem 0.5rem;
    }

    /* ── Chat panel header (was inline style) ── */
    .chat-panel-header {
        padding-top: 0.8rem;
        padding-left: 1.2rem;
    }

    .chat-panel-header .section-label {
        padding-left: 0;
    }

    /* ── Chat container ── */
    .chat-container {
        height: 60vh;
        min-height: 500px;
        width: 100%;
        overflow-y: auto;
        padding: 0.8rem 1rem;
        background: transparent;
        margin: 0 0.8rem;
        border: 1px solid rgba(74, 150, 100, 0.12);
        border-radius: 12px;
        background: rgba(255,255,255,0.015);
        scrollbar-width: thin;
        scrollbar-color: rgba(74,150,100,0.3) transparent;
        width: auto;
        max-width: 100%;
    }

    /* ── Chat box specific sizing (was inline style) ── */
    .chat-box-inline {
        height: clamp(280px, 45vh, 470px);
        margin: 0;
        margin-left: 1.2rem;
    }

    .chat-container::-webkit-scrollbar { width: 4px; }
    .chat-container::-webkit-scrollbar-track { background: transparent; }
    .chat-container::-webkit-scrollbar-thumb { background: rgba(74,150,100,0.3); border-radius: 2px; }

    .chat-empty {
        display: flex;
        align-items: center;
        justify-content: center;
        height: 100%;
        color: rgba(125, 217, 168, 0.3);
        font-size: 0.78rem;
        font-style: italic;
        text-align: center;
    }

    /* ── Chat bubbles ── */
    .bubble-row-user { display: flex; justify-content: flex-end; margin: 7px 0; }
    .bubble-row-bot  { display: flex; justify-content: flex-start; margin: 7px 0; align-items: flex-start; gap: 6px; }

    .bot-avatar {
        width: 22px; height: 22px;
        background: linear-gradient(135deg, #1e5c35, #2a8a52);
        border-radius: 50%;
        display: flex; align-items: center; justify-content: center;
        font-size: 0.65rem;
        flex-shrink: 0;
        margin-top: 2px;
    }

    .user-bubble {
        background: linear-gradient(135deg, #1a5c35 0%, #155229 100%);
        color: #c8f0da;
        padding: 7px 11px;
        border-radius: 14px 14px 3px 14px;
        font-size: 0.82rem;
        line-height: 1.45;
        max-width: 82%;
        border: 1px solid rgba(74,170,100,0.2);
        word-wrap: break-word;
        overflow-wrap: break-word;
    }

    .assistant-bubble {
        background: rgba(255,255,255,0.04);
        color: #b8d4c2;
        padding: 7px 11px;
        border-radius: 3px 14px 14px 14px;
        font-size: 0.82rem;
        border: 1px solid rgba(74,150,100,0.14);
        line-height: 1.5;
        max-width: 85%;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }

    /* ── Chat input row ── */
    .chat-input-wrap {
        padding: 0.6rem 0.8rem 0.3rem;
    }

    .stTextInput input {
        background: rgba(255,255,255,0.04) !important;
        border: 1px solid rgba(74,150,100,0.25) !important;
        color: #d4ead9 !important;
        border-radius: 8px !important;
        font-size: 0.83rem !important;
        font-family: 'DM Sans', sans-serif !important;
        padding: 8px 12px !important;
        transition: border-color 0.2s !important;
        width: 100% !important;
    }

    .stTextInput input:focus {
        border-color: rgba(125,217,168,0.55) !important;
        box-shadow: 0 0 0 3px rgba(74,150,100,0.1) !important;
        outline: none !important;
    }

    .stTextInput input::placeholder { color: rgba(125,180,148,0.35) !important; }

    /* ── Buttons ── */
    .stButton > button {
        background: linear-gradient(135deg, #1e6b3d 0%, #165c32 100%) !important;
        color: #a8f0c8 !important;
        border: 1px solid rgba(74,170,100,0.3) !important;
        border-radius: 8px !important;
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 500 !important;
        font-size: clamp(0.74rem, 0.82rem, 0.82rem) !important;
        letter-spacing: 0.02em !important;
        transition: all 0.2s ease !important;
        padding: 0.45rem 0.9rem !important;
        width: 100%;
        white-space: nowrap;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #247d47 0%, #1b6e3a 100%) !important;
        border-color: rgba(125,217,168,0.45) !important;
        box-shadow: 0 4px 16px rgba(34,130,70,0.25) !important;
        transform: translateY(-1px) !important;
    }

    /* ── Divider ── */
    .sidebar-divider {
        border: none;
        border-top: 1px solid rgba(74,150,100,0.12);
        margin: 0.8rem 0;
    }

    /* ── Soil data section ── */
    .soil-section {
        padding: 0 1rem 1rem;
    }

    /* Slider override — green accent */
    /* Slider Track */
    [data-baseweb="slider"] > div:first-child {
        background: rgba(74,150,100,0.18) !important;
    }

    /* Active Progress */
    [data-baseweb="slider"] > div:first-child > div {
        background: linear-gradient(90deg,#1e6b3d,#2a9455) !important;
    }

    /* Slider Thumb */
    [data-baseweb="slider"] [role="slider"] {
        background: #7dd9a8 !important;
        border: 2px solid #0b100d !important;
        box-shadow: 0 0 10px rgba(125,217,168,.45) !important;
    }

    /* Slider Value */
    [data-baseweb="slider"] span {
        color:#7dd9a8 !important;
    }

    [data-testid="stSlider"] {
        width: 100% !important;
    }

    [data-testid="stSlider"] p,
    [data-testid="stSlider"] label {
        color: rgba(180,220,195,0.7) !important;
        font-size: 0.76rem !important;
        font-family: 'DM Sans', sans-serif !important;
        font-weight: 400 !important;
    }

    /* Slider value pill */
    [data-testid="stSlider"] [data-baseweb="slider"] span {
        color: #7dd9a8 !important;
        font-family: 'JetBrains Mono', monospace !important;
        font-size: 0.7rem !important;
        background: rgba(34,100,60,0.25) !important;
        border: 1px solid rgba(74,150,100,0.2) !important;
        border-radius: 4px !important;
        padding: 1px 5px !important;
    }

    /* ── MAIN AREA ── */
    .main-hero {
        padding: 2.5rem 0 1.5rem;
        text-align: center;
        position: relative;
    }

    .hero-eyebrow {
        font-size: 0.68rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.18em;
        color: rgba(125,217,168,0.55);
        margin-bottom: 0.6rem;
        font-family: 'DM Sans', sans-serif;
    }

    .hero-title {
        font-family: 'DM Serif Display', serif;
        font-size: clamp(1.8rem, 5vw, 2.8rem);
        color: #e8f5ed;
        line-height: 1.1;
        margin-bottom: 0.5rem;
        letter-spacing: -0.02em;
        word-wrap: break-word;
    }

    .hero-title em {
        font-style: italic;
        color: #7dd9a8;
    }

    .hero-sub {
        color: rgba(180,220,195,0.45);
        font-size: clamp(0.78rem, 1.6vw, 0.88rem);
        font-weight: 300;
        letter-spacing: 0.02em;
        padding: 0 0.5rem;
    }

    /* ── Upload zone ── */
    [data-testid="stFileUploaderDropzone"] {
        background: rgba(255,255,255,0.02) !important;
        border: 1.5px dashed rgba(74,150,100,0.3) !important;
        border-radius: 14px !important;
        transition: border-color 0.2s, background 0.2s !important;
        flex-wrap: wrap !important;
    }

    [data-testid="stFileUploaderDropzone"]:hover {
        border-color: rgba(125,217,168,0.55) !important;
        background: rgba(34,100,60,0.06) !important;
    }

    [data-testid="stFileUploaderDropzone"] p,
    [data-testid="stFileUploaderDropzone"] span {
        color: rgba(125,180,148,0.55) !important;
        font-size: 0.82rem !important;
    }

    /* ── Predict button full-width ── */
    .predict-btn .stButton > button {
        background: linear-gradient(135deg, #1a6b3c 0%, #0f4d28 100%) !important;
        color: #9ef5c4 !important;
        font-size: clamp(0.8rem, 1.6vw, 0.9rem) !important;
        padding: 0.65rem 1.2rem !important;
        border-radius: 10px !important;
        letter-spacing: 0.04em !important;
        border: 1px solid rgba(100,200,130,0.3) !important;
        box-shadow: 0 2px 20px rgba(20,110,55,0.2) !important;
        white-space: normal !important;
    }

    .predict-btn .stButton > button:hover {
        box-shadow: 0 6px 28px rgba(20,110,55,0.4) !important;
    }

    /* ── Result cards ── */
    .result-grid {
        display: grid;
        gap: 10px;
        margin-top: 1rem;
    }

    .result-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(74,150,100,0.15);
        border-radius: 12px;
        padding: 14px 16px;
        position: relative;
        overflow: hidden;
        transition: border-color 0.2s;
        width: 100%;
    }

    .result-card::before {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(135deg, rgba(255,255,255,0.02) 0%, transparent 60%);
        pointer-events: none;
    }

    .result-label {
        font-size: 0.65rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.12em;
        color: rgba(125,180,148,0.5);
        margin-bottom: 6px;
        font-family: 'DM Sans', sans-serif;
    }

    .result-value {
        font-family: 'DM Serif Display', serif;
        color: #e8f5ed;
        font-size: clamp(1.05rem, 3vw, 1.25rem);
        line-height: 1.2;
        word-wrap: break-word;
    }

    .result-badge {
        display: inline-block;
        padding: 2px 10px;
        border-radius: 20px;
        font-size: 0.72rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        font-family: 'DM Sans', sans-serif;
        margin-top: 4px;
    }

    .confidence-bar {
        height: 4px;
        border-radius: 2px;
        background: rgba(74,150,100,0.15);
        margin-top: 8px;
        overflow: hidden;
        width: 100%;
    }

    .confidence-fill {
        height: 100%;
        border-radius: 2px;
        background: linear-gradient(90deg, #1e6b3d, #7dd9a8);
        transition: width 0.8s ease;
    }

    .rec-text {
        font-family: 'DM Sans', sans-serif;
        color: #a0c8b0;
        font-size: 0.85rem;
        line-height: 1.6;
        font-weight: 300;
        word-wrap: break-word;
        overflow-wrap: break-word;
    }

    /* ── Probability mini-bars ── */
    .prob-row {
        display: flex;
        align-items: center;
        gap: 8px;
        margin: 5px 0;
        flex-wrap: wrap;
    }

    .prob-name {
        font-size: 0.72rem;
        color: rgba(160,200,170,0.65);
        width: 130px;
        flex-shrink: 0;
        font-family: 'JetBrains Mono', monospace;
    }

    .prob-track {
        flex: 1;
        height: 5px;
        background: rgba(74,150,100,0.12);
        border-radius: 3px;
        overflow: hidden;
        min-width: 60px;
    }

    .prob-fill {
        height: 100%;
        border-radius: 3px;
    }

    .prob-pct {
        font-size: 0.68rem;
        font-family: 'JetBrains Mono', monospace;
        color: rgba(125,217,168,0.65);
        width: 38px;
        text-align: right;
        flex-shrink: 0;
    }
    .assistant-bubble p {
        margin: 0 0 0.6rem 0;
    }

    .assistant-bubble p:last-child {
        margin-bottom: 0;
    }

    .assistant-bubble ul,
    .assistant-bubble ol {
        margin: 0.4rem 0 0.7rem 0;
        padding-left: 1.4rem;
    }

    .assistant-bubble li {
        margin-bottom: 0.35rem;
        line-height: 1.5;
    }

    .assistant-bubble strong {
        color: #7dd9a8;
        font-weight: 600;
    }

    .assistant-bubble code {
        background: rgba(255,255,255,0.08);
        padding: 2px 5px;
        border-radius: 4px;
    }

    .assistant-bubble pre {
        white-space: pre-wrap;
        overflow-wrap: anywhere;
    }
    /* ── Image frame ── */
    .leaf-frame {
        border: 1px solid rgba(74,150,100,0.2);
        border-radius: 14px;
        overflow: hidden;
        background: rgba(255,255,255,0.02);
        padding: 6px;
        max-width: 400px;
        width: 100%;
        margin: 0 auto;
    }

    .leaf-frame [data-testid="stImage"],
    .leaf-frame [data-testid="stImage"] img {
        width: 100% !important;
        height: auto !important;
        object-fit: contain;
        border-radius: 10px;
    }

    /* ── Warning box ── */
    .stWarning {
        background: rgba(180,140,20,0.08) !important;
        border: 1px solid rgba(200,160,40,0.25) !important;
        border-radius: 10px !important;
        color: #d4b060 !important;
    }

    /* ── Scan line animation on load ── */
    @keyframes scanline {
        0%   { transform: translateY(-100%); opacity: 0.6; }
        100% { transform: translateY(100vh); opacity: 0; }
    }

    .scanline {
        position: fixed;
        top: 0; left: 0; right: 0;
        height: 2px;
        background: linear-gradient(90deg, transparent, rgba(125,217,168,0.4), transparent);
        animation: scanline 1.8s ease-out forwards;
        pointer-events: none;
        z-index: 9999;
    }

    /* ================================
       RESPONSIVE MEDIA QUERIES
       (added for full responsiveness — no design/logic changes)
    ================================ */

    /* ── Large Desktop / Desktop (>1400px) — base styles above already apply ── */

    /* ── Small desktop / large laptop ── */
    @media (max-width: 1400px) {
        .block-container {
            padding-right: 1.25rem !important;
        }
        [data-testid="stSidebar"] {
            width: 330px !important;
        }
    }

    /* ── Laptop ── */
    @media (max-width: 1200px) {
        [data-testid="stSidebar"] {
            width: 300px !important;
        }
        .hero-title {
            font-size: clamp(1.7rem, 4.5vw, 2.5rem);
        }
        .prob-name {
            width: 110px;
        }
    }

    /* ── Small laptop / large tablet ── */
    @media (max-width: 992px) {
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
        }

        [data-testid="stSidebar"] {
            width: 280px !important;
        }

        /* ── Sidebar becomes a hidden-by-default, slide-in/out overlay on
           Tablet/iPad/Mobile, using Streamlit's own native expand/collapse
           mechanism (aria-expanded + transform) rather than a custom
           implementation. Taking it out of normal flow here also means the
           main content automatically reclaims the full width — no manual
           margin math needed, and nothing shifts unexpectedly when toggled. ── */
        [data-testid="stSidebar"] {
            position: fixed !important;
            top: 0 !important;
            left: 0 !important;
            height: 100vh !important;
            z-index: 999998 !important;
            transition: transform 0.3s ease-in-out !important;
            box-shadow: 4px 0 28px rgba(0,0,0,0.5);
        }

        /* Native "open sidebar" arrow — always visible, styled to match theme */
        [data-testid="collapsedControl"] {
            display: flex !important;
            position: fixed !important;
            top: 14px !important;
            left: 14px !important;
            z-index: 999999 !important;
            background: linear-gradient(135deg, #1e6b3d 0%, #165c32 100%) !important;
            border: 1px solid rgba(74,170,100,0.35) !important;
            border-radius: 8px !important;
            box-shadow: 0 4px 14px rgba(0,0,0,0.35) !important;
        }

        [data-testid="collapsedControl"] svg {
            color: #a8f0c8 !important;
            fill: #a8f0c8 !important;
        }

        /* Native "close sidebar" button, shown inside the open sidebar */
        [data-testid="stSidebarCollapseButton"] {
            display: flex !important;
        }

        [data-testid="stSidebarCollapseButton"] button svg {
            color: #a8f0c8 !important;
            fill: #a8f0c8 !important;
        }

        /* Stack the two-column layout (main content + chat) vertically */
        [data-testid="stHorizontalBlock"] {
            flex-wrap: wrap !important;
        }

        [data-testid="stHorizontalBlock"] > div[data-testid="column"],
        [data-testid="stHorizontalBlock"] > div[data-testid="stColumn"] {
            width: 100% !important;
            min-width: 100% !important;
            flex: 1 1 100% !important;
        }

        .chat-box-inline {
            margin-left: 0.4rem;
            height: clamp(300px, 50vh, 420px);
        }

        .chat-panel-header {
            padding-left: 0.4rem;
        }

        .leaf-frame {
            max-width: 100%;
        }
    }

    /* ── Tablet / iPad portrait ── */
    @media (max-width: 768px) {
        .block-container {
            padding-top: 1.2rem !important;
            padding-left: 0.8rem !important;
            padding-right: 0.8rem !important;
        }

        [data-testid="stSidebar"] {
            width: 85vw !important;
            max-width: 320px !important;
        }

        .main-hero {
            padding: 1.6rem 0 1rem;
        }

        .hero-title {
            font-size: clamp(1.5rem, 7vw, 2.1rem);
        }

        .hero-sub {
            font-size: clamp(0.75rem, 3vw, 0.85rem);
        }

        .chat-box-inline {
            height: clamp(260px, 42vh, 380px);
            margin-left: 0;
        }

        .chat-panel-header {
            padding-left: 0;
            padding-top: 0.6rem;
        }

        .sidebar-brand {
            padding: 1.1rem 1rem 0.8rem;
        }

        .section-label {
            padding: 0.8rem 1rem 0.4rem;
        }

        .soil-section {
            padding: 0 0.7rem 0.8rem;
        }

        .prob-name {
            width: 90px;
            font-size: 0.66rem;
        }

        .result-card {
            padding: 12px 14px;
        }
    }

    /* ── Mobile landscape ── */
    @media (max-width: 576px) {
        .block-container {
            padding-left: 0.6rem !important;
            padding-right: 0.6rem !important;
        }

        [data-testid="stSidebar"] {
            width: 90vw !important;
            max-width: 300px !important;
        }

        .hero-title {
            font-size: clamp(1.35rem, 8vw, 1.9rem);
        }

        .user-bubble,
        .assistant-bubble {
            max-width: 92%;
            font-size: 0.78rem;
        }

        .chat-container {
            margin: 0 0.4rem;
        }

        .chat-box-inline {
            margin-left: 0;
            height: clamp(240px, 40vh, 340px);
        }

        .result-value {
            font-size: clamp(1rem, 4.5vw, 1.2rem);
        }

        .prob-row {
            gap: 6px;
        }

        .prob-name {
            width: 80px;
            font-size: 0.62rem;
        }

        .prob-pct {
            width: 32px;
        }
    }

    /* ── Mobile portrait ── */
    @media (max-width: 480px) {
        .block-container {
            padding-top: 0.9rem !important;
            padding-left: 0.5rem !important;
            padding-right: 0.5rem !important;
        }

        [data-testid="stSidebar"] {
            width: 92vw !important;
            max-width: 280px !important;
        }

        .sidebar-brand-icon {
            font-size: 1.5rem;
        }
        .sidebar-brand-logo {
            height: 1.8rem;
        }

        .sidebar-brand-title {
            font-size: 1rem;
        }

        .main-hero {
            padding: 1.2rem 0 0.8rem;
        }

        .hero-title {
            font-size: clamp(1.2rem, 8.5vw, 1.7rem);
        }

        .hero-eyebrow {
            font-size: 0.6rem;
        }

        .hero-sub {
            font-size: 0.72rem;
            padding: 0 0.2rem;
        }

        .chat-box-inline {
            height: clamp(220px, 38vh, 300px);
        }

        .user-bubble,
        .assistant-bubble {
            max-width: 95%;
            font-size: 0.75rem;
            padding: 6px 9px;
        }

        .stButton > button {
            font-size: 0.75rem !important;
            padding: 0.4rem 0.7rem !important;
        }

        .predict-btn .stButton > button {
            font-size: 0.82rem !important;
            padding: 0.6rem 1rem !important;
        }

        .result-card {
            padding: 10px 12px;
        }

        .result-label {
            font-size: 0.6rem;
        }

        .rec-text {
            font-size: 0.8rem;
        }

        .prob-name {
            width: 100%;
            flex-basis: 100%;
        }

        .prob-track {
            flex: 1 1 60%;
        }
    }
</style>

<div class="scanline"></div>
""", unsafe_allow_html=True)

# ================================
# CONFIG
# ================================
class_names = ["Healthy", "Early Deficiency", "Critical Deficiency"]

features = [
    "N", "P", "K",
    "ph",
    "soil_moisture",
    "temperature",
    "humidity",
    "rainfall",
    "sunlight_exposure"
]

device = torch.device("cpu")

# ================================
# LOAD MODELS (cached)
# ================================
@st.cache_resource
def load_models():
    class DSEE(nn.Module):
        def __init__(self, in_channels):
            super().__init__()

            self.h = nn.Conv2d(in_channels, in_channels, (1,3), padding=(0,1))
            self.v = nn.Conv2d(in_channels, in_channels, (3,1), padding=(1,0))
            self.d1 = nn.Conv2d(in_channels, in_channels, 3, padding=1)
            self.d2 = nn.Conv2d(in_channels, in_channels, 3, padding=1)
            self.r = nn.Conv2d(in_channels, in_channels, 3, padding=1)

            self.fusion = nn.Conv2d(in_channels*5, in_channels, 1)
            self.bn = nn.BatchNorm2d(in_channels)
            self.relu = nn.ReLU()

        def forward(self, x):
            h = self.h(x)
            v = self.v(x)
            d1 = self.d1(x)
            d2 = self.d2(x)
            r = self.r(x)

            out = torch.cat([h, v, d1, d2, r], dim=1)
            out = self.fusion(out)
            out = self.bn(out)
            out = self.relu(out)

            return out + x


    class ImageModel(nn.Module):
        def __init__(self):
            super().__init__()

            self.backbone = models.efficientnet_b3(weights=None)
            self.features = self.backbone.features

            self.dsee = DSEE(1536)
            self.pool = nn.AdaptiveAvgPool2d(1)

            self.classifier = nn.Sequential(
                nn.Linear(1536, 256),
                nn.ReLU(),
                nn.Dropout(0.5),
                nn.Linear(256, 128),
                nn.ReLU(),
                nn.Dropout(0.4),
                nn.Linear(128, 3)
            )

        def forward(self, x):
            f = self.features(x)
            e = self.dsee(f)

            fused = f + 0.5 * e

            pooled = self.pool(fused)
            pooled = pooled.view(pooled.size(0), -1)

            return self.classifier(pooled)

    download_model()

    img_model = ImageModel()
    img_model.load_state_dict(torch.load(MODEL_PATH, map_location=device))
    img_model.eval()

    rf = joblib.load("rf_metadata_model.pkl")
    sc = joblib.load("rf_scaler.pkl")
    df = pd.read_csv("train_data.csv")

    return img_model, rf, sc, df


image_model, rf_model, scaler, data_df = load_models()
rf_classes = rf_model.classes_

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = "openai/gpt-oss-20b"
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

if not GROQ_API_KEY:
    st.error("Groq API key not found. Check your .env file.")

# TRANSFORM
# ================================
transform = transforms.Compose([
    transforms.Resize((300, 300)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
])

# ================================
# PREDICTION FUNCTIONS
# ================================
def image_prediction(image):
    img_tensor = transform(image).unsqueeze(0)
    with torch.no_grad():
        outputs = image_model(img_tensor)
        probs = torch.softmax(outputs, dim=1).numpy()[0]
    return probs


def metadata_prediction(metadata_dict):
    df = pd.DataFrame([metadata_dict])
    scaled = scaler.transform(df[features])
    probs = rf_model.predict_proba(scaled)[0]
    ordered = np.zeros(len(class_names))
    for i, cls in enumerate(rf_classes):
        idx = class_names.index(cls)
        ordered[idx] = probs[i]
    return ordered


def fusion(img_prob, meta_prob):
    return 0.7 * img_prob + 0.3 * meta_prob


def get_recommendation(metadata_dict, predicted_class):
    class_data = data_df[data_df["Label"] == predicted_class]
    X = scaler.transform(class_data[features])
    y = class_data["Recommendation"].values
    input_scaled = scaler.transform(pd.DataFrame([metadata_dict])[features])
    dist = np.linalg.norm(X - input_scaled, axis=1)
    idx = np.random.choice(np.argsort(dist)[:5])
    return y[idx]


# ================================
# CHATBOT FUNCTIONS
# ================================
def check_agriculture(question: str) -> bool:
    try:
        time.sleep(0.5)

        classify_prompt = f"""You are a strict topic classifier. Reply with EXACTLY one word: YES or NO.

Is the following question related to agriculture, farming, crops, soil, fertilizers, irrigation, plant diseases, livestock, or pests?

Question: {question}

Reply only YES or NO."""

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": GROQ_MODEL,
            "messages": [
                {"role": "user", "content": classify_prompt}
            ]
        }

        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        result = response.json()["choices"][0]["message"]["content"].strip().upper()

        return result.startswith("YES")

    except Exception as e:
        st.error(f"Chatbot error: {e}")
        return False


def get_agriculture_response(chat_history: list) -> str:
    try:
        time.sleep(0.5)

        system_instruction = {
            "role": "user",
            "content": """
You are a strict agriculture assistant.

RULES:
- Answer ONLY agriculture-related questions.
- Agriculture includes: crops, soil, fertilizers, irrigation, pests, plant diseases, farming techniques.
- If the question is NOT related to agriculture, reply EXACTLY with:
"I'm scoped to agriculture topics only — try asking about crops, soil health, fertilizers, irrigation, or pests."

- Keep answers concise.
- Use bullet points or steps when needed.
"""
        }

        headers = {
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json"
        }

        payload = {
            "model": GROQ_MODEL,
            "messages": [system_instruction] + chat_history
        }

        response = requests.post(
            GROQ_URL,
            headers=headers,
            json=payload
        )

        response.raise_for_status()

        return response.json()["choices"][0]["message"]["content"]

    except Exception as e:
        return f"⚠️ Error: {e}"

# ================================
# SESSION STATE
# ================================
if "chat_messages" not in st.session_state:
    st.session_state.chat_messages = []

if "chat_input_key" not in st.session_state:
    st.session_state.chat_input_key = 0

# ================================
# SIDEBAR — BRAND + SOIL SLIDERS ONLY
# ================================
with st.sidebar:

    # ── Brand strip ──
    st.markdown(f"""
    <div class="sidebar-brand">
        <div class="sidebar-brand-icon"><img class="sidebar-brand-logo" src="data:image/png;base64,{LOGO_B64}" alt="NutriAI logo"></div>
        <div class="sidebar-brand-title">Multimodal NutriAI</div>
        <div class="sidebar-brand-sub">Nutrient Intelligence System</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Soil Data Section ──
    st.markdown('<div class="section-label">◈ Soil & Environment Parameters</div>', unsafe_allow_html=True)

    st.markdown('<div class="soil-section">', unsafe_allow_html=True)
    metadata = {}
    metadata["N"]                 = st.slider("Nitrogen (N) · mg/kg",       0,    135,  50)
    metadata["P"]                 = st.slider("Phosphorus (P) · mg/kg",      0,    135,  50)
    metadata["K"]                 = st.slider("Potassium (K) · mg/kg",       0,    135,  50)
    metadata["ph"]                = st.slider("pH Level",                    3.5,  9.9,  6.5)
    metadata["soil_moisture"]     = st.slider("Soil Moisture · %",           0.0,  45.0, 20.0)
    metadata["temperature"]       = st.slider("Temperature · °C",            0.0,  40.0, 25.0)
    metadata["humidity"]          = st.slider("Humidity · %",                10.0, 100.0,50.0)
    metadata["rainfall"]          = st.slider("Rainfall · mm",               0.0,  170.0,80.0)
    metadata["sunlight_exposure"] = st.slider("Sunlight Exposure · hrs/day", 1.0,  20.0, 8.0)
    st.markdown('</div>', unsafe_allow_html=True)


# ================================
# MAIN AREA — TWO COLUMN LAYOUT
# col_main : upload + predict + results  (left/center)
# col_chat : chatbot panel               (right)
# ================================

col_main, col_chat = st.columns([3, 2])

# ── RIGHT COLUMN — CHATBOT ──────────────────────────────────────
with col_chat:
    st.markdown("""
    <div class="chat-panel-header">
        <div class="section-label">◈ Field Assistant Chat</div>
    </div>
    """, unsafe_allow_html=True)

    # Render chat history
    chat_html = '<div class="chat-container chat-box-inline" id="chat-box">'

    if not st.session_state.chat_messages:
        chat_html += (
            '<div class="chat-empty">'
            'Ask me anything about<br>crops, soil, or plant health…'
            '</div>'
        )

    for msg in st.session_state.chat_messages:
        if msg["role"] == "user":
            # Escape user input so it is displayed as text
            content = html.escape(msg["content"])

            chat_html += (
                '<div class="bubble-row-user">'
                f'<div class="user-bubble">{content}</div>'
                '</div>'
            )

        else:
            # Convert assistant Markdown into HTML
            rendered_content = markdown.markdown(
                msg["content"],
                extensions=["extra", "nl2br"]
            )

            # Allow only safe formatting tags
            rendered_content = bleach.clean(
                rendered_content,
                tags=[
                    "p", "br", "strong", "b", "em", "i",
                    "ul", "ol", "li", "code", "pre",
                    "blockquote"
                ],
                attributes={},
                strip=True
            )

            chat_html += (
                '<div class="bubble-row-bot">'
                '<div class="bot-avatar">🌱</div>'
                f'<div class="assistant-bubble">{rendered_content}</div>'
                '</div>'
            )

    chat_html += '</div>'

    st.markdown(chat_html, unsafe_allow_html=True)

    # Chat input row
    st.markdown("<div style='height:6px'></div>", unsafe_allow_html=True)
    col_spacer, col_inp, col_btn = st.columns([0.2, 5, 1])
    with col_inp:
        user_input = st.text_input(
            label="chat",
            label_visibility="collapsed",
            placeholder="Ask about crops, soil, pests…",
            key=f"chat_input_{st.session_state.chat_input_key}"
        )
    with col_btn:
        send_clicked = st.button("➤", key="send_btn")

    if send_clicked and user_input.strip():
        st.session_state.chat_messages.append({"role": "user", "content": user_input})

        with st.spinner(""):
            reply = get_agriculture_response(st.session_state.chat_messages)

        st.session_state.chat_messages.append({"role": "assistant", "content": reply})

        st.session_state.chat_input_key += 1
        st.rerun()
    col_clr1, col_clr2, col_clr3 = st.columns([1.5, 2, 0.5])
    with col_clr2:
        if st.button("Clear Chat", key="clear_chat"):
            st.session_state.chat_messages = []
            st.rerun()


# ── LEFT/CENTER COLUMN — HERO + UPLOAD + RESULTS ───────────────
with col_main:

    # ── Hero header ──
    st.markdown("""
    <div class="main-hero" style="padding-top:0rem;">
        <div class="hero-eyebrow">Vision + Soil Fusion Model</div>
        <div class="hero-title">Leaf <em>Deficiency</em><br>Detection</div>
        <div class="hero-sub">Upload a leaf image · set soil parameters · get instant diagnosis</div>
    </div>
    """, unsafe_allow_html=True)

    # ── Upload + Predict ──
    uploaded_file = st.file_uploader(
        "Drop leaf image here — JPG, JPEG or PNG",
        type=["jpg", "jpeg", "png"],
        label_visibility="visible"
    )

    st.markdown("<br>", unsafe_allow_html=True)

    st.markdown('<div class="predict-btn">', unsafe_allow_html=True)
    predict_clicked = st.button("⬡  Run Deficiency Analysis", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    # ================================
    # PREDICTION OUTPUT
    # ================================
    if uploaded_file is not None and predict_clicked:
        image = Image.open(uploaded_file).convert("RGB")

        img_prob   = image_prediction(image)
        meta_prob  = metadata_prediction(metadata)
        final_prob = fusion(img_prob, meta_prob)

        predicted   = np.argmax(final_prob)
        label       = class_names[predicted]
        confidence  = np.max(final_prob) * 100

        recommendation = get_recommendation(metadata, label)

        image_np   = np.array(image)
        result_img = cv2.resize(image_np, (400, 400))

        # ── Leaf image with frame ──
        st.markdown('<div class="leaf-frame">', unsafe_allow_html=True)
        st.image(result_img, use_container_width=True)
        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        # ── Color map ──
        color_map = {
            "Healthy":             ("#2ea043", "#0d2e17"),
            "Early Deficiency":    ("#d29922", "#2b2008"),
            "Critical Deficiency": ("#f85149", "#2d0f0e"),
        }
        accent, bg_tint = color_map.get(label, ("#7dd9a8", "#0b1a12"))

        # ── Status card ──
        st.markdown(f"""
        <div class="result-card" style="border-left: 3px solid {accent}; background: linear-gradient(135deg, {bg_tint} 0%, rgba(255,255,255,0.02) 100%);">
            <div class="result-label">Diagnosis</div>
            <div class="result-value" style="color:{accent}; font-size:1.55rem;">{label}</div>
            <span class="result-badge" style="background:rgba(255,255,255,0.05); color:{accent}; border:1px solid {accent}40;">
                {confidence:.1f}% confidence
            </span>
            <div class="confidence-bar" style="margin-top:10px;">
                <div class="confidence-fill" style="width:{confidence:.1f}%; background:linear-gradient(90deg,{bg_tint},{accent});"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Recommendation card ──
        st.markdown(f"""
        <div class="result-card" style="border-left:3px solid rgba(180,140,80,0.5);">
            <div class="result-label">💡 Field Recommendation</div>
            <div class="rec-text">{recommendation}</div>
        </div>
        """, unsafe_allow_html=True)

    elif predict_clicked and uploaded_file is None:
        st.warning("Please upload a leaf image before running the analysis.")