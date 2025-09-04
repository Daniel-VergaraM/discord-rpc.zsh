import time
import os
from pypresence import Presence

CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID")
SMALL_IMAGE_TEXT = "DVergaraM"
if not CLIENT_ID:
    print("Error: DISCORD_CLIENT_ID environment variable not set.")
    exit(1)

RPC = Presence(CLIENT_ID)
RPC.connect()

home_dir = os.path.expanduser('~')
cwd_file = os.path.join(home_dir, '.discord-rpc-cwd')

start_time = time.time()

print("Discord Rich Presence is now active.")

try:
    while True:
        cwd = ""
        try:
            with open(cwd_file, 'r') as f:
                cwd = f.read().strip()
        except FileNotFoundError:
            # If file not found, use home directory as default
            cwd = home_dir

        # Normalize paths for cross-platform compatibility
        cwd = os.path.normpath(cwd)
        normalized_home = os.path.normpath(home_dir)

        # Make path relative to home directory
        if cwd.startswith(normalized_home):
            display_cwd = '~' + cwd[len(normalized_home):]
            display_cwd = display_cwd.replace('\\', '/')
        else:
            display_cwd = cwd

        RPC.update(
            state=os.environ.get("DISCORD_STATE", "In a shell"),
            details=f"In: {display_cwd}",
            large_image=os.environ.get("DISCORD_LARGE_IMAGE", "terminal"),
            large_text=os.environ.get("DISCORD_LARGE_TEXT", "Terminal"),
            small_image=os.environ.get("DISCORD_SMALL_IMAGE", "oh-my-zsh"),
            small_text=os.environ.get("DISCORD_SMALL_TEXT", SMALL_IMAGE_TEXT),
            start=start_time
        )
        time.sleep(15)
except KeyboardInterrupt:
    print("Closing Discord Rich Presence.")
    RPC.close()
    if os.path.exists(cwd_file):
        os.remove(cwd_file)
