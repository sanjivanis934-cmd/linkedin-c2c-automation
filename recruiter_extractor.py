
import re

def extract_recruiter_name(post_text):

    patterns = [
       
        r"\bI'm\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})",

        
        r"\bMy name is\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})",

        
        r"\bThis is\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+){0,2})",

        
        r"(?m)^\s*([A-Z][A-Za-z.'-]+(?:\s+[A-Z][A-Za-z.'-]+){0,2})\s*•"
    ]

    for pattern in patterns:
        match = re.search(pattern, post_text)

        if match:
            name = match.group(1).strip()

            if name.lower() not in ["feed post"]:
                return name

    return "Not Found"