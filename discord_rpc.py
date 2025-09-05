import time
import os
import sys
import signal
from pypresence import Presence

CLIENT_ID = os.environ.get("DISCORD_CLIENT_ID")
SMALL_IMAGE_TEXT = "DVergaraM"
if not CLIENT_ID:
    # For background processes, write to stderr instead of stdout
    sys.stderr.write("Error: DISCORD_CLIENT_ID environment variable not set.\n")
    sys.stderr.flush()
    exit(1)

# Handle graceful shutdown for background process
def signal_handler(signum, frame):
    try:
        if 'RPC' in globals():
            RPC.close()
        if 'cwd_file' in globals() and os.path.exists(cwd_file):
            os.remove(cwd_file)
    except:
        pass
    sys.exit(0)

signal.signal(signal.SIGTERM, signal_handler)
signal.signal(signal.SIGINT, signal_handler)

try:
    RPC = Presence(CLIENT_ID)
    RPC.connect()
except Exception as e:
    sys.stderr.write(f"Error connecting to Discord: {e}\n")
    sys.stderr.flush()
    exit(1)

home_dir = os.path.expanduser('~')
cwd_file = os.path.join(home_dir, '.discord-rpc-cwd')

start_time = time.time()

# For background process, don't print to stdout as it can interfere with shell
# Only use stderr for error messages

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
        else:
            display_cwd = cwd

        display_cwd = display_cwd.replace(r'\\', '/')
        
        try:
            RPC.update(
                state=os.environ.get("DISCORD_STATE", "In a shell"),
                details=f"In: {display_cwd}",
                large_image=os.environ.get("DISCORD_LARGE_IMAGE", "terminal"),
                large_text=os.environ.get("DISCORD_LARGE_TEXT", "Terminal"),
                small_image=os.environ.get("DISCORD_SMALL_IMAGE", "oh-my-zsh"),
                small_text=os.environ.get("DISCORD_SMALL_TEXT", SMALL_IMAGE_TEXT),
                start=start_time
            )
        except Exception as e:
            # If Discord connection fails, try to reconnect
            try:
                RPC.close()
                RPC = Presence(CLIENT_ID)
                RPC.connect()
            except:
                # If reconnection fails, exit gracefully
                sys.exit(1)
        
        time.sleep(15)
except KeyboardInterrupt:
    pass
except Exception:
    pass
finally:
    try:
        if 'RPC' in globals():
            RPC.close()
        if os.path.exists(cwd_file):
            os.remove(cwd_file)
    except:
        pass
