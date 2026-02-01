import logging
import json
import os
import random
import glob
import string
import base64
import re
import io
import secrets
import requests
from concurrent.futures import ThreadPoolExecutor
import threading
from urllib.parse import urlparse, parse_qs, quote
from flask import Flask, render_template, request, abort, make_response, send_file
import base64
from io import BytesIO
from itertools import cycle
import time

# Enable logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)
logger = logging.getLogger(__name__)

# Global session
session = requests.Session()
session.headers.update({
    'Accept': '*/*',
    'Accept-Encoding': 'identity',
    'Accept-Language': 'en-US,en;q=0.9',
    'Auth-Key': 'appxapi',
    'Client-Service': 'Appx',
    'Connection': 'keep-alive',
    'Device-Type': '',
    'sec-ch-ua': '"Google Chrome";v="141", "Not?A_Brand";v="8", "Chromium";v="141"',
    'sec-ch-ua-mobile': '?0',
    'sec-ch-ua-platform': '"Windows"',
    'Sec-Fetch-Dest': 'empty',
    'Sec-Fetch-Mode': 'cors',
    'Sec-Fetch-Site': 'same-site',
    'source': 'website',
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
})

# Lock for thread safety
lock = threading.Lock()

# (HTML generation is now done locally; no external HTML API)

# Default photo URL
DEFAULT_PHOTO = "/static/king.jpg"

# Channel link for popup
CHANNEL_LINK = "https://t.me/QuizChannelrajasthan"

# Quality Education specific
QUALITY_BASE_URL = "https://qualityeducation.in/app/webapi"
QUALITY_CATEGORY_URL = f"{QUALITY_BASE_URL}/Dashboard/getCategoryUpdated"
QUALITY_PACKAGE_URL = f"{QUALITY_BASE_URL}/package/getPackage"
QUALITY_COURSE_DETAIL_URL = f"{QUALITY_BASE_URL}/dashboard/coursedetail"
QUALITY_TEST_QUES_URL = f"{QUALITY_BASE_URL}/exam/getTestQuesnew"
QUALITY_DEFAULT_USER_ID = "323"

# KrutiDev to Unicode converter
def KrutiDev_to_Unicode(krutidev_substring):
    modified_substring = krutidev_substring
    array_one = ["ñ","Q+Z","sas","aa",")Z","ZZ","'","'","\"","\"",
    "å", "ƒ", "„", "…", "†", "‡", "ˆ", "‰", "Š", "‹",
    "¶+", "d+", "[+k","[+", "x+", "T+", "t+", "M+", "<+", "Q+", ";+", "j+", "u+",
    "Ùk", "Ù", "Dr", "–", "—","é","™","=kk","f=k",
    "à", "á", "â", "ã", "ºz", "º", "í", "{k", "{", "=", "«",
    "Nî", "Vî", "Bî", "Mî", "<î", "|", "K", "}",
    "J", "Vª", "Mª", "<ªª", "Nª", "Ø", "Ý", "nzZ", "æ", "ç", "Á", "xz", "#", ":",
    "v‚","vks", "vkS", "vk", "v", "b±", "Ã", "bZ", "b", "m", "Å", ",s", ",", "_",
    "ô", "d", "Dk", "D", "[k", "[", "x","Xk", "X", "Ä", "?k", "?", "³",
    "pkS", "p", "Pk", "P", "N", "t", "Tk", "T", ">", "÷", "¥",
    "ê", "ë", "V", "B", "ì", "ï", "M+", "<+", "M", "<", ".k", ".",
    "r", "Rk", "R", "Fk", "F", ")", "n", "/k", "èk", "/", "Ë", "è", "u", "Uk", "U",
    "i", "Ik", "I", "Q", "¶", "c", "Ck", "C", "Hk", "H", "e", "Ek", "E",
    ";", "¸", "j", "y", "Yk", "Y", "G", "o", "Ok", "O",
    "'k", "'", " \"k", " \"", "l", "Lk", "L", "g",
    "È", "z",
    "Ì", "Í", "Î", "Ï", "Ñ", "Ò", "Ó", "Ô", "Ö", "Ø", "Ù","Ük", "Ü",
    "‚", "ks", "kS", "k", "h", "q", "w", "`", "s", "S",
    "a", "¡", "%", "W", "•", "·", "∙", "·", "~j", "~", " \\","+"," ः",
    "^", "*", "Þ", "ß", "(", "¼", "½", "¿", "À", "¾", "A", "-", "&", "&", "Œ", "]","~ ","@"]
    array_two = ["॰","QZ+","sa","a","र्द्ध","Z"," \""," \"","'","'",
    "०", "१", "२", "३", "४", "५", "६", "७", "८", "९",
    "फ़्", "क़", "ख़", "ख़्", "ग़", "ज़्", "ज़", "ड़", "ढ़", "फ़", "य़", "ऱ", "ऩ",
    "त्त", "त्त्", "क्त", "दृ", "कृ","न्न","न्न्","=k","f=",
    "ह्न", "ह्य", "हृ", "ह्म", "ह्र", "ह्", "द्द", "क्ष", "क्ष्", "त्र", "त्र्",
    "छ्य", "ट्य", "ठ्य", "ड्य", "ढ्य", "द्य", "ज्ञ", "द्व",
    "श्र", "ट्र", "ड्र", "ढ्र", "छ्र", "क्र", "फ्र", "र्द्र", "द्र", "प्र", "प्र", "ग्र", "रु", "रू",
    "ऑ", "ओ", "औ", "आ", "अ", "ईं", "ई", "ई", "इ", "उ", "ऊ", "ऐ", "ए", "ऋ",
    "क्क", "क", "क", "क्", "ख", "ख्", "ग", "ग", "ग्", "घ", "घ", "घ्", "ङ",
    "चै", "च", "च", "च्", "छ", "ज", "ज", "ज्", "झ", "झ्", "ञ",
    "ट्ट", "ट्ठ", "ट", "ठ", "ड्ड", "ड्ढ", "ड़", "ढ़", "ड", "ढ", "ण", "ण्",
    "त", "त", "त्", "थ", "थ्", "द्ध", "द", "ध", "ध", "ध्", "ध्", "ध्", "न", "न", "न्",
    "प", "प", "प्", "फ", "फ्", "ब", "ब", "ब्", "भ", "भ्", "म", "म", "म्",
    "य", "य्", "र", "ल", "ल", "ल्", "ळ", "व", "व", "व्",
    "श", "श्", "ष", "ष्", "स", "स", "स्", "ह",
    "ीं", "्र",
    "द्द", "ट्ट","ट्ठ","ड्ड","कृ","भ","्य","ड्ढ","झ्","क्र","त्त्","श","श्",
    "ॉ", "ो", "ौ", "ा", "ी", "ु", "ू", "ृ", "े", "ै",
    "ं", "ँ", "ः", "ॅ", "ऽ", "ऽ", "ऽ", "ऽ", "्र", "्", "?", "़",":",
    "‘", "’", "“", "”", ";", "(", ")", "{", "}", "=", "।", ".", "-", "µ", "॰", ",","् ","/"]
    array_one_length = len(array_one)
    # Specialty characters
    # Move "f" to correct position and replace
    modified_substring = " " + modified_substring + " "
    position_of_f = modified_substring.rfind("f")
    while (position_of_f != -1):
        modified_substring = modified_substring[:position_of_f] + modified_substring[position_of_f+1] + modified_substring[position_of_f] + modified_substring[position_of_f+2:]
        position_of_f = modified_substring.rfind("f",0, position_of_f - 1 ) # search for f ahead of the current position.
    modified_substring = modified_substring.replace("f","ि")
    modified_substring = modified_substring.strip()
    # Move "half R" to correct position and replace
    modified_substring = " " + modified_substring + " "
    position_of_r = modified_substring.find("Z")
    set_of_matras = ["‚", "ks", "kS", "k", "h", "q", "w", "`", "s", "S", "a", "¡", "%", "W", "·", "~ ", "~"]
    while (position_of_r != -1):
        modified_substring = modified_substring.replace("Z","",1)
        if modified_substring[position_of_r - 1] in set_of_matras:
            modified_substring = modified_substring[:position_of_r - 2] + "j~" + modified_substring[position_of_r - 2:]
        else:
            modified_substring = modified_substring[:position_of_r - 1] + "j~" + modified_substring[position_of_r - 1:]
        position_of_r = modified_substring.find("Z")
    modified_substring = modified_substring.strip()
    # Replace ASCII with Unicode
    for input_symbol_idx in range(0, array_one_length):
        modified_substring = modified_substring.replace(array_one[input_symbol_idx ] , array_two[input_symbol_idx] )
    return modified_substring

# Quality Education helper functions
def make_post_request_quality(url, data):
    """Make POST request to Quality Education API"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
        'Content-Type': 'application/json',
        'Accept': 'application/json',
        'Accept-Language': 'en-US,en;q=0.9',
        'Connection': 'keep-alive',
    }
    try:
        logger.info(f"Making request to: {url}")
        logger.info(f"Request data: {data}")
        
        response = requests.post(url, json=data, headers=headers, timeout=15)
        logger.info(f"Response status: {response.status_code}")
        
        if response.status_code != 200:
            logger.error(f"HTTP Error: {response.status_code}")
            logger.error(f"Response text: {response.text}")
            return None
        
        # Try to parse JSON regardless of content-type
        try:
            result = response.json()
            logger.info(f"JSON Response received successfully from {url}")
            logger.info(f"Response keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
            return result
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse JSON: {e}")
            logger.error(f"Response text: {response.text[:500]}...")
            return None
            
    except Exception as e:
        logger.error(f"Error making request: {e}")
        return None

def format_for_api_quality(test_data, test_info):
    """Format the raw test data into the API-required structure for Quality Education"""
    formatted = {
        "test_title": test_info.get('test_title', 'N/A'),
        "test_time": int(test_info.get('test_duration', 0)),
        "questions": []
    }
    
    # Extract from params > examInfo > ot_user_test_subject_view
    if 'params' in test_data and 'examInfo' in test_data['params']:
        subjects = test_data['params']['examInfo'].get('ot_user_test_subject_view', [])
        for subject in subjects:
            questions = subject.get('ot_question', [])
            for que in questions:
                tlq = que.get('ot_test_language_question', {})
                question_text = tlq.get('tlq_question_text_hindi', '').strip()
                if not question_text:
                    continue  # Skip empty questions
                
                options_hindi = tlq.get('tlq_options_hindi', '')
                options = [opt.strip() for opt in options_hindi.split('###OPT###') if opt.strip()]
                
                correct_opt = tlq.get('tlq_correct_option', '1')
                try:
                    answer_index = int(correct_opt) - 1
                    answer = options[answer_index] if answer_index < len(options) else 'N/A'
                except:
                    answer = 'N/A'
                
                explanation = tlq.get('tlq_hindi_solution', '').strip()
                
                formatted['questions'].append({
                    "question": question_text,
                    "options": options[:4],  # Assume 4 options
                    "answer": answer,
                    "explanation": explanation
                })
    
    logger.info(f"Formatted {len(formatted['questions'])} questions for API")
    return formatted

def fetch_categories_quality():
    data = {"user_id": QUALITY_DEFAULT_USER_ID}
    response = make_post_request_quality(QUALITY_CATEGORY_URL, data)
    
    if not response:
        return []
    
    # Check response structure
    if 'params' in response and 'category' in response['params']:
        categories = response['params']['category']
    elif 'category' in response:
        categories = response['category']
    else:
        logger.error(f"Unexpected response format: {response}")
        return []
    
    return categories

def fetch_packages_quality(category_id):
    data = {"user_id": QUALITY_DEFAULT_USER_ID, "categoryID": str(category_id)}
    response = make_post_request_quality(QUALITY_PACKAGE_URL, data)
    
    if not response:
        return []
    
    if 'packageList' in response:
        packages = response['packageList']
    elif 'params' in response and 'packageList' in response['params']:
        packages = response['params']['packageList']
    else:
        logger.error("No packages found")
        return []
    
    return packages

def fetch_tests_quality(pack_id):
    data = {"pack_id": str(pack_id), "user_id": QUALITY_DEFAULT_USER_ID}
    response = make_post_request_quality(QUALITY_COURSE_DETAIL_URL, data)
    
    if not response:
        return {'free_exams': [], 'mock_exams': []}
    
    free_exams = []
    mock_exams = []
    
    if 'results_freeexam' in response:
        free_exams = response['results_freeexam']
    if 'results_mocexam' in response:
        mock_exams = response['results_mocexam']
    
    if 'params' in response:
        params = response['params']
        if 'results_freeexam' in params:
            free_exams = params['results_freeexam']
        if 'results_mocexam' in params:
            mock_exams = params['results_mocexam']
    
    return {'free_exams': free_exams, 'mock_exams': mock_exams}

# Read input.txt
def load_sites():
    sites = {}
    
    # Hardcode Quality Education site first (appears at top)
    sites['Quality Education'] = {'api_url': QUALITY_BASE_URL, 'base_url': 'https://qualityeducation.in', 'photo_url': "https://play-lh.googleusercontent.com/YsmBrZzGGfJN6UGRZTz1Hv1G0Ns3K7xmQW12h1Ro97jXwEG6VRmd26v3ne6i1r-5-T7H=w480-h960-rw"}
    
    try:
        with open('input.txt', 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                # Find the position of first http
                http_pos = line.find('http')
                if http_pos == -1:
                    continue
                name = line[:http_pos].strip()
                rest = line[http_pos:].strip()
                api_url = rest
                photo_url = DEFAULT_PHOTO
                if '*' in rest:
                    api_part, photo_part = rest.split('*', 1)
                    api_url = api_part.strip()
                    photo_part = photo_part.strip()
                    if photo_part:
                        photo_url = photo_part
                base_url = api_url.replace('api.', '').rstrip('/')
                # Special handling for Uncategorized or similar
                display_name = "All Test Here" if 'uncategorized' in name.lower() else name
                # Force photo to king for Uncategorized
                if 'uncategorized' in name.lower():
                    photo_url = DEFAULT_PHOTO
                sites[display_name] = {'api_url': api_url, 'base_url': base_url, 'photo_url': photo_url}
    except FileNotFoundError:
        logger.error("output.txt not found")
    return sites

sites = load_sites()

def resolve_site_name(name):
    """
    Try to resolve a site name in a more forgiving way:
    - exact match first
    - then case-insensitive, space-insensitive match
    """
    if name in sites:
        return name
    normalized = name.replace(' ', '').lower()
    for key in sites.keys():
        if key.replace(' ', '').lower() == normalized:
            return key
    return None

def clean_filename_part(text):
    if not text:
        return ''
    # Remove special chars
    text = re.sub(r'[^\w\s-]', '', text).strip().lower()
    text = re.sub(r'[-\s]+', '_', text)
    return text[:30]  # Limit length

def make_disposition(filename):
    # ASCII fallback
    ascii_name = re.sub(r'[^\x00-\x7F]+', '_', filename)
    # UTF-8 encoded
    encoded = quote(filename.encode('utf-8'))
    return f'inline; filename="{ascii_name}"; filename*=UTF-8\'\'{encoded}'

def extract_text(html_text):
    if not html_text:
        return ''
    
    # Remove the specific CSS prefix: *{overflow-wrap: break-word;} img {max-width:100% !important}
    # Make it flexible for spaces and minor variations
    css_prefix_pattern = r'^\s*\*\s*\{[^}]*(?:overflow-wrap|word-wrap|hyphens)[:\s]*break-word[^}]*\}\s*img\s*\{[^}]*max-width\s*:\s*100%[^}]*!\s*important[^}]*\}\s*'
    clean_text = re.sub(css_prefix_pattern, '', html_text, flags=re.IGNORECASE | re.MULTILINE | re.DOTALL)
    
    # Remove any @font-face blocks more aggressively
    clean_text = re.sub(r'@font-face\s*\{(?:[^{}]|{[^}]*})*\}\s*', '', clean_text, flags=re.IGNORECASE | re.DOTALL | re.MULTILINE)
    
    # Remove any remaining inline style or script blocks
    clean_text = re.sub(r'<style[^>]*>.*?</style>', '', clean_text, flags=re.IGNORECASE | re.DOTALL)
    clean_text = re.sub(r'<script[^>]*>.*?</script>', '', clean_text, flags=re.IGNORECASE | re.DOTALL)
    
    # Remove HTML tags
    clean_text = re.sub(r'<[^>]+>', '', clean_text)
    
    # Remove any leftover CSS-like fragments (e.g., {property:value})
    clean_text = re.sub(r'\{[^}]+\}', '', clean_text)
    
    # Remove extra whitespace and normalize
    clean_text = re.sub(r'\s+', ' ', clean_text).strip()
    
    return clean_text

def get_quiz_content(html):
    if not html:
        return ''
    original_html = html
    # Remove style and script
    html = re.sub(r'<style.*?</style>', '', html, flags=re.IGNORECASE | re.DOTALL | re.MULTILINE)
    html = re.sub(r'<script.*?</script>', '', html, flags=re.IGNORECASE | re.DOTALL | re.MULTILINE)
    # Find all img src with bulk_uploader_images
    imgs = re.findall(r'<img[^>]*src=["\']([^"\']*bulk_uploader_images[^"\']*)["\'][^>]*>', html, re.IGNORECASE)
    # Extract text from non-img content
    text = re.sub(r'<img[^>]*>|<[^>]+>', '', html)
    text = re.sub(r'\s+', ' ', text).strip()
    # Improved KrutiDev detection: if contains lowercase letters (typical of KrutiDev), or specific strings
    if re.search(r'[a-z]', text) or 'Rajpurohit' in original_html or 'Kruti Dev' in original_html:
        text = KrutiDev_to_Unicode(text)
    content_parts = []
    if text:
        content_parts.append(text)
    for img_src in imgs:
        content_parts.append(f'"{img_src}"')
    return ' '.join(content_parts)

def generate_quiz_html(test_title, test_time, questions_list):
    """
    Generate a simple standalone HTML quiz page (no encryption / external API).
    questions_list: list of dicts with keys: question, options (list), answer, explanation
    """
    total_time_seconds = int(test_time) * 60 if test_time else len(questions_list) * 60
    questions_json = json.dumps([
        {
            "question": q.get("question", ""),
            "options": q.get("options", []),
            # store correct index (1-based) by matching answer text to options; fallback 0
            "correct": next(
                (i + 1 for i, opt in enumerate(q.get("options", [])) if q.get("answer", "").strip() in opt.strip()),
                0
            ),
            "explanation": q.get("explanation", "")
        }
        for q in questions_list
    ], ensure_ascii=False)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>{test_title}</title>
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body {{
            font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
            margin: 0;
            padding: 0;
            background: #f5f7fb;
            color: #222;
        }}
        .app-header {{
            position: sticky;
            top: 0;
            z-index: 10;
            background: #fff;
            padding: 10px 16px;
            box-shadow: 0 1px 4px rgba(0,0,0,0.08);
            display: flex;
            justify-content: space-between;
            align-items: center;
        }}
        .title {{
            font-size: 16px;
            font-weight: 600;
        }}
        .timer {{
            font-size: 14px;
            padding: 6px 12px;
            border-radius: 999px;
            background: #eef4ff;
            color: #1d4ed8;
            font-weight: 600;
        }}
        .container {{
            max-width: 900px;
            margin: 16px auto 80px;
            padding: 0 10px;
        }}
        .question-card {{
            background: #fff;
            border-radius: 12px;
            box-shadow: 0 2px 6px rgba(15,23,42,0.06);
            padding: 18px 16px 16px;
        }}
        .q-header {{
            font-size: 15px;
            font-weight: 600;
            margin-bottom: 10px;
            color: #1f2933;
        }}
        .q-text {{
            font-size: 15px;
            margin-bottom: 16px;
            white-space: pre-wrap;
        }}
        .options {{
            list-style: none;
            padding: 0;
            margin: 0;
        }}
        .option {{
            display: flex;
            align-items: flex-start;
            gap: 8px;
            margin-bottom: 10px;
            padding: 10px 12px;
            border-radius: 10px;
            border: 1px solid #e5e7eb;
            background: #fafafa;
            cursor: pointer;
            transition: background 0.15s ease, border-color 0.15s ease, transform 0.1s ease;
        }}
        .option:hover {{
            background: #eef2ff;
            border-color: #6366f1;
            transform: translateY(-1px);
        }}
        .option input {{
            margin-top: 3px;
        }}
        .option-label {{
            flex: 1;
            font-size: 14px;
        }}
        .option.correct-review {{
            background: #ecfdf3;
            border-color: #16a34a;
            color: #14532d;
        }}
        .option.wrong-review {{
            background: #fef2f2;
            border-color: #dc2626;
            color: #7f1d1d;
        }}
        .option.correct-only {{
            background: #eff6ff;
            border-color: #2563eb;
            color: #1e3a8a;
        }}
        .nav-bar {{
            position: fixed;
            bottom: 0;
            left: 0;
            right: 0;
            background: #fff;
            box-shadow: 0 -1px 4px rgba(0,0,0,0.08);
            padding: 8px 10px;
        }}
        .nav-inner {{
            max-width: 900px;
            margin: 0 auto;
            display: flex;
            gap: 8px;
        }}
        .nav-inner button {{
            flex: 1;
            padding: 10px 12px;
            border-radius: 999px;
            border: none;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.1s ease, box-shadow 0.1s ease;
        }}
        .btn-secondary {{
            background: #f3f4f6;
            color: #111827;
        }}
        .btn-primary {{
            background: #4f46e5;
            color: #fff;
        }}
        .nav-inner button:disabled {{
            opacity: 0.5;
            cursor: default;
            box-shadow: none;
            transform: none;
        }}
        .nav-inner button:not(:disabled):hover {{
            box-shadow: 0 1px 4px rgba(0,0,0,0.16);
            transform: translateY(-1px);
        }}
        .palette {{
            margin-top: 14px;
            display: flex;
            flex-wrap: wrap;
            gap: 6px;
        }}
        .q-pill {{
            width: 28px;
            height: 28px;
            border-radius: 999px;
            font-size: 12px;
            border: 1px solid #d1d5db;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            background: #f9fafb;
        }}
        .q-pill.answered {{
            background: #bbf7d0;
            border-color: #16a34a;
        }}
        .q-pill.current {{
            border-color: #4f46e5;
            box-shadow: 0 0 0 2px rgba(79,70,229,0.3);
        }}
        .summary {{
            margin-top: 16px;
            padding: 14px 12px;
            border-radius: 12px;
            background: #f9fafb;
            border: 1px solid #e5e7eb;
            font-size: 14px;
        }}
        .summary strong {{
            font-size: 16px;
        }}
        .explanation {{
            margin-top: 12px;
            padding: 10px 12px;
            border-radius: 10px;
            background: #eff6ff;
            border: 1px solid #bfdbfe;
            font-size: 14px;
        }}
        @media (max-width: 600px) {{
            .title {{
                font-size: 14px;
            }}
            .q-text {{
                font-size: 14px;
            }}
        }}
    </style>
</head>
<body>
    <div class="app-header">
        <div class="title">{test_title}</div>
        <div class="timer" id="timer">Time: {int(test_time):02d}:00</div>
    </div>
    <div class="container">
        <div class="question-card">
            <div class="q-header">
                Question <span id="q-number">1</span> / <span id="q-total"></span>
            </div>
            <div class="q-text" id="q-text"></div>
            <ul class="options" id="options"></ul>
            <div class="explanation" id="explanation" style="display:none;"></div>
        </div>
        <div class="summary" id="summary" style="display:none;"></div>
        <div class="palette" id="palette"></div>
    </div>
    <div class="nav-bar">
        <div class="nav-inner">
            <button class="btn-secondary" id="prev-btn">Previous</button>
            <button class="btn-secondary" id="next-btn">Next</button>
            <button class="btn-primary" id="submit-btn">Submit</button>
        </div>
    </div>
    <script>
        const questions = {questions_json};
        const totalQuestions = questions.length;
        const totalTime = {total_time_seconds};
        let timeLeft = totalTime;
        let current = 0;
        let answers = {{}};
        let submitted = false;
        let timerId = null;

        const qNumberEl = document.getElementById('q-number');
        const qTotalEl = document.getElementById('q-total');
        const qTextEl = document.getElementById('q-text');
        const optionsEl = document.getElementById('options');
        const explanationEl = document.getElementById('explanation');
        const summaryEl = document.getElementById('summary');
        const paletteEl = document.getElementById('palette');
        const timerEl = document.getElementById('timer');
        const prevBtn = document.getElementById('prev-btn');
        const nextBtn = document.getElementById('next-btn');
        const submitBtn = document.getElementById('submit-btn');

        function renderPalette() {{
            paletteEl.innerHTML = '';
            for (let i = 0; i < totalQuestions; i++) {{
                const pill = document.createElement('button');
                pill.type = 'button';
                pill.textContent = i + 1;
                pill.className = 'q-pill';
                if (answers[i] != null) pill.classList.add('answered');
                if (i === current) pill.classList.add('current');
                pill.onclick = () => {{
                    current = i;
                    renderQuestion();
                }};
                paletteEl.appendChild(pill);
            }}
        }}

        function renderQuestion() {{
            const q = questions[current];
            qNumberEl.textContent = current + 1;
            qTotalEl.textContent = totalQuestions;
            qTextEl.textContent = q.question || '';

            optionsEl.innerHTML = '';
            explanationEl.style.display = submitted ? 'block' : 'none';
            explanationEl.textContent = submitted && q.explanation ? 'Explanation: ' + q.explanation : '';

            q.options.forEach((opt, idx) => {{
                const li = document.createElement('li');
                li.className = 'option';

                const input = document.createElement('input');
                input.type = 'radio';
                input.name = 'q_' + current;
                input.value = idx + 1;
                input.checked = answers[current] === (idx + 1);
                input.onchange = () => {{
                    if (!submitted) {{
                        answers[current] = idx + 1;
                        renderPalette();
                    }}
                }};

                const label = document.createElement('div');
                label.className = 'option-label';
                label.textContent = opt;

                li.appendChild(input);
                li.appendChild(label);

                if (!submitted) {{
                    li.onclick = (e) => {{
                        if (e.target !== input) {{
                            input.checked = true;
                            input.onchange();
                        }}
                    }};
                }} else {{
                    const isCorrect = (idx + 1) === q.correct;
                    const isUser = answers[current] === (idx + 1);
                    if (isCorrect && isUser) {{
                        li.classList.add('correct-review');
                    }} else if (isUser && !isCorrect) {{
                        li.classList.add('wrong-review');
                    }} else if (isCorrect) {{
                        li.classList.add('correct-only');
                    }}
                }}

                optionsEl.appendChild(li);
            }});

            prevBtn.disabled = current === 0;
            nextBtn.disabled = current === totalQuestions - 1 || submitted;

            renderPalette();
        }}

        function startTimer() {{
            timerId = setInterval(() => {{
                if (timeLeft <= 0) {{
                    clearInterval(timerId);
                    if (!submitted) submitQuiz();
                    return;
                }}
                timeLeft--;
                const m = Math.floor(timeLeft / 60);
                const s = timeLeft % 60;
                timerEl.textContent = 'Time: ' + String(m).padStart(2,'0') + ':' + String(s).padStart(2,'0');
            }}, 1000);
        }}

        function submitQuiz() {{
            submitted = true;
            clearInterval(timerId);
            let attempted = 0;
            let correct = 0;
            for (let i = 0; i < totalQuestions; i++) {{
                if (answers[i] != null) {{
                    attempted++;
                    if (answers[i] === questions[i].correct) correct++;
                }}
            }}
            const score = correct;
            const accuracy = attempted ? ((correct / attempted) * 100).toFixed(1) : 0;
            summaryEl.style.display = 'block';
            summaryEl.innerHTML = `
                <strong>Result</strong><br>
                Score: ${{score}} / ${{totalQuestions}}<br>
                Attempted: ${{attempted}} / ${{totalQuestions}}<br>
                Accuracy: ${{accuracy}}%
            `;
            submitBtn.disabled = true;
            submitBtn.textContent = 'Submitted';
            renderQuestion();
        }}

        prevBtn.onclick = () => {{
            if (current > 0) {{
                current--;
                renderQuestion();
            }}
        }};
        nextBtn.onclick = () => {{
            if (current < totalQuestions - 1) {{
                current++;
                renderQuestion();
            }}
        }};
        submitBtn.onclick = () => {{
            if (!submitted && confirm('Submit the test?')) {{
                submitQuiz();
            }}
        }};

        // init
        if (totalQuestions === 0) {{
            document.querySelector('.container').innerHTML = '<p style="padding:16px;">No questions found.</p>';
            submitBtn.disabled = true;
            prevBtn.disabled = true;
            nextBtn.disabled = true;
        }} else {{
            renderQuestion();
            startTimer();
        }}
    </script>
</body>
</html>"""
    return html

def fetch_and_generate_html(url, language, test_title, test_time):
    if not url:
        logger.error("No URL provided for quiz fetch")
        return None, 0, ''
    url = url.replace('\\/', '/')
    try:
        logger.info(f"Fetching quiz data from: {url}")
        response = session.get(url, timeout=10)
        logger.info(f"Quiz API response status: {response.status_code}")
        if response.status_code == 200:
            try:
                data = response.json()
            except json.JSONDecodeError as json_err:
                logger.error(f"Invalid JSON response from quiz API: {json_err}. Response content: {response.text[:500]}")
                return None, 0, ''
            questions_list = []
            for item in data:
                question_html = item.get('question', '')
                question_content = get_quiz_content(question_html)
                raw_options_html = []
                for i in range(1, 11):
                    opt_html = item.get(f'option_{i}', '')
                    if opt_html.strip():
                        raw_options_html.append(opt_html)
                options_contents = [get_quiz_content(opt) for opt in raw_options_html]
                answer_str = item.get('answer', '1')
                answer_parts = []
                if ',' in answer_str:
                    nums = [int(num.strip()) for num in answer_str.split(',') if num.strip().isdigit()]
                    for num in nums:
                        if 0 < num <= len(options_contents):
                            answer_parts.append(options_contents[num - 1])
                else:
                    try:
                        answer_num = int(answer_str)
                        if 0 < answer_num <= len(options_contents):
                            answer_parts = [options_contents[answer_num - 1]]
                    except ValueError:
                        pass
                answer_content = ', '.join(answer_parts) if answer_parts else 'Unknown'
                solution_html = item.get('solution_text', '')
                explanation_content = get_quiz_content(solution_html) if solution_html else question_content
                if question_content and options_contents:
                    questions_list.append({
                        "question": question_content,
                        "options": options_contents,
                        "answer": answer_content,
                        "explanation": explanation_content
                    })
            
            total_time_minutes = int(test_time) if test_time else len(questions_list)
            full_title = f"{test_title} - {language.capitalize()}"
            html_content = generate_quiz_html(full_title, total_time_minutes, questions_list)
            return html_content, len(questions_list), full_title
        else:
            logger.error(f"Quiz fetch failed: {response.status_code} - {response.text[:200]}")
            return None, 0, ''
    except Exception as e:
        logger.error(f"Exception in fetch_and_generate_html: {e}")
        return None, 0, ''
    except Exception as e:
        logger.error(f"Exception in fetch_and_generate_html: {e}")
        return None, 0, ''

def fetch_test_series(api_url):
    all_series = []
    start = 0
    while True:
        url = f"{api_url}/get/test_series?start={start}&count=10&search=&client_api_url=&exam_id="
        try:
            response = session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                series = data.get('data', [])
                if not series:
                    break
                all_series.extend(series)
                start += 10
            else:
                break
        except Exception:
            break
    return all_series

def fetch_subjects(api_url, ts_id):
    url = f"{api_url}/get/testseries_subjects?testseries_id={ts_id}"
    try:
        response = session.get(url, timeout=10)
        if response.status_code == 200:
            data = response.json()
            return data.get('data', [])
    except Exception:
        pass
    return []

def fetch_test_titles(api_url, ts_id, sub_id):
    all_tests = []
    start = 0
    while True:
        url = f"{api_url}/get/test_titlev2?testseriesid={ts_id}&subject_id={sub_id}&userid=-1&search=&start={start}"
        try:
            response = session.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                tests = data.get('test_titles', [])
                if not tests:
                    break
                all_tests.extend(tests)
                start += 10  # Assuming 10 per page
            else:
                break
        except Exception:
            break
    return all_tests

app = Flask(__name__)
app.config['JSON_AS_ASCII'] = False  # Ensure UTF-8 for any JSON if needed

@app.route('/.well-known/appspecific/com.chrome.devtools.json')
def chrome_devtools():
    return '{"version": "1.0"}', 200, {'Content-Type': 'application/json; charset=utf-8'}

@app.route('/static/king.jpg')
def serve_king():
    try:
        return send_file('king.jpg', mimetype='image/jpeg')
    except FileNotFoundError:
        logger.error("king.jpg not found in root directory")
        abort(404)

@app.route('/')
def index():
    site_list = [{'name': name, 'base_url': data['base_url'], 'photo_url': data['photo_url']} for name, data in sites.items()]
    response = make_response(render_template('index.html', sites=site_list, default_photo=DEFAULT_PHOTO, channel_link=CHANNEL_LINK))
    response.headers['Content-Type'] = 'text/html; charset=utf-8'
    return response

@app.route('/sit/<<site_name>')defd test_series(site_name):    resolvedi = resolve_site_name(site_name)   r if not resolved:        abort(404)
    site_name = reso_codelvnewe</d

04)
    api_url = sites[site_name]['api_url']
    base_url = sites[site_name]['base_url']
    session.headers.update({
        'Origin': base_url.rstrip('/'),
        'Referer': base_url,
    })
    if site_name == 'Quality Education':
        test_series_list = fetch_categories_quality()
        ts_list = []
        for i, ts in enumerate(test_series_list):
            ts_id_raw = ts.get('exam_cat_id')
            try:
                ts_id_val = int(ts_id_raw) if ts_id_raw is not None else i
            except (ValueError, TypeError):
                continue
            logo = ''
            ts_list.append({'id': ts_id_val, 'title': ts.get('exam_cat_name', f'TS {ts_id_val}'), 'logo': logo})
    else:
        test_series_list = fetch_test_series(api_url)
        ts_list = []
        for i, ts in enumerate(test_series_list):
            ts_id_raw = ts.get('id')
            try:
                ts_id_val = int(ts_id_raw) if ts_id_raw is not None else i
            except (ValueError, TypeError):
                continue
            logo = ts.get('logo', '').replace('\\', '')
            ts_list.append({'id': ts_id_val, 'title': ts.get('title', f'TS {ts_id_val}'), 'logo': logo})
    response = make_response(render_template('list.html', items=ts_list, title=f"Test Series for {site_name}", channel_link=CHANNEL_LINK))
    response.headers['Content-Type'] = 'text/html; charset=utf-8'
    return response

@app.route('/site/<site_name>/ts/<int:ts_id>')
def subjects(site_name, ts_id):
    if site_name not in sites:
        abort(404)
    api_url = sites[site_name]['api_url']
    base_url = sites[site_name]['base_url']
    session.headers.update({
        'Origin': base_url.rstrip('/'),
        'Referer': base_url,
    })
    if site_name == 'Quality Education':
        subjects_list = fetch_packages_quality(ts_id)
        sub_list = []
        for i, sub in enumerate(subjects_list):
            sub_id_raw = sub.get('sub_pack_id')
            try:
                sub_id = int(sub_id_raw) if sub_id_raw is not None else i
            except (ValueError, TypeError):
                continue
            sub_name = sub.get('sub_pack_title', f'Sub {sub_id}')
            logo = ''
            # Special handling for Uncategorized subject
            if 'uncategorized' in sub_name.lower():
                sub_name = 'All Test Here'
                logo = DEFAULT_PHOTO
            sub_list.append({'id': sub_id, 'name': sub_name, 'logo': logo})
        categories = fetch_categories_quality()
        ts_title = next((ts.get('exam_cat_name', f'TS {ts_id}') for ts in categories if int(ts.get('exam_cat_id', 0)) == ts_id), 'Unknown')
    else:
        subjects_list = fetch_subjects(api_url, ts_id)
        sub_list = []
        for i, sub in enumerate(subjects_list):
            sub_id_raw = sub.get('subjectid')
            try:
                sub_id = int(sub_id_raw) if sub_id_raw is not None else i
            except (ValueError, TypeError):
                continue
            sub_name = sub.get('subject_name', f'Sub {sub_id}')
            logo = ''
            # Special handling for Uncategorized subject
            if 'uncategorized' in sub_name.lower():
                sub_name = 'All Test Here'
                logo = DEFAULT_PHOTO
            sub_list.append({'id': sub_id, 'name': sub_name, 'logo': logo})
        test_series_list = fetch_test_series(api_url)
        ts_title = next((ts.get('title', f'TS {ts_id}') for ts in test_series_list if str(ts.get('id', '')) == str(ts_id)), 'Unknown')
    response = make_response(render_template('list.html', items=sub_list, title=f"Subjects for {ts_title}", channel_link=CHANNEL_LINK))
    response.headers['Content-Type'] = 'text/html; charset=utf-8'
    return response

@app.route('/site/<site_name>/ts/<int:ts_id>/sub/<string:sub_id_str>')
def tests(site_name, ts_id, sub_id_str):
    if site_name not in sites:
        abort(404)
    try:
        sub_id = int(sub_id_str)
    except ValueError:
        abort(404)
    api_url = sites[site_name]['api_url']
    base_url = sites[site_name]['base_url']
    session.headers.update({
        'Origin': base_url.rstrip('/'),
        'Referer': base_url,
    })
    if site_name == 'Quality Education':
        tests_data = fetch_tests_quality(sub_id)
        free_exams = tests_data['free_exams']
        mock_exams = tests_data['mock_exams']
        test_list = []
        test_index = 0
        for test in free_exams + mock_exams:
            title = test.get('test_title', '')
            test_list.append({'id': test_index, 'title': f"{test_index + 1} - {title}"})
            test_index += 1
        categories = fetch_categories_quality()
        ts_title = next((cat.get('exam_cat_name', f'TS {ts_id}') for cat in categories if int(cat.get('exam_cat_id', 0)) == ts_id), 'Unknown')
        packages = fetch_packages_quality(ts_id)
        sub_name = next((pkg.get('sub_pack_title', f'Sub {sub_id}') for pkg in packages if int(pkg.get('sub_pack_id', 0)) == sub_id), 'Unknown')
    else:
        test_titles = fetch_test_titles(api_url, ts_id, sub_id)
        test_list = []
        test_index = 0
        for test in test_titles:
            title = test.get('title', '')
            time = test.get('time', '')
            marks = test.get('marks', '')
            hindi_url = test.get('test_questions_url', '').replace('\\/', '/') if test.get('test_questions_url') else ''
            english_url = test.get('test_questions_url_2', '').replace('\\/', '/') if test.get('test_questions_url_2') else ''
            
            if hindi_url:
                test_list.append({'id': test_index, 'title': f"{test_index + 1} - Hindi - {title}"})
                test_index += 1
            
            if english_url:
                test_list.append({'id': test_index, 'title': f"{test_index + 1} - English - {title}"})
                test_index += 1
        test_series_list = fetch_test_series(api_url)
        ts_title = next((ts.get('title', f'TS {ts_id}') for ts in test_series_list if str(ts.get('id', '')) == str(ts_id)), 'Unknown')
        subjects_list = fetch_subjects(api_url, ts_id)
        sub_name = next((sub.get('subject_name', f'Sub {sub_id}') for sub in subjects_list if str(sub.get('subjectid', '')) == str(sub_id)), 'Unknown')
    response = make_response(render_template('list.html', items=test_list, title=f"Tests for {sub_name} in {ts_title}", channel_link=CHANNEL_LINK))
    response.headers['Content-Type'] = 'text/html; charset=utf-8'
    return response

@app.route('/generate/<site_name>/<int:ts_id>/<string:sub_id_str>/<int:test_id>')
def generate_quiz(site_name, ts_id, sub_id_str, test_id):
    resolved = resolve_site_name(site_name)
    if not resolved:
        # Return error page instead of abort
        error_html = """
        <!DOCTYPE html>
        <html>
        <head><meta charset="UTF-8"><title>Error Loading Quiz</title></head>
        <body style="font-family:Arial;text-align:center;padding:50px;">
            <h1>Error Loading Quiz</h1>
            <p>Please try again later or <button onclick="location.reload()">refresh</button> the page.</p>
            <script>
                alert('Please try again later');
            </script>
        </body>
        </html>
        """
        return error_html, 500, {'Content-Type': 'text/html; charset=utf-8'}
    site_name = resolved
    try:
        sub_id = int(sub_id_str)
    except ValueError:
        # Return error page
        error_html = """
        <!DOCTYPE html>
        <html>
        <head><meta charset="UTF-8"><title>Error Loading Quiz</title></head>
        <body style="font-family:Arial;text-align:center;padding:50px;">
            <h1>Error Loading Quiz</h1>
            <p>Please try again later or <button onclick="location.reload()">refresh</button> the page.</p>
            <script>
                alert('Please try again later');
            </script>
        </body>
        </html>
        """
        return error_html, 500, {'Content-Type': 'text/html; charset=utf-8'}
    api_url = sites[site_name]['api_url']
    base_url = sites[site_name]['base_url']
    session.headers.update({
        'Origin': base_url.rstrip('/'),
        'Referer': base_url,
    })
    if site_name == 'Quality Education':
        tests_data = fetch_tests_quality(sub_id)
        all_tests = tests_data['free_exams'] + tests_data['mock_exams']
        if test_id >= len(all_tests):
            error_html = """
            <!DOCTYPE html>
            <html>
            <head><meta charset="UTF-8"><title>Error Loading Quiz</title></head>
            <body style="font-family:Arial;text-align:center;padding:50px;">
                <h1>Error Loading Quiz</h1>
                <p>Please try again later or <button onclick="location.reload()">refresh</button> the page.</p>
                <script>
                    alert('Please try again later');
                </script>
            </body>
            </html>
            """
            return error_html, 500, {'Content-Type': 'text/html; charset=utf-8'}
        selected_test = all_tests[test_id]
        test_id_val = selected_test['test_id']
        # Fetch questions
        data = {"user_id": QUALITY_DEFAULT_USER_ID, "examId": str(test_id_val)}
        response = make_post_request_quality(QUALITY_TEST_QUES_URL, data)
        if not response:
            error_html = """
            <!DOCTYPE html>
            <html>
            <head><meta charset="UTF-8"><title>Error Loading Quiz</title></head>
            <body style="font-family:Arial;text-align:center;padding:50px;">
                <h1>Error Loading Quiz</h1>
                <p>Please try again later or <button onclick="location.reload()">refresh</button> the page.</p>
                <script>
                    alert('Please try again later');
                </script>
            </body>
            </html>
            """
            return error_html, 500, {'Content-Type': 'text/html; charset=utf-8'}
        # Format
        formatted = format_for_api_quality(response, selected_test)
        title = selected_test.get('test_title', 'Quiz')
        test_time = int(selected_test.get('test_duration', 60))
        full_title = f"{title} - Hindi"
        quiz_data = {
            "test_title": full_title,
            "test_time": test_time,
            "questions": formatted['questions']
        }
        # Generate HTML locally
        if not formatted['questions']:
            error_html = """
            <!DOCTYPE html>
            <html>
            <head><meta charset="UTF-8"><title>Error Loading Quiz</title></head>
            <body style="font-family:Arial;text-align:center;padding:50px;">
                <h1>Error Loading Quiz</h1>
                <p>No questions found for this test.</p>
            </body>
            </html>
            """
            return error_html, 500, {'Content-Type': 'text/html; charset=utf-8'}
        html_content = generate_quiz_html(full_title, test_time, formatted['questions'])
        # Get names for filename
        categories = fetch_categories_quality()
        category_name = next((cat.get('exam_cat_name', f'TS {ts_id}') for cat in categories if int(cat.get('exam_cat_id', 0)) == ts_id), 'Unknown')
        packages = fetch_packages_quality(ts_id)
        package_name = next((pkg.get('sub_pack_title', f'Sub {sub_id}') for pkg in packages if int(pkg.get('sub_pack_id', 0)) == sub_id), 'Unknown')
        path_parts = [site_name, category_name, package_name, title]
    else:
        test_titles = fetch_test_titles(api_url, ts_id, sub_id)
        current_index = 0
        selected_test = None
        selected_language = None
        selected_formatted = None
        for test in test_titles:
            time_str = test.get('time', '60')
            marks_str = test.get('marks', '')
            title = test.get('title', '')
            hindi_url = test.get('test_questions_url', '').replace('\\/', '/') if test.get('test_questions_url') else ''
            english_url = test.get('test_questions_url_2', '').replace('\\/', '/') if test.get('test_questions_url_2') else ''
            
            if hindi_url:
                if current_index == test_id:
                    selected_test = test
                    selected_language = 'hindi'
                    selected_formatted = f"(hindi)({time_str})({marks_str})({title}):{hindi_url}"
                    break
                current_index += 1
            
            if english_url:
                if current_index == test_id:
                    selected_test = test
                    selected_language = 'english'
                    selected_formatted = f"(english)({time_str})({marks_str})({title}):{english_url}"
                    break
                current_index += 1
        
        if not selected_test or not selected_formatted:
            # Return error page
            error_html = """
            <!DOCTYPE html>
            <html>
            <head><meta charset="UTF-8"><title>Error Loading Quiz</title></head>
            <body style="font-family:Arial;text-align:center;padding:50px;">
                <h1>Error Loading Quiz</h1>
                <p>Please try again later or <button onclick="location.reload()">refresh</button> the page.</p>
                <script>
                    alert('Please try again later');
                </script>
            </body>
            </html>
            """
            return error_html, 500, {'Content-Type': 'text/html; charset=utf-8'}
        
        parts = selected_formatted.rsplit('):', 1)
        url = parts[1]
        prefix = parts[0]
        prefix_parts = [p.strip('(') for p in prefix.split(')(')]
        language = prefix_parts[0]
        time_str = prefix_parts[1]
        title = prefix_parts[3].rstrip(')')
        test_time = int(time_str) if time_str.isdigit() else 60
        
        html_content, num_questions, full_title = fetch_and_generate_html(url, language, title, test_time)
        if not html_content:
            # Return error page
            error_html = """
            <!DOCTYPE html>
            <html>
            <head><meta charset="UTF-8"><title>Error Loading Quiz</title></head>
            <body style="font-family:Arial;text-align:center;padding:50px;">
                <h1>Error Loading Quiz</h1>
                <p>Please try again later or <button onclick="location.reload()">refresh</button> the page.</p>
                <script>
                    alert('Please try again later');
                </script>
            </body>
            </html>
            """
            return error_html, 500, {'Content-Type': 'text/html; charset=utf-8'}
        # Get names for filename
        test_series_list = fetch_test_series(api_url)
        ts_title = next((ts.get('title', f'TS {ts_id}') for ts in test_series_list if str(ts.get('id', '')) == str(ts_id)), 'Unknown')
        subjects_list = fetch_subjects(api_url, ts_id)
        sub_name = next((sub.get('subject_name', f'Sub {sub_id}') for sub in subjects_list if str(sub.get('subjectid', '')) == str(sub_id)), 'Unknown')
        path_parts = [site_name, ts_title, sub_name, title]
    
    cleaned_parts = [clean_filename_part(p) for p in path_parts if p]
    clean_file_name = ''.join([f"({cleaned})" for cleaned in cleaned_parts]) + '.html'
    
    # Directly return the generated HTML (no encoding / wrapper)
    response = make_response(html_content)
    response.headers['Content-Type'] = 'text/html; charset=utf-8'
    response.headers['Content-Disposition'] = make_disposition(clean_file_name)
    return response

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
