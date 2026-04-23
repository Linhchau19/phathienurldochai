import pandas as pd
import random
import string
import os

print("Generating Big Data Synthesized URL Dataset...")

# --- 1. LEGITIMATE URLS (Label 0) ---
# Professional websites, big corps, typical developer platforms
legit_domains = [
    "google.com", "facebook.com", "github.com", "linkedin.com", "amazon.com",
    "microsoft.com", "apple.com", "netflix.com", "twitter.com", "reddit.com",
    "vercel.app", "herokuapp.com", "onrender.com", "github.io", "netlify.app",
    "stackoverflow.com", "medium.com", "youtube.com", "wikipedia.org", "yahoo.com"
]

legit_paths = [
    "", "/", "/login", "/dashboard", "/user/profile", "/about_us", "/contact",
    "/api/v1/status", "/docs/installation", "/search?q=machine+learning"
]

legit_urls = []
# Generate 5,000 normal urls
for _ in range(5000):
    domain = random.choice(legit_domains)
    # 20% chance of adding a legitimate subdomain
    if random.random() < 0.2:
        sub = ''.join(random.choices(string.ascii_lowercase, k=random.randint(3, 8)))
        domain = f"{sub}.{domain}"
    # 10% chance of a single hyphen in sub/domain (normal)
    if random.random() < 0.1:
        sub = "my-app"
        domain = f"{sub}.{domain}"
        
    path = random.choice(legit_paths)
    protocol = random.choice(["https://", "http://"])
    # 95% of legit uses https today
    if random.random() < 0.95: protocol = "https://"
    legit_urls.append((f"{protocol}{domain}{path}", 0))

# --- 2. PHISHING / MALICIOUS URLS (Label 1) ---
phishing_keywords = ["login", "secure", "verify", "update", "account", "auth", "banking", "wallet", "free-gift"]
free_hosts = ["vercel.app", "herokuapp.com", "000webhostapp.com", "ngrok.io", "repl.co"]

phishing_urls = []
# Generate 5,000 phishing urls
for _ in range(5000):
    protocol = "https://" if random.random() < 0.6 else "http://" # Phishing uses HTTPS often via free hosts
    
    pattern = random.randint(1, 4)
    if pattern == 1:
        # Pattern 1: High entropy gibberish domain (Free host abuse)
        gibberish = ''.join(random.choices(string.ascii_lowercase + string.digits, k=random.randint(15, 30)))
        domain = f"{gibberish}.{random.choice(free_hosts)}"
        path = "/login"
    elif pattern == 2:
        # Pattern 2: Hyphen stuffing
        words = random.choices(["paypal", "secure", "login", "account", "update", "verify"], k=4)
        domain = "-".join(words) + ".com"
        path = "/"
    elif pattern == 3:
        # Pattern 3: IP Address instead of domain
        domain = f"{random.randint(10,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"
        path = f"/{random.choice(phishing_keywords)}"
    else:
        # Pattern 4: Nested subdomains mimicking real sites
        domain = f"login.yahoo.com.secure-auth-{random.randint(100,999)}.xyz"
        path = "/verify"
        
    phishing_urls.append((f"{protocol}{domain}{path}", 1))

# Combine and shuffle
all_urls = legit_urls + phishing_urls
random.shuffle(all_urls)

df = pd.DataFrame(all_urls, columns=["url", "label"])
df.to_csv("url_data.csv", index=False)
print(f"Dataset generated successfully: {len(df)} URLs saved to url_data.csv")

# We must delete the old models so detect_url.py is forced to re-train the ML with the new dataset!
import shutil
if os.path.exists("models"):
    shutil.rmtree("models")
    print("Removed old models directory. The system will retrain automatically on next run.")
