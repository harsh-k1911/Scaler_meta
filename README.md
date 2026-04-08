---
title: Cancer Detection
emoji: 🏥
colorFrom: red
colorTo: blue
sdk: docker
pinned: false
short_description: AI-powered early cancer detection environment
---

# 🏥 Early Cancer Detective - Radiology Agent

A production-ready **AI simulation environment** for early cancer detection.  
This system evaluates decision-making strategies in healthcare using risk scores and radiology features.

---

## 🎯 Problem

Early cancer detection requires balancing:
- Detecting cancer early (high sensitivity)
- Avoiding unnecessary procedures (high specificity)
- Efficient use of medical resources

---

## ⚙️ System Overview

Each patient contains:
- Risk score (0–1)
- Radiology image features
- Symptoms
- Age & family history

---

## 🧠 Actions

The AI agent chooses:

- **Order Biopsy** → high-risk patients  
- **Follow-up** → uncertain cases  
- **Clear Patient** → low-risk cases  

---

## 🏆 Reward System

- +500 → early cancer detection  
- -1000 → missed cancer (critical)  
- -50 → unnecessary biopsy  

---

## 🚀 Run Locally

```bash
pip install -r requirements.txt
python baseline.py