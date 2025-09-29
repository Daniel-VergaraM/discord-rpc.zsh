import time
import os
import sys
import signal
import subprocess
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

# Function to get git repository information
def get_git_info(directory):
    """
    Get git repository name and branch for the given directory.
    Returns (repo_name, branch_name) or (None, None) if not in a git repo.
    """
    original_dir = None
    try:
        # Store original directory
        original_dir = os.getcwd()
        
        # Check if directory exists
        if not os.path.exists(directory):
            return None, None
            
        # Change to the directory to check git status
        os.chdir(directory)
        
        # First, check if .git directory exists (faster check)
        current_dir = os.getcwd()
        while True:
            git_dir = os.path.join(current_dir, '.git')
            if os.path.exists(git_dir):
                # Found .git directory, this is a git repository
                repo_name = os.path.basename(current_dir)
                break
            parent_dir = os.path.dirname(current_dir)
            if parent_dir == current_dir:  # Reached root directory
                return None, None
            current_dir = parent_dir
        
        # Try to get git info using subprocess
        try:
            # Get repository root to confirm repo name
            result = subprocess.run(['git', 'rev-parse', '--show-toplevel'], 
                                  capture_output=True, text=True, timeout=3, shell=True)
            if result.returncode == 0:
                repo_root = result.stdout.strip()
                repo_name = os.path.basename(repo_root)
            
            # Get repository owner and name from remote URL
            owner_name = None
            actual_repo_name = repo_name  # fallback to folder name
            try:
                result = subprocess.run(['git', 'config', '--get', 'remote.origin.url'], 
                                      capture_output=True, text=True, timeout=3, shell=True)
                if result.returncode == 0 and result.stdout.strip():
                    remote_url = result.stdout.strip()
                    # Parse GitHub URL patterns
                    if 'github.com' in remote_url:
                        if remote_url.startswith('https://github.com/'):
                            # https://github.com/owner/repo.git
                            path_part = remote_url.replace('https://github.com/', '').replace('.git', '')
                        elif remote_url.startswith('git@github.com:'):
                            # git@github.com:owner/repo.git
                            path_part = remote_url.replace('git@github.com:', '').replace('.git', '')
                        else:
                            path_part = None
                        
                        if path_part and '/' in path_part:
                            parts = path_part.split('/')
                            owner_name = parts[0]
                            actual_repo_name = parts[1]  # Get actual repository name from URL
                    else:
                        # Handle other git URLs (GitLab, Bitbucket, etc.)
                        # Extract repo name from URL if possible
                        if remote_url.endswith('.git'):
                            repo_part = remote_url.split('/')[-1].replace('.git', '')
                            if repo_part:
                                actual_repo_name = repo_part
            except:
                pass
            
            # Format as owner/repo or just repo
            if owner_name:
                repo_display = f"{owner_name}/{actual_repo_name}"
            else:
                repo_display = actual_repo_name

            # Get current branch
            result = subprocess.run(['git', 'branch', '--show-current'], 
                                  capture_output=True, text=True, timeout=3, shell=True)
            if result.returncode == 0 and result.stdout.strip():
                branch_name = result.stdout.strip()
            else:
                # Fallback for detached HEAD or older git versions
                result = subprocess.run(['git', 'rev-parse', '--abbrev-ref', 'HEAD'], 
                                      capture_output=True, text=True, timeout=3, shell=True)
                if result.returncode == 0 and result.stdout.strip():
                    branch_name = result.stdout.strip()
                else:
                    # Last fallback - try to read .git/HEAD file
                    try:
                        head_file = os.path.join(current_dir, '.git', 'HEAD')
                        if os.path.exists(head_file):
                            with open(head_file, 'r') as f:
                                head_content = f.read().strip()
                                if head_content.startswith('ref: refs/heads/'):
                                    branch_name = head_content[16:]  # Remove 'ref: refs/heads/'
                                else:
                                    branch_name = "detached"
                        else:
                            branch_name = "unknown"
                    except:
                        branch_name = "unknown"
            
            return repo_display, branch_name
            
        except (subprocess.TimeoutExpired, FileNotFoundError, OSError):
            # Subprocess failed, but we know it's a git repo, so return basic info
            # Try to get branch from .git/HEAD file
            try:
                head_file = os.path.join(current_dir, '.git', 'HEAD')
                if os.path.exists(head_file):
                    with open(head_file, 'r') as f:
                        head_content = f.read().strip()
                        if head_content.startswith('ref: refs/heads/'):
                            branch_name = head_content[16:]  # Remove 'ref: refs/heads/'
                        else:
                            branch_name = "detached"
                else:
                    branch_name = "unknown"
            except:
                branch_name = "unknown"
            
            return repo_name, branch_name
        
    except Exception as e:
        # Debug: write error to stderr for debugging
        # sys.stderr.write(f"Git detection error: {e}\n")
        return None, None
    finally:
        # Always restore original directory
        if original_dir:
            try:
                os.chdir(original_dir)
            except:
                pass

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

        # Convert ~ back to full home path if needed
        if cwd.startswith('~'):
            cwd = os.path.expanduser(cwd)
        
        # First convert all backslashes to forward slashes before normalization
        cwd = cwd.replace('\\', '/')
        home_dir_fixed = home_dir.replace('\\', '/')
        
        # Normalize paths for cross-platform compatibility but keep forward slashes
        cwd = os.path.normpath(cwd).replace('\\', '/')
        normalized_home = os.path.normpath(home_dir_fixed).replace('\\', '/')

        # Make path relative to home directory and normalize slashes
        if cwd.startswith(normalized_home):
            display_cwd = '~' + cwd[len(normalized_home):]
        else:
            display_cwd = cwd

        # Ensure all slashes are forward slashes
        display_cwd = display_cwd.replace('\\', '/')
        
        # Fix double slashes that might occur
        while '//' in display_cwd:
            display_cwd = display_cwd.replace('//', '/')
            
        # Ensure ~ paths have proper format
        if display_cwd.startswith('~') and not display_cwd.startswith('~/'):
            if len(display_cwd) > 1:
                display_cwd = '~/' + display_cwd[1:].lstrip('/')
        

        
        # Get git repository information for current directory
        repo_name, branch_name = get_git_info(cwd)
        
        # Construct the details string based on available information
        if repo_name and branch_name:
            # Show repository in OwnerUsername/RepositoryName format with emoji
            details = f"📂 {repo_name}"  # This now contains owner/repo or just repo
            state = f"🌿 Branch: {branch_name}"
        else:
            details = f"📁 {display_cwd}"
            state = os.environ.get("DISCORD_STATE", "In a shell")
        
        try:
            RPC.update(
                state=state,
                details=details,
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
