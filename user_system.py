from pyscript import document, window, when
import json
import math


# Browser local storage
storage = window.localStorage


# Load saved users
saved_users = storage.getItem("tuffy_users")

if saved_users:

    try:
        users = json.loads(saved_users)

    except (ValueError, TypeError):
        users = {}

else:

    users = {}


# Load the current user
current_user = storage.getItem("tuffy_current_user")


# Make sure the saved account exists
if current_user not in users:

    current_user = None

    storage.removeItem("tuffy_current_user")


# Save user data
def save_users():

    storage.setItem(
        "tuffy_users",
        json.dumps(users)
    )


# Calculate points from detection confidence
def calculate_points(confidence):

    confidence = max(0, min(100, confidence))

    return math.ceil(confidence / 10)


# Update current user display
def update_user_display():

    user_display = document.getElementById("current-user")

    login_button = document.getElementById("login-button")

    logout_button = document.getElementById("logout-button")


    if current_user:

        points = users[current_user]["points"]

        user_display.textContent = (
            f"Logged in as {current_user} | "
            f"Total Points: {points}"
        )

        login_button.hidden = True

        logout_button.hidden = False

    else:

        user_display.textContent = "Not logged in"

        login_button.hidden = False

        logout_button.hidden = True


# Open login screen
@when("click", "#login-button")
def open_login(event):

    document.getElementById("username").value = ""

    document.getElementById("login-status").textContent = ""

    document.getElementById("login-screen").showModal()


# Login or create a mock account
@when("click", "#confirm-login")
def login(event):

    global current_user

    username = document.getElementById(
        "username"
    ).value.strip()

    status = document.getElementById("login-status")


    if not username:

        status.textContent = "Please enter a username."

        return


    if len(username) > 30:

        status.textContent = "Username is too long."

        return


    # Find an existing username regardless of capitalization
    existing_username = next(
        (
            name for name in users
            if name.casefold() == username.casefold()
        ),
        None
    )


    if existing_username:

        username = existing_username


    # Create account if it does not exist
    if username not in users:

        users[username] = {

            "points": 0,

            "submissions": 0,

            "history": []

        }


    # Set the current user
    current_user = username

    storage.setItem(
        "tuffy_current_user",
        username
    )


    save_users()

    update_user_display()


    status.textContent = ""

    document.getElementById("login-screen").close()


    if window.photo_ready:

        document.getElementById(
            "submit-photo"
        ).disabled = False

        document.getElementById(
            "submission-status"
        ).textContent = "Photo ready to submit!"


# Close login screen
@when("click", "#close-login")
def close_login(event):

    document.getElementById("login-screen").close()


# Logout
@when("click", "#logout-button")
def logout(event):

    global current_user

    current_user = None

    storage.removeItem("tuffy_current_user")

    update_user_display()


    # Clear previous captured photo information
    window.photo_ready = False

    window.photo_confidence = 0

    window.photo_type = ""


    document.getElementById(
        "submit-photo"
    ).disabled = True


    document.getElementById(
        "potential-points"
    ).textContent = ""


    document.getElementById(
        "submission-status"
    ).textContent = "Successfully logged out."


    # Clear the captured photo canvas
    canvas = document.getElementById("snapshot")

    canvas.getContext("2d").clearRect(
        0,
        0,
        canvas.width,
        canvas.height
    )


# Submit captured photo
@when("click", "#submit-photo")
def submit_photo(event):

    status = document.getElementById("submission-status")

    submit_button = document.getElementById("submit-photo")


    # Check if a user is logged in
    if not current_user:

        status.textContent = "Please log in first."

        document.getElementById(
            "login-screen"
        ).showModal()

        return


    # Check if a captured photo is available
    if not window.photo_ready:

        status.textContent = "Please capture a photo first."

        return


    submit_button.disabled = True


    # Get the captured photo's classification
    confidence = float(window.photo_confidence)

    trash_type = str(window.photo_type)


    if not math.isfinite(confidence):

        status.textContent = "Invalid detection confidence."

        submit_button.disabled = False

        return


    # Calculate points
    points = calculate_points(confidence)


    # Save previous user data in case storage fails
    previous_data = json.dumps(users[current_user])


    try:

        # Award points
        users[current_user]["points"] += points

        users[current_user]["submissions"] += 1


        # Support accounts created in older versions
        if "history" not in users[current_user]:

            users[current_user]["history"] = []


        # Record submission information
        users[current_user]["history"].append({

            "trash_type": trash_type,

            "confidence": round(confidence, 1),

            "points": points

        })


        # Save updated information
        save_users()


    except Exception as e:

        users[current_user] = json.loads(previous_data)

        status.textContent = f"Submission failed: {e}"

        submit_button.disabled = False

        return


    update_user_display()


    # Prevent submitting the same capture twice
    window.photo_ready = False

    window.photo_confidence = 0

    window.photo_type = ""


    document.getElementById(
        "potential-points"
    ).textContent = ""


    status.textContent = (
        f"Photo submitted successfully! "
        f"{trash_type} ({confidence:.1f}%) | "
        f"+{points} points"
    )


# Open leaderboard
@when("click", "#leaderboard-button")
def show_leaderboard(event):

    table = document.getElementById("leaderboard-body")

    status = document.getElementById("leaderboard-status")


    # Remove old leaderboard entries
    table.replaceChildren()


    # Sort users by highest points
    ranked_users = sorted(

        users.items(),

        key=lambda item: (
            -item[1]["points"],
            item[0].casefold()
        )

    )


    if not ranked_users:

        status.textContent = "No users on the leaderboard yet."

    else:

        status.textContent = ""


    # Generate leaderboard rows
    for rank, (username, data) in enumerate(ranked_users, 1):

        row = document.createElement("tr")


        # Add medals for the top three users
        if rank == 1:

            rank_display = "🥇 1"

        elif rank == 2:

            rank_display = "🥈 2"

        elif rank == 3:

            rank_display = "🥉 3"

        else:

            rank_display = str(rank)


        values = [

            rank_display,

            username,

            data["submissions"],

            data["points"]

        ]


        # Create each table cell
        for value in values:

            cell = document.createElement("td")

            cell.textContent = str(value)

            row.appendChild(cell)


        # Highlight the current user
        if username == current_user:

            row.style.backgroundColor = "#dcecff"

            row.style.fontWeight = "bold"


        table.appendChild(row)


    document.getElementById(
        "leaderboard-screen"
    ).showModal()


# Close leaderboard
@when("click", "#close-leaderboard")
def close_leaderboard(event):

    document.getElementById(
        "leaderboard-screen"
    ).close()


# Initialize user system
update_user_display()

window.user_system_ready = True

document.getElementById("login-button").disabled = False

document.getElementById("leaderboard-button").disabled = False

if window.photo_ready:

    document.getElementById("submit-photo").disabled = False
