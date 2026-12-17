# Online Food Ordering System — Monolithic Flask Activity

This is a runnable classroom project based on the uploaded **From Monolith to Microservices – Online Food Ordering System** slides. It combines all eight business features in **one Flask application and one deployment unit**.

## Features included

1. User Management — register a user.
2. Restaurant Management — browse seeded restaurants.
3. Menu Management — view food items and prices.
4. Shopping Cart — add items, update quantities, remove items.
5. Order Management — place an order and receive an order ID.
6. Payment Management — mark payment as paid using a clearly labelled demo simulation (no real payment gateway).
7. Order Tracking — update order status in the classroom simulation.
8. Delivery Management — assign a demo delivery partner when an order is out for delivery/delivered.

The application uses Flask, HTML templates, CSS and a single SQLite database file. The database is created automatically on first run.

## Requirements

- Python 3.10 or newer
- Git
- A GitHub account
- Internet connection only for installing Flask / using GitHub

## Part A — Run the application on your computer

### 1. Extract the ZIP file

Extract `food_ordering_monolith.zip`. Open the extracted `food_ordering_monolith` folder in VS Code.

### 2. Open the terminal in the project folder

In VS Code select **Terminal → New Terminal**. Confirm that the terminal is inside the folder containing `app.py` and `requirements.txt`.

### 3. Create a virtual environment

**Windows PowerShell:**
```powershell
py -m venv venv
.\venv\Scripts\Activate.ps1
```
If PowerShell blocks activation, run this once in that terminal:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Windows Command Prompt:**
```bat
py -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 4. Install the required package
```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 5. Start the monolithic application
```bash
python app.py
```
You should see Flask report that it is running at `http://127.0.0.1:5000`.

### 6. Open it in your browser

Visit: **http://127.0.0.1:5000**

Keep the terminal open while using the application. Press `Ctrl + C` in the terminal to stop it.

## Part B — Test all eight features

1. **User Management:** Select Register and enter a name and email.
2. **Restaurant Management:** Return to Home and open a restaurant.
3. **Menu Management:** View the menu and prices.
4. **Shopping Cart:** Click Add to Cart for one or more food items. Open Cart, change quantities and click Update Cart.
5. **Order Management:** Click Place Order. The system creates an order ID.
6. **Payment Management:** Open the order and click Mark Demo Payment as Paid. This is a simulation only; it does not collect payment.
7. **Order Tracking:** Choose Preparing, Out for delivery or Delivered and update the status.
8. **Delivery Management:** When the order is Out for delivery or Delivered, the demo delivery partner is shown as `Demo Partner`.

Use **My Orders** to revisit orders. The SQLite database persists records between application restarts.

## Part C — Upload the project to GitHub

### 1. Create a GitHub repository

1. Sign in at https://github.com.
2. Click the **+** icon → **New repository**.
3. Repository name: `food-ordering-monolith`
4. Choose **Public** (or Private if your instructor requests it).
5. Do not select Add a README, .gitignore or license because these are already in this project.
6. Click **Create repository**. Keep the repository page open.

### 2. Configure Git (only if this is your first use of Git on this computer)

Replace the sample values with your GitHub account details:
```bash
git config --global user.name "Your Name"
git config --global user.email "your-email@example.com"
```

### 3. Initialize Git and commit the source code

Run these commands in the VS Code terminal, from the folder containing `app.py`:
```bash
git init
git add .
git status
git commit -m "Add monolithic food ordering application"
```

Check `git status`: `venv/` and `food_ordering.db` should not be staged because `.gitignore` excludes them.

### 4. Connect the local project to GitHub

Copy the HTTPS repository URL from the GitHub page. It will look like:
`https://github.com/YOUR-USERNAME/food-ordering-monolith.git`

Run (replace the URL with your own):
```bash
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/food-ordering-monolith.git
git push -u origin main
```

If Git says `remote origin already exists`, use:
```bash
git remote set-url origin https://github.com/YOUR-USERNAME/food-ordering-monolith.git
git push -u origin main
```

GitHub may open a browser sign-in window. Complete authentication there. GitHub does not accept your normal account password for Git HTTPS authentication; use the browser sign-in flow or a Personal Access Token if prompted.

### 5. Verify the upload

Refresh the GitHub repository page. Confirm that you can see:
- `app.py`
- `templates/`
- `static/`
- `requirements.txt`
- `README.md`
- `.gitignore`

Do not upload your `venv/` folder or generated `food_ordering.db` file.

## Part D — Demonstrate that the GitHub copy runs

To verify the repository independently:
1. Open your GitHub repository.
2. Select **Code → HTTPS → Copy URL**.
3. In a different folder, run:
```bash
git clone https://github.com/YOUR-USERNAME/food-ordering-monolith.git
cd food-ordering-monolith
python -m venv venv
```
4. Activate the environment using the instructions in Part A.
5. Run:
```bash
pip install -r requirements.txt
python app.py
```
6. Visit `http://127.0.0.1:5000`.

## Troubleshooting

| Problem | What to do |
|---|---|
| `python` is not recognized on Windows | Try `py app.py`; install Python and enable “Add Python to PATH” if needed. |
| `No module named flask` | Activate the virtual environment, then run `pip install -r requirements.txt`. |
| Port 5000 is already in use | Stop the other Flask app, or change `port=5000` at the bottom of `app.py` to `port=5001`. |
| Browser says site cannot be reached | Ensure `python app.py` is still running and use `http://127.0.0.1:5000`. |
| Git asks for a password and rejects it | Complete GitHub browser authentication or use a Personal Access Token; do not use the account password. |
| `src refspec main does not match any` | Ensure you completed `git add .` and `git commit` before pushing. |
| `remote origin already exists` | Use `git remote set-url origin YOUR-REPOSITORY-URL`. |

## Why is this a monolith?

All eight business capabilities are implemented inside one Flask application (`app.py`), use one application database (`food_ordering.db`), and start with one command (`python app.py`). The templates and CSS are separated into folders for organization, but this does **not** make it microservices. The application is still one integrated deployment unit.

## Classroom evidence to submit

- GitHub repository URL
- Screenshot of the application home page running in the browser
- Screenshot showing a placed order and its order ID
- Screenshot of the GitHub repository showing the uploaded source files
- A short note explaining why this application is monolithic
