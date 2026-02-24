# QuickTalk Deployment Guide

## Prerequisites
- GitHub account
- Railway account (linked to GitHub)

---

## Step 1: Push Code to GitHub

### If you don't have Git installed:
1. Download Git from https://git-scm.com
2. Install it with default settings

### Push your code:
```
bash
# Open terminal/command prompt in quicktalk folder
cd c:/Users/hp/Documents/quick

# Initialize git (if not already done)
git init

# Configure git (replace with your info)
git config --global user.name "Your Name"
git config --global user.email "your@email.com"

# Add all files
git add .

# Commit
git commit -m "QuickTalk Chat App with Video Call"

# Go to GitHub.com and create a new repository named "quicktalk"
# Then run these commands:

git remote add origin https://github.com/YOUR_USERNAME/quicktalk.git
git push -u origin main
```

---

## Step 2: Deploy to Railway

1. Go to https://railway.app
2. Click **"Login with GitHub"**
3. Click **"New Project"**
4. Select **"Deploy from GitHub repo"**
5. Choose your **"quicktalk"** repository
6. Click **"Deploy Now"**

Wait 2-3 minutes for deployment!

---

## Step 3: Get Your URL

After deployment, Railway will give you a URL like:
```
https://quicktalk-production-abc123.railway.app
```

---

## Step 4: Chat with Your Friend

1. Share the URL with your friend
2. Both of you register at that URL
3. Start chatting!

---

## Troubleshooting

### Video Call Not Working?
- Make sure you're using HTTPS
- Allow camera/microphone permissions in browser

### Database Issues?
- Railway provides free SQLite database
- Data persists until you delete the project

### Need Help?
- Railway docs: https://docs.railway.app
- Check Railway dashboard for logs
