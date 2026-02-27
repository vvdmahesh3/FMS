import re
import os

filepath = r"m:\mahesh\PROJECTS\Faculty_Management_System(FMS)\FMS\app\static\css\style.css"

with open(filepath, "r", encoding="utf-8") as f:
    css = f.read()

# Remove old section dividers / large comments but keep inline / small comments if possible
# It's safer to remove all /* ===== ... ===== */ or /* =============== ... =============== */
css = re.sub(r'/\*[=\sA-Za-z0-9_-]+\*/', '', css)

# Extract rules: matches @keyframes {...}, @media {...}, and regular selector { ... }
# Regex strategy: Match everything before '{', then match nested brackets for media queries/keyframes
# A simple brace matcher in python:
def extract_blocks(text):
    blocks = []
    # Removing all extra whitespace at the start
    text = text.lstrip()
    while text:
        # Find the first '{'
        brace_idx = text.find('{')
        if brace_idx == -1:
            break
        selector = text[:brace_idx].strip()
        
        # Find matching closing brace
        brace_count = 0
        end_idx = -1
        for i in range(brace_idx, len(text)):
            if text[i] == '{':
                brace_count += 1
            elif text[i] == '}':
                brace_count -= 1
                if brace_count == 0:
                    end_idx = i
                    break
        
        if end_idx != -1:
            body = text[brace_idx:end_idx+1]
            blocks.append((selector, body))
            text = text[end_idx+1:].lstrip()
        else:
            break # Malformed CSS
    return blocks

blocks = extract_blocks(css)

# Define categories
categories = {
    "1. ROOT VARIABLES & BASE": [],
    "2. ENTRY & ROLE SELECTION (HOME PAGE)": [],
    "3. SHARED AUTHENTICATION SETTINGS": [],
    "4. STUDENT UI & PORTAL": [],
    "5. FACULTY UI & UPLOAD DASHBOARD": [],
    "6. HOD TERMINAL & GATEWAY": [],
    "7. MODALS & FORMS UTILITIES": [],
    "8. ANIMATIONS & BACKGROUNDS": [],
    "9. ALERTS & FLASH MESSAGES": [],
    "10. LEGACY OR MISCELLANEOUS": []
}

def categorize(selector, body):
    lower_sel = selector.lower()
    lower_body = body.lower()
    
    # 1. ROOT & BASE
    if lower_sel in [':root', '*', 'body']:
        return "1. ROOT VARIABLES & BASE"
    
    # 8. ANIMATIONS & BACKGROUNDS
    if lower_sel.startswith('@keyframes') or '.bg-blobs' in lower_sel or '.blob' in lower_sel or '.gradient-layer' in lower_sel:
        return "8. ANIMATIONS & BACKGROUNDS"
        
    # 9. ALERTS & FLASH MESSAGES
    if 'flash' in lower_sel or '.warning-box' in lower_sel:
        return "9. ALERTS & FLASH MESSAGES"
        
    # 2. ENTRY & ROLE SELECTION (role-..., system-...)
    if ('role' in lower_sel and not 'role-badge' in lower_sel) or '.system-title' in lower_sel or '.system-subtitle' in lower_sel or '.system-badge' in lower_sel or '.system-footer' in lower_sel or '.entry-container' in lower_sel:
        return "2. ENTRY & ROLE SELECTION (HOME PAGE)"
        
    # 4. STUDENT UI
    if 'student' in lower_sel:
        return "4. STUDENT UI & PORTAL"
        
    # 5. FACULTY UI & UPLOAD DASHBOARD
    if 'faculty' in lower_sel or 'gateway' in lower_sel or 'upload' in lower_sel or 'console' in lower_sel or 'option' in lower_sel or '.hover-glow' in lower_sel:
        return "5. FACULTY UI & UPLOAD DASHBOARD"
        
    # 6. HOD TERMINAL
    if 'hod' in lower_sel or '.pulse-dot' in lower_sel or '.security-' in lower_sel:
        return "6. HOD TERMINAL & GATEWAY"
        
    # 7. MODALS & FORMS UTILITIES
    if 'modal' in lower_sel or 'form-' in lower_sel or '.hidden' in lower_sel or '.code-box' in lower_sel or '.copy-status' in lower_sel or '.floating-' in lower_sel or '.focus-line' in lower_sel or 'btn' in lower_sel or '.highlight-link' in lower_sel or '.register-' in lower_sel or '.full-span' in lower_sel or 'focus-underline' in lower_sel:
        return "7. MODALS & FORMS UTILITIES"
        
    # 3. SHARED AUTHENTICATION
    if 'auth-' in lower_sel or 'login-' in lower_sel or '.visual-badge' in lower_sel or '.visual-footer' in lower_sel or '.top-bar' in lower_sel or '.back-link' in lower_sel or '.system-status' in lower_sel or '.welcome-text' in lower_sel or '.sub-text' in lower_sel or '.input-group' in lower_sel or '.role-badge' in lower_sel:
        return "3. SHARED AUTHENTICATION SETTINGS"
        
    return "10. LEGACY OR MISCELLANEOUS"

# If @media query, we should ideally keep the blocks inside, but since we parsed the entire @media block as a single entity, we can just categorize it entirely based on its content, OR we just put all media queries in responsive section!
# Actually, the user's @media blocks have selectors inside them. Let's group all @media at the end or keep them in the category of their content.
for sel, body in blocks:
    if sel.startswith('@media'):
        # Just look at the selectors inside the media query to guess the best place
        cat = categorize(body, body)
    else:
        cat = categorize(sel, body)
    categories[cat].append((sel, body))

# Re-assemble
output = []
for cat in sorted(categories.keys()):
    if categories[cat]:
        output.append("\n" + "/* " + "="*54)
        output.append(f"   {cat}")
        output.append("="*54 + " */\n")
        
        for sel, body in categories[cat]:
            output.append(f"{sel} {body}\n")

with open(filepath, "w", encoding="utf-8") as f:
    f.write("\n".join(output))

print("CSS Reorganization Complete!")
