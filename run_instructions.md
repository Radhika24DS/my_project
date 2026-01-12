# How to Run the Heatwave System

I have set up everything for you. Here is the simple way to run the project.

## Option 1: The One-Click Way (Recommended)
1.  Go to the folder `heatwave_prediction_india`.
2.  Double-click the file named **`start_app.bat`**.
3.  Two black terminal windows will open (one for the backend, one for the frontend). **Keep them open.**
4.  Open your browser and search for: **`http://localhost:3000`**

---

## Option 2: The Manual Way (If you prefer terminals)

If the script doesn't work, type these commands in your VS Code terminal:

**Step 1: Start the Backend**
```powershell
# Activate the environment and run the app
..\.venv_new\Scripts\activate
python backend/app.py
```

**Step 2: Start the Frontend**
Open a *new* terminal (click `+` icon) and run:
```powershell
cd frontend
python -m http.server 3000
```

**Step 3: Open in Browser**
Go to: `http://localhost:3000`
