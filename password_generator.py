import random
import string

def generate_password(length):
    characters = string.ascii_letters + string.digits + string.punctuation

    password = ""

    for _ in range(length):
        password += random.choice(characters)

    return password


print("=== Password Generator ===")

length = int(input("How many characters should the password be? "))

password = generate_password(length)

print("\nGenerated Password:")
print(password)

count = int(input("How many passwords would you like? "))

for i in range(count):
    print(generate_password(length))
    
print ("Include symbols? (y/n)")
print (" Include numbers? (y/n)")

if length < 8:
    print("Weak Password")
elif length < 12:
    print("Medium Password")
else:
    print("Strong Password")