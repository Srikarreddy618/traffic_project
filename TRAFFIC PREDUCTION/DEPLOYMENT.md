# How to Deploy Traffic Prediction AI to Render

This project is now fully configured for a production deployment. The easiest and most generous free tier currently available is **Render.com**.

Follow these exact steps to get your app live on the internet:

## Step 1: Push your Code to GitHub
Render pulls code directly from your GitHub repository.
1. Create a new repository on [GitHub](https://github.com/).
2. Open your terminal in this project folder (`TRAFFIC PREDUCTION`) and run:
   ```bash
   git init
   git add .
   git commit -m "Initial commit for deployment"
   git branch -M main
   git remote add origin <YOUR_GITHUB_REPO_URL>
   git push -u origin main
   ```

## Step 2: Create a Web Service on Render
1. Go to [Render.com](https://render.com/) and create a free account.
2. Click **New +** and select **Web Service**.
3. Connect your GitHub account and select your newly pushed repository.
4. Fill in the following settings:
   * **Name:** traffic-prediction-ai (or whatever you prefer)
   * **Region:** Choose the one closest to your location
   * **Branch:** `main`
   * **Runtime:** `Python 3`
   * **Build Command:** `pip install -r requirements.txt`
   * **Start Command:** `gunicorn app:app` (I have already configured the `Procfile` for this, so Render might auto-detect it!)
   * **Instance Type:** Select the **Free** tier.

## Step 3: Wait for the Build
Click **Create Web Service**. Render will now automatically clone your repository, install the dependencies from `requirements.txt`, and start your application using Gunicorn.

This process usually takes about 2 to 4 minutes. You can watch the deployment logs on the screen.

## Step 4: Access your Live App!
Once the logs say "Your service is live 🎉", you can click on the `https://something-123.onrender.com` link at the top left of the dashboard to open your live traffic prediction app!

---

*Note: On the free tier, Render spins down your app if it doesn't receive traffic for 15 minutes. The very first request after it spins down might take 30-60 seconds to load, but subsequent requests will be lightning fast.*
