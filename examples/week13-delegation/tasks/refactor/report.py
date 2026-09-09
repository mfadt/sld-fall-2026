def format_user(user):
    name = user["name"].strip().title()
    return f"USER: {name} <{user['email'].strip().lower()}>"

def format_admin(user):
    name = user["name"].strip().title()
    return f"ADMIN: {name} <{user['email'].strip().lower()}>"

def format_guest(user):
    name = user["name"].strip().title()
    return f"GUEST: {name} <{user['email'].strip().lower()}>"
