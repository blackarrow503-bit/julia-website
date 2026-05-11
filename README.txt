# ⚡ Play Juwa — Complete Setup Guide
# ====================================
# A step-by-step guide for complete beginners

## WHAT YOU'LL NEED
- A computer (Windows, Mac, or Linux)
- Internet connection
- About 15 minutes

---

## STEP 1 — Install Python
1. Go to https://www.python.org/downloads/
2. Click the big yellow "Download Python" button
3. Run the installer
4. ✅ IMPORTANT: Check the box that says "Add Python to PATH"
5. Click "Install Now"
6. Verify by opening Terminal (Mac/Linux) or Command Prompt (Windows) and typing:
     python --version
   You should see something like: Python 3.12.0

---

## STEP 2 — Download Your Project Files
Put all these files in one folder on your computer, e.g.:
   C:\Users\YourName\juwa_site\    (Windows)
   /Users/yourname/juwa_site/      (Mac)

Your folder structure should look like:
   juwa_site/
   ├── app.py
   ├── requirements.txt
   ├── README.txt
   └── templates/
       ├── base.html
       ├── home.html
       ├── login.html
       ├── signup.html
       ├── dashboard.html
       ├── deposit.html
       ├── withdraw.html
       ├── promotions.html
       ├── contact.html
       └── admin.html

---

## STEP 3 — Open Terminal / Command Prompt
- Windows: Press Win+R, type "cmd", press Enter
- Mac: Press Cmd+Space, type "terminal", press Enter
- Linux: Ctrl+Alt+T

Navigate to your project folder:
   cd C:\Users\YourName\juwa_site     (Windows)
   cd /Users/yourname/juwa_site       (Mac/Linux)

---

## STEP 4 — Install Dependencies
Run this command (copy and paste it):
   pip install flask flask-sqlalchemy werkzeug

Wait for it to finish. You'll see "Successfully installed" messages.

---

## STEP 5 — Run the Website
In the same terminal, run:
   python app.py

You should see:
   * Running on http://127.0.0.1:5000
   * Debug mode: on

---

## STEP 6 — Open in Browser
Open your web browser (Chrome, Firefox, etc.) and go to:
   http://localhost:5000

Your website is running! 🎉

---

## DEFAULT ADMIN LOGIN
   Username: admin
   Password: admin123

⚠️  CHANGE THIS PASSWORD IMMEDIATELY after logging in!

To access the admin panel, go to:
   http://localhost:5000/admin

---

## WHAT YOU CAN DO IN THE ADMIN PANEL
✅ View and approve/reject deposit requests
✅ View and approve/reject withdrawal requests
✅ Add/manage games (name, image, description)
✅ Add/manage promotions and bonuses
✅ View all users and ban/unban them
✅ See your live statistics dashboard

---

## HOW TO CHANGE THE SECRET KEY (IMPORTANT FOR SECURITY)
Open app.py and find this line:
   app.secret_key = 'change-this-to-a-random-secret-key-in-production'

Change it to something random, e.g.:
   app.secret_key = 'xK9#mP2$vQ7@nL5&wR8!jH3'

---

## MAKING IT LIVE ON THE INTERNET
To put your site on the internet so others can access it:

Option A — Free (PythonAnywhere):
1. Go to https://www.pythonanywhere.com
2. Create a free account
3. Upload your files
4. Follow their Flask deployment guide

Option B — Cheap VPS ($5/month):
1. Get a server at https://digitalocean.com or https://vultr.com
2. Upload your files
3. Use Gunicorn + Nginx to serve Flask

---

## COMMON ERRORS & FIXES

Error: "python not found"
→ Reinstall Python and make sure to check "Add to PATH"

Error: "No module named flask"
→ Run: pip install flask flask-sqlalchemy werkzeug

Error: "Address already in use"
→ Change port in app.py: app.run(port=5001)

Error: "Permission denied"
→ On Mac/Linux, try: python3 app.py

---

## CUSTOMIZING YOUR SITE

To change the site name:
→ Find "PLAY JUWA" in base.html and app.py and replace it

To add a new game:
→ Log in as admin, go to /admin, click Games tab

To change colors:
→ Open base.html, find the :root { } section and change --gold, --bg, etc.

To add your payment details (CashApp tag, Chime link, etc.):
→ Edit contact.html and deposit.html

---

Questions? Just ask Claude for help anytime!
