import decimal
import re
from tkinter import messagebox

import mysql.connector
from PIL import Image
from customtkinter import *

print("""
Stock Screener

This Python program is a part of a stock market management system. It provides functionality for users to register,
log in, view their wallet balance, buy and sell shares of different companies, and manage their portfolio.
The program uses a graphical user interface (GUI) created using the 'customtkinter' library and displays images
using the Python Imaging Library (PIL). It also interacts with a MySQL database for user registration, login,
and managing user wallets and shares.

The main functionality of the program includes:
- User registration with details like full name, PAN card, Aadhar number, phone number, and initial balance.
- User login with phone number and password authentication.
- Display of the user's wallet balance.
- Buying and selling shares of different companies, where stock prices are fetched from a database.
- Managing the user's portfolio, displaying the number of shares owned for each company.

The code is organized into functions that handle various tasks, such as connecting to the database, checking user
credentials, adding money to the wallet, buying and selling shares, and updating the user's portfolio.
The GUI is built using the 'customtkinter' library, allowing for user-friendly interaction.\n\n""")

print("""
Author: Shelton Agera, Rashmith Anchan
USN No.: 4S022CB044, 4S022CB032
Date: 17-12-2024
Subject: DBMS
Database: MySQL
""")

print(r"""
   _____           _                    _____ _             _           _ 
  / ____|         | |                  / ____| |           | |         | |
 | (___  _   _ ___| |_ ___ _ __ ___   | (___ | |_ __ _ _ __| |_ ___  __| |
  \___ \| | | / __| __/ _ \ '_ ` _ \   \___ \| __/ _` | '__| __/ _ \/ _` |
  ____) | |_| \__ \ ||  __/ | | | | |  ____) | || (_| | |  | ||  __/ (_| |
 |_____/ \__, |___/\__\___|_| |_| |_| |_____/ \__\__,_|_|   \__\___|\__,_|
          __/ |                                                           
         |___/                                                            
""")

app = CTk()
#app.geometry("2000x800")
app.after(0, lambda: app.state('zoomed'))
set_appearance_mode("dark")
set_default_color_theme("blue")
app.title("DBMS")
frame = CTkFrame(master=app)
img_label = CTkLabel(master=app)
wallet_frame = CTkFrame(master=app)
port = CTkFrame(master=app)
stock_frame = CTkFrame(master=app)

# Add these lines after creating the app
app.grid_rowconfigure(0, weight=1)  # This makes the row expandable
app.grid_columnconfigure(0, weight=1)  # This makes the column expandable
app.grid_columnconfigure(1, weight=1)  # If you have two columns


def connect_to_database():
    try:
        with open("database_credentials.txt", "r") as file:
            lines = file.readlines()

        credentials = {}
        for line in lines:
            key, value = line.strip().split(": ")
            credentials[key] = value

        return mysql.connector.connect(
            host=credentials["Host"],
            user=credentials["User"],
            password=credentials["Password"],
            database=credentials["Database"]
        )

    except FileNotFoundError:
        print("Database credentials file not found.")
        sys.exit()
    except Exception as e:
        print(f"Failed to connect to the database: {str(e)}")
        sys.exit()


connection = connect_to_database()
cursor = connection.cursor()



def get_wallet_balance(user_id):
   
    cursor.execute(f"SELECT balance FROM wallets WHERE user_id = {user_id}")
    result = cursor.fetchone()
    if result:
        return result[0]
    else:
        return None


def update_wallet_balance(user_id, new_balance):
    
    sql = "UPDATE wallets SET balance = %s WHERE user_id = %s"
    val = (new_balance, user_id)

    # Clear any pending results
    cursor.fetchall()

    cursor.execute(sql, val)
    connection.commit()
    frame_count = 0
    frames_to_destroy = []

    for widget in app.winfo_children():
        if "frame" in widget.winfo_name():
            frames_to_destroy.append(widget)
            frame_count += 1
    for frame in frames_to_destroy:
        frame.destroy()
    logged_in(user_id)


def add_money_to_wallet(user_id, amount):
    
    current_balance = get_wallet_balance(user_id)
    if current_balance is not None:
        # Convert the amount to decimal
        try:
            amount_decimal = decimal.Decimal(amount)
        except decimal.InvalidOperation as e:
            messagebox.showerror("Error", "Please add a valid Number")
            amount_decimal = 0
        new_balance = current_balance + amount_decimal
        update_wallet_balance(user_id, new_balance)
    else:
        print("User wallet not found. Please check the user ID.")


def add(userid):
    
    new_bal = CTkInputDialog(text="Enter Amount To Add", title="Balance").get_input()
    if new_bal == None:
        return
    add_money_to_wallet(userid, new_bal)


def check_shares(user_id):
   
    sql = "SELECT c.company_name, s.shares_owned FROM shares s JOIN companies c ON s.company_id = c.company_id WHERE user_id = %s"
    val = (user_id,)
    cursor.execute(sql, val)
    results = cursor.fetchall()
    storage = {"Tata Motors": "TATA", "Infosys": "INFO", "Reliance Industries": "RELIANCE", "ICICI Bank": "ICICI",
               "HDFC Ltd": "HDFC"}

    if results:
        data = {}
        for company, shares in results:
            data[storage[company]] = shares
        return data
    else:
        return {}


def update_user_shares(user_id, company_id, new_share_count):
    
    sql = "UPDATE shares SET shares_owned = %s WHERE user_id = %s AND company_id = %s"
    val = (new_share_count, user_id, company_id)
    cursor.execute(sql, val)
    connection.commit()


def get_stock_price(company_id):
  
    sql = "SELECT stock_price FROM companies WHERE company_id = %s"
    val = (company_id,)
    cursor.execute(sql, val)
    result = cursor.fetchone()

    if result:
        return result[0]
    else:
        return 0.0


def add_shares_to_portfolio(user_id, company_id, shares):
    
    sql = "INSERT INTO shares (user_id, company_id, shares_owned) VALUES (%s, %s, %s)"
    val = (user_id, company_id, shares)
    cursor.execute(sql, val)
    connection.commit()


def get_user_shares(user_id, company_id):
    
    sql = "SELECT shares_owned FROM shares WHERE user_id = %s AND company_id = %s"
    val = (user_id, company_id)
    cursor.execute(sql, val)
    result = cursor.fetchone()
    if result:
        return result[0]
    else:
        return 0


def buy_shares(user_id, company):
   
    global wallet_frame
    global port
    global stock_frame
    ids = {"TATA": "1", "INFO": "2", "RELIANCE": "3", "ICICI": "4", "HDFC": "5"}
    company_id = ids[company]
    shares_to_buy = CTkInputDialog(text="Enter Number of Shares To Buy", title=company).get_input()
    if shares_to_buy:
        shares_to_buy = int(shares_to_buy)
    else:
        return

    stock_price = get_stock_price(company_id)
    purchase_amount = shares_to_buy * float(stock_price)
    wallet_balance = float(get_wallet_balance(user_id))

    current_shares = get_user_shares(user_id, company_id)

    if wallet_balance >= purchase_amount:
        new_balance = wallet_balance - purchase_amount
        update_wallet_balance(user_id, new_balance)

        if current_shares > 0:
            # The user already owns shares in this company; update the share count.
            new_shares = current_shares + shares_to_buy
            update_user_shares(user_id, company_id, new_shares)
        else:
            # The user does not own shares in this company; insert a new entry.
            add_shares_to_portfolio(user_id, company_id, shares_to_buy)

        messagebox.showinfo("Done", f"{company} Shares Bought Successfully")
        frame_count = 0
        frames_to_destroy = []

        for widget in app.winfo_children():
            if "frame" in widget.winfo_name():
                frames_to_destroy.append(widget)
                frame_count += 1
        # Then, destroy each of the identified frames
        for frame in frames_to_destroy:
            frame.destroy()

        logged_in(user_id)

    else:
        messagebox.showerror("Error", "Insufficient balance to make the purchase.")


def remove_shares_from_portfolio(user_id, company_id, shares):
    
    current_shares = get_user_shares(user_id, company_id)

    if current_shares >= shares:
        new_share_count = current_shares - shares
        update_user_shares(user_id, company_id, new_share_count)
    else:
        print("You do not have enough shares to make the sale.")


def sell_shares(user_id, company):
    
    global stock_frame
    global port
    global wallet_frame
    ids = {"TATA": "1", "INFO": "2", "RELIANCE": "3", "ICICI": "4", "HDFC": "5"}
    company_id = ids[company]
    shares_to_sell = CTkInputDialog(text="Enter Number of Shares To Sell", title=company).get_input()

    if shares_to_sell:
        shares_to_sell = int(shares_to_sell)
    else:
        return

    user_shares = int(get_user_shares(user_id, company_id))
    if user_shares >= shares_to_sell:
        stock_price = float(get_stock_price(company_id))
        sale_amount = shares_to_sell * stock_price
        wallet_balance = float(get_wallet_balance(user_id))
        new_balance = wallet_balance + sale_amount  # Update wallet balance with the sale amount
        update_wallet_balance(user_id, new_balance)  # Update the wallet balance in the database
        remove_shares_from_portfolio(user_id, company_id, shares_to_sell)
        messagebox.showinfo("Done", f"You have sold {shares_to_sell} shares of {company}.")
        frame_count = 0
        frames_to_destroy = []

        for widget in app.winfo_children():
            if "frame" in widget.winfo_name():
                frames_to_destroy.append(widget)
                frame_count += 1
        for frame in frames_to_destroy:
            frame.destroy()
        logged_in(user_id)
    else:
        messagebox.showerror("Error", "You do not have enough shares to make the sale.")


# def out():
    
#     global wallet_frame
#     global port
#     global stock_frame
#     global top
#     try:
#         top.destroy()
#     except:
#         pass

#     wallet_frame.destroy()
#     port.destroy()
#     stock_frame.destroy()

#     page1()
def out():
    global wallet_frame
    global port
    global stock_frame
    global top
    global frame
    global img_label

    try:
        top.destroy()
    except:
        pass

    # Destroy all frames completely
    wallet_frame.destroy()
    port.destroy()
    stock_frame.destroy()

    # Clear the main application grid
    for widget in app.winfo_children():
        widget.destroy()

    # Call page1() to reset to the initial login/signup page
    page1()

def view(user_id, company):
    """
    Display a detailed view of a specific stock in the main window.

    Args:
    user_id (int): The ID of the logged-in user
    company (str): The identifier of the company to view
    """
    global stock_frame  # Ensure we're modifying the main stock frame

    # Clear existing content in the stock frame
    for widget in stock_frame.winfo_children():
        widget.destroy()

    # Detailed Stock View Heading
    stock_heading = CTkLabel(
        master=stock_frame, 
        text=f"{company} Stock Details", 
        font=("Roboto", 24, "bold")
    )
    stock_heading.grid(row=0, column=0, columnspan=2, pady=(20, 10))

    # Get stock details
    ids = {"TATA": "1", "INFO": "2", "RELIANCE": "3", "ICICI": "4", "HDFC": "5"}
    company_names = {
        "TATA": "Tata Motors",
        "INFO": "Infosys",
        "RELIANCE": "Reliance Industries",
        "ICICI": "ICICI Bank",
        "HDFC": "HDFC Bank"
    }

    # Create a container frame for the logo and company info
    logo_frame = CTkFrame(master=stock_frame)
    logo_frame.grid(row=1, column=0, columnspan=2, pady=(10, 20), sticky="n")

    # Load company image
    try:
        comp = CTkImage(Image.open(f"./images/{company}.png"), size=(200, 200))
        comp_l = CTkLabel(master=logo_frame, text="", image=comp)
        comp_l.grid(row=0, column=0, padx=20, pady=10, sticky="n")
    except Exception as e:
        print(f"Could not load image for {company}")

    # Company Name Label
    company_name_label = CTkLabel(
        master=logo_frame, 
        text=company_names[company], 
        font=("Roboto", 20, "bold")
    )
    company_name_label.grid(row=1, column=0, pady=(10, 10), sticky="n")

    # Get current stock price
    price = get_stock_price(ids[company])

    # Price Label
    price_label = CTkLabel(
        master=logo_frame, 
        text=f"Current Price: ₹ {price}", 
        font=("Roboto", 18)
    )
    price_label.grid(row=2, column=0, pady=(10, 20), sticky="n")

    # Buy and Sell Buttons
    buy_button = CTkButton(
        master=stock_frame, 
        text="Buy Shares", 
        width=150, 
        height=50, 
        font=("Roboto", 18), 
        hover_color="green", 
        command=lambda: buy_shares(user_id, company)
    )
    buy_button.grid(row=2, column=0, pady=(10, 10), padx=(20, 10), sticky="w")

    sell_button = CTkButton(
        master=stock_frame, 
        text="Sell Shares", 
        width=150, 
        height=50, 
        font=("Roboto", 18), 
        hover_color="red", 
        command=lambda: sell_shares(user_id, company)
    )
    sell_button.grid(row=2, column=1, pady=(10, 10), padx=(10, 20), sticky="e")

    # Back to Watchlist Button
    back_button = CTkButton(
        master=stock_frame, 
        text="Back to Watchlist", 
        width=300, 
        height=40, 
        font=("Roboto", 16), 
        hover_color="gray", 
        command=lambda: logged_in(user_id)
    )
    back_button.grid(row=3, column=0, columnspan=2, pady=(20, 10))


def logged_in(userid):
    """
    Handle the user's interface when they are logged in.
    Args:
    userid (int): The unique identifier of the logged-in user.
    This function updates the user interface to display their wallet balance, portfolio of shares,
    and available stocks for purchase with an improved layout.
    Returns:
    None
    """
    global frame
    global img_label
    global wallet_frame
    global port
    global stock_frame

    # Destroy existing frames
    frame.destroy()
    img_label.destroy()

    # Configure the main application grid
    app.grid_columnconfigure(0, weight=1)
    app.grid_columnconfigure(1, weight=2)
    app.grid_rowconfigure(0, weight=1)
    app.grid_rowconfigure(1, weight=1)

    # Wallet Balance Frame
    wallet_frame = CTkFrame(master=app, width=400, height=200)
    wallet_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
    wallet_frame.grid_propagate(False)

    # Balance Title and Amount
    bal_title = CTkLabel(master=wallet_frame, text="Wallet Balance", font=("Roboto", 24, "bold"))
    bal_title.place(x=20, y=20)

    balance = get_wallet_balance(userid)
    if balance is None:
        balance = 0.0  # Initialize balance to zero for new users

    if balance >= 1000000:
        display = str(round(balance / 1000000, 2)) + " M"
    elif balance >= 1000:
        display = str(round(balance / 1000, 2)) + " K"
    else:
        display = str(balance)

    amt = CTkLabel(master=wallet_frame, text=f"₹ {display}", font=("Roboto", 36, "bold"))
    amt.place(x=20, y=60)

    # Add Money Button
    btn = CTkButton(master=wallet_frame, text="Add Funds", width=120, height=40, 
                    command=lambda: add(userid), font=("Roboto", 16))
    btn.place(x=20, y=140)

    # Portfolio Frame
    port = CTkFrame(master=app, width=400, height=300)
    port.grid(row=1, column=0, padx=20, pady=20, sticky="nsew")
    port.grid_propagate(False)

    # Portfolio Title
    txt = CTkLabel(master=port, text="My Portfolio", font=("Roboto", 24, "bold"))
    txt.place(x=20, y=20)

    # Shares Data
    shares_data = check_shares(userid)
    if not shares_data:
        no_shares = CTkLabel(master=port, text="No shares in portfolio", 
                              font=("Roboto", 16))
        no_shares.place(x=20, y=60)
    else:
        for i, share in enumerate(shares_data):
            suitcase = CTkImage(dark_image=Image.open("./images/bagw.png"),
                                light_image=Image.open("./images/bagb.png"),
                                size=(30, 25))
            bag = CTkLabel(master=port, text="", image=suitcase)
            bag.place(x=20, y=60 + 50 * i)

            stock_label = CTkLabel(master=port, 
                                   text=f"{share} : {shares_data[share]} shares", 
                                   font=("Roboto", 18))
            stock_label.place(x=60, y=60 + 50 * i)

    # Logout Button
    lg = CTkImage(Image.open("./images/logout.png"), size=(20, 22))
    logout = CTkButton(master=port, text="Logout", command=out, image=lg, 
                       font=("Roboto", 16))
    logout.place(x=20, y=250)

    # Watchlist Frame
    stock_frame = CTkFrame(master=app, width=600, height=600)
    stock_frame.grid(row=0, column=1, rowspan=2, padx=20, pady=20, sticky="nsew")
    stock_frame.grid_propagate(False)

    # Watchlist Heading
    stock_heading = CTkLabel(master=stock_frame, text="Market Watchlist", 
                              font=("Roboto", 24, "bold"))
    stock_heading.place(x=20, y=20)

    # List of Stocks
    portfolio_stocks = [
        {"name": "TATA Motors", "identifier": "TATA"},
        {"name": "Infosys", "identifier": "INFO"},
        {"name": "Reliance", "identifier": "RELIANCE"},
        {"name": "ICICI Bank", "identifier": "ICICI"},
        {"name": "HDFC Bank", "identifier": "HDFC"}
    ]

    for i, stock_data in enumerate(portfolio_stocks):
        stock_name = stock_data["name"]
        stock_label = CTkLabel(master=stock_frame, text=stock_name, 
                                font=("Roboto", 18))
        stock_label.place(x=40, y=80 + 70 * i)

        # Get current stock price
        ids = {"TATA": "1", "INFO": "2", "RELIANCE": "3", "ICICI": "4", "HDFC": "5"}
        current_price = get_stock_price(ids[stock_data["identifier"]])
        price_label = CTkLabel(master=stock_frame, 
                                text=f"₹ {current_price}", 
                                font=("Roboto", 16, "bold"))
        price_label.place(x=40, y=110 + 70 * i)

        eye = CTkImage(Image.open("./images/eye.png"), size=(20, 12))
        view_btn = CTkButton(master=stock_frame, text="View", width=100, 
                              hover_color="purple", image=eye,
                              command=lambda stock=stock_data["identifier"]: view(userid, stock))
        view_btn.place(x=200, y=100 + 70 * i)

def check(user, aadhar, pan, phone, pass1, pass2, balance):
    """
       Check the provided user registration details for validity and create a new user if they are valid.

       Args:
           user (str): The full name of the user.
           aadhar (str): The Aadhar number of the user.
           pan (str): The PAN card number of the user.
           phone (str): The phone number of the user.
           pass1 (str): The user's chosen password.
           pass2 (str): Confirmation of the chosen password.
           balance (str): Initial balance for the user's wallet.

       This function checks whether the provided details are valid and complete. It validates Aadhar number, PAN card number,
       phone number, and password. If the details are valid, it proceeds to create a new user with the provided information.

       Returns:
           None
    """
    if user != "" and aadhar != "" and pan != "" and phone != "" and pass1 != "" and balance != "":
        # Validate Aadhar number (12 digits)
        if not re.match(r'^\d{12}$', aadhar):
            messagebox.showerror("Error", "Invalid Aadhar number")
            return

        # Validate PAN number (10 characters, uppercase, alphanumeric)
        if not re.match(r'^[A-Z]{6}[0-9]{2}$', pan):
            messagebox.showerror("Error", "Invalid PAN number")
            return


        # Validate Indian phone number (10 digits starting with 7, 8, or 9)
        if not re.match(r'^[789]\d{9}$', phone):
            messagebox.showerror("Error", "Invalid phone number")
            return

        if pass1 == pass2:
            AddUser(user, pan, aadhar, phone, pass1, balance)
            messagebox.showinfo("Done", "Registered Successfully")
            page1()
        else:
            messagebox.showerror("Error", "Passwords do not match")
    else:
        messagebox.showerror("Error", "Fill in all details")


def AddUser(full_name, pan_number, aadhar_number, phone_number, password, initial_balance):
    """
       Register a new user in the database.

       Args:
           full_name (str): The full name of the user.
           pan_number (str): The PAN card number of the user.
           aadhar_number (str): The Aadhar number of the user.
           phone_number (str): The phone number of the user.
           password (str): The user's chosen password.
           initial_balance (str): Initial balance for the user's wallet.

       This function inserts a new user record into the 'users' table and creates a corresponding wallet entry with the
       initial balance in the 'wallets' table.

       Returns:
           None
    """
    user_sql = "INSERT INTO users (full_name, pan_number, aadhar_number, phone_number, password) VALUES (%s, %s, %s, %s, %s)"
    user_val = (full_name, pan_number, aadhar_number, phone_number, password)

    cursor.execute(user_sql, user_val)
    connection.commit()

    cursor.execute("SELECT LAST_INSERT_ID() AS user_id")
    user_id = cursor.fetchone()[0]

    wallet_sql = "INSERT INTO wallets (user_id, balance) VALUES (%s, %s)"
    wallet_val = (user_id, initial_balance)

    cursor.execute(wallet_sql, wallet_val)
    connection.commit()

    print("User registered successfully!")


def login_check(phone_number, password):
    """
    Validate user credentials and perform login.

    Args:
        phone_number (str): The user's phone number.
        password (str): The user's password.

    This function checks if the provided phone number and password match an entry in the database. If the credentials are
    valid, it performs a login by calling the 'logged_in' function.

    Returns:
        None
    """
    global frame
    global img_label
    sql = "SELECT user_id FROM users WHERE phone_number = %s AND password = %s"
    val = (phone_number, password)
    cursor.execute(sql, val)
    result = cursor.fetchone()
    if result:
        frame.destroy()
        img_label.destroy()
        logged_in(result[0])
    else:
        messagebox.showerror("Error", "Invalid Credentials")


def backfnc():
    """
    This Function Takes the Application to previous Page
    :return: None
    """
    global frame
    global img_label
    frame.destroy()
    img_label.destroy()
    page1()


def initial_login_page():
    global frame
    frame.destroy()
    
    # Inner frame for content
    inner_frame = CTkFrame(master=frame, fg_color="transparent")
    inner_frame.place(relx=0.5, rely=0.5, anchor=CENTER)
    
    # Application Title with larger, more prominent font
    name = CTkLabel(
        master=inner_frame, 
        text="StockUp", 
        font=("Roboto", 36, "bold"),
        text_color="#333333"
    )
    name.pack(pady=(0, 40))
    
    # Login Button
    login_button = CTkButton(
        master=inner_frame, 
        text="Login", 
        width=300, 
        height=60,
        font=("Roboto", 20, "bold"),
        corner_radius=10,
        command=login  # Assuming you have a login function
    )
    login_button.pack(pady=20)
    
    # Signup Button
    signup_button = CTkButton(
        master=inner_frame, 
        text="Sign Up", 
        width=300, 
        height=60,
        font=("Roboto", 20, "bold"),
        corner_radius=10,
        fg_color="#4CAF50",
        hover_color="#45a049",
        command=signup  # Assuming you have a signup function
    )
    signup_button.pack(pady=20)


def login():
    global frame
    frame.destroy()
    
    # Create main centered frame
    frame = CTkFrame(master=app, width=400, height=500, corner_radius=15)
    frame.place(relx=0.5, rely=0.5, anchor=CENTER)  # Center in window
    
    # Prevent frame from shrinking
    frame.grid_propagate(False)
    
    # Configure main frame grid
    frame.grid_rowconfigure((0,1,2,3,4), weight=1)
    frame.grid_columnconfigure(0, weight=1)
    
    # Title
    title = CTkLabel(
        master=frame, 
        text="StockUp", 
        font=("Roboto", 32, "bold")
    )
    title.grid(row=0, column=0, pady=(40, 30))
    
    # Phone Entry
    phone_entry = CTkEntry(
        master=frame,
        placeholder_text="Phone Number",
        width=280,
        height=45,
        font=("Roboto", 16)
    )
    phone_entry.grid(row=1, column=0, pady=10)
    
    # Password Entry
    password_entry = CTkEntry(
        master=frame,
        placeholder_text="Password",
        show="*",
        width=280,
        height=45,
        font=("Roboto", 16)
    )
    password_entry.grid(row=2, column=0, pady=10)
    
    # Login Button
    login_button = CTkButton(
        master=frame,
        text="Login",
        width=280,
        height=45,
        font=("Roboto", 16, "bold"),
        command=lambda: login_check(phone_entry.get(), password_entry.get())
    )
    login_button.grid(row=3, column=0, pady=20)
    
    # Back Button
    back_button = CTkButton(
        master=frame,
        text="Back",
        width=280,
        height=45,
        font=("Roboto", 16),
        hover_color="orange",
        command=backfnc
    )
    back_button.grid(row=4, column=0, pady=(0, 40))
    
def initial_login_page():
    global frame
    frame.destroy()
    
    # Create a centered frame with limited space
    frame = CTkFrame(master=app, width=400, height=500, corner_radius=15)
    frame.place(relx=0.5, rely=0.5, anchor=CENTER)
    
    # Inner frame for content
    inner_frame = CTkFrame(master=frame, fg_color="transparent")
    inner_frame.place(relx=0.5, rely=0.5, anchor=CENTER)
    
    # Application Title with larger, more prominent font
    name = CTkLabel(
        master=inner_frame, 
        text="StockUp", 
        font=("Roboto", 36, "bold"),
        text_color="#333333"
    )
    name.pack(pady=(0, 40))
    
    # Login Button
    login_button = CTkButton(
        master=inner_frame, 
        text="Login", 
        width=300, 
        height=60,
        font=("Roboto", 20, "bold"),
        corner_radius=10,
        command=login  # Assuming you have a login function
    )
    login_button.pack(pady=20)
    
    # Signup Button
    signup_button = CTkButton(
        master=inner_frame, 
        text="Sign Up", 
        width=300, 
        height=60,
        font=("Roboto", 20, "bold"),
        corner_radius=10,
        fg_color="#4CAF50",
        hover_color="#45a049",
        command=signup  # Assuming you have a signup function
    )
    signup_button.pack(pady=20)


def signup():
    global frame
    frame.destroy()
   
    # Create a centered frame
    frame = CTkFrame(master=app, width=500, height=800, corner_radius=15)
    frame.place(relx=0.5, rely=0.5, anchor="center")  # Center the frame
    frame.grid_propagate(False)  # Prevent frame from resizing to content
    frame.grid_rowconfigure(0, weight=1)
    frame.grid_columnconfigure(0, weight=1)

    # Inner frame for content
    inner_frame = CTkFrame(master=frame, width=450, height=650, fg_color="transparent")
    inner_frame.place(relx=0.5, rely=0.5, anchor="center")  # Center the inner frame
    inner_frame.grid_rowconfigure(0, weight=1)
    inner_frame.grid_columnconfigure(0, weight=1)

    # Application Title with larger font
    name = CTkLabel(master=inner_frame, text="StockUp", font=("Roboto", 36, "bold"), text_color="white")
    name.pack(pady=(10, 20))  # Add some space between the title and logo

    # Logo with increased size
    img_logo = CTkImage(Image.open("./images/logo.png"), size=(100, 100))
    logo = CTkLabel(master=inner_frame, image=img_logo, text="")
    logo.pack(pady=(0, 20))

    # Entries with increased font size and width
    def create_styled_entry(master, placeholder):
        return CTkEntry(
            master=master,
            placeholder_text=placeholder,
            width=350,  # Width of the entry field
            height=40,  # Height of the entry field
            font=("Roboto", 16)  # Larger font for better visibility
        )

    # Create entries with improved styling
    username = create_styled_entry(inner_frame, "Full Name")
    username.pack(pady=10)  # Padding between inputs

    aadhar_entry = create_styled_entry(inner_frame, "Aadhar Number")
    aadhar_entry.pack(pady=10)

    pan_entry = create_styled_entry(inner_frame, "PAN Card")
    pan_entry.pack(pady=10)

    phone_entry = create_styled_entry(inner_frame, "Phone Number")
    phone_entry.pack(pady=10)

    password_entry = create_styled_entry(inner_frame, "Password")
    password_entry.pack(pady=10)

    password_confirm_entry = create_styled_entry(inner_frame, "Confirm Password")
    password_confirm_entry.pack(pady=10)

    balance = create_styled_entry(inner_frame, "Initial Balance")
    balance.pack(pady=10)

    # Signup Button with improved styling
    sign_btn = CTkButton(
        master=inner_frame,
        text="Sign Up",
        width=350,
        height=50,
        font=("Roboto", 18, "bold"),
        command=lambda: check(
            username.get(),
            aadhar_entry.get(),
            pan_entry.get(),
            phone_entry.get(),
            password_entry.get(),
            password_confirm_entry.get(),
            balance.get()
        )
    )
    sign_btn.pack(pady=(20, 10))

    # Back Button with similar styling
    bck = CTkButton(
        master=inner_frame,
        text="Back",
        width=350,
        height=40,
        font=("Roboto", 16),
        hover_color="orange",
        command=backfnc
    )
    bck.pack(pady=(0, 10))



    
def close():
    """
    It Closes the Application

    :return: None
    """
    app.destroy()


def change_theme():
    """
    Changes the Theme from light to dark and visa-vera

    :return: None
    """
    set_appearance_mode("light") if app._get_appearance_mode() == "dark" else set_appearance_mode("dark")

def page1():
    """
    Create the initial page of the application with centered login options and logo.
    """
    global frame
    global img_label
    
    # Destroy existing frames
    frame.destroy()
    if 'img_label' in globals():
        img_label.destroy()
    wallet_frame.destroy()
    port.destroy()
    stock_frame.destroy()

    # Configure main window to have equal weight columns
    app.grid_rowconfigure(0, weight=1)
    app.grid_columnconfigure(0, weight=1)
    app.grid_columnconfigure(1, weight=1)
    app.grid_columnconfigure(2, weight=1)

    # Create main frame
    frame = CTkFrame(master=app, width=600, height=600)
    frame.grid(row=0, column=1, sticky="nsew", padx=20, pady=20)
    frame.grid_propagate(False)
    frame.grid_rowconfigure(1, weight=1)
    frame.grid_columnconfigure(0, weight=1)

    # Create a container for logo and name
    logo_name_frame = CTkFrame(master=frame, fg_color="transparent")
    logo_name_frame.grid(row=0, column=0, pady=(80, 40), sticky="ew")
    logo_name_frame.grid_columnconfigure(1, weight=1)

    # Logo
    img_logo = CTkImage(Image.open("./images/logo.png"), size=(60, 60))
    logo = CTkLabel(master=logo_name_frame, image=img_logo, text="")
    logo.grid(row=0, column=0, padx=(0, 10))

    # Application Name
    name = CTkLabel(
        master=logo_name_frame, 
        text="StockUp", 
        font=("Roboto", 48, "bold"),
        text_color=("black", "white")
    )
    name.grid(row=0, column=1)

    # Center Frame for Buttons
    button_frame = CTkFrame(master=frame, fg_color="transparent")
    button_frame.grid(row=1, column=0, sticky="ns")

    # Login Button
    l_img = CTkImage(Image.open("./images/loginImg.png"), size=(25, 25))
    login_button = CTkButton(
        master=button_frame, 
        text="Login", 
        command=login, 
        image=l_img,
        font=("Roboto", 20, "bold"),
        width=250,
        height=50
    )
    login_button.pack(pady=15)

    # Signup Button
    s_img = CTkImage(Image.open("./images/signup.png"), size=(30, 25))
    sign_btn = CTkButton(
        master=button_frame, 
        text="Sign Up", 
        command=signup, 
        image=s_img,
        font=("Roboto", 20, "bold"),
        width=250,
        height=50
    )
    sign_btn.pack(pady=15)

    # Close App Button
    close_btn = CTkButton(
        master=button_frame, 
        text="Close App", 
        command=close, 
        fg_color="green", 
        hover_color="red",
        font=("Roboto", 16),
        width=250,
        height=50
    )
    close_btn.pack(pady=15)

    # Theme Toggle (Bottom Right)
    t = CTkImage(
        dark_image=Image.open("./images/dark.png"), 
        light_image=Image.open("./images/light.png"),
        size=(66, 34)
    )
    theme = CTkButton(
        master=frame, 
        text="", 
        image=t, 
        fg_color="transparent", 
        hover=False, 
        width=66, 
        height=34,
        command=change_theme
    )
    theme.grid(row=2, column=0, sticky="se", padx=20, pady=20)

# Run the page
page1()
app.mainloop()
print("App Closed...")


 
