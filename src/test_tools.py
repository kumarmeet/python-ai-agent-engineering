from tools import Tools

current_time = Tools.get_current_time()
roll_dice = Tools.roll_dice()
password_generate = Tools.generate_password(12)

print(current_time)
print(roll_dice)
print(password_generate)
content = Tools().read_from_file("../data/notes.txt")
print(content)

content, file_ext, _ = "summarize text.txt".partition(".txt")
content = content.split()
content = content[len(content) - 1] + file_ext
print(content)
