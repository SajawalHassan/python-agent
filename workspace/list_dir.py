import os
with open("dir_list.txt", "w") as f:
    f.write("\n".join(os.listdir(".")))
